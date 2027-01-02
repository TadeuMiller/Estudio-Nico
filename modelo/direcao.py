"""Compilador de dados editoriais para a gramática do leitor v2."""
from copy import deepcopy
import re
from xml.etree import ElementTree as ET
import skia as sk

from .editorial import campo, importar, inicio_pergunta
from .execucao import gravar
from .leitura import exigir
from .movimento import numero, Trilha, Percurso
from .plano import campos
from .pacote import preparar, capa
from .pecas import ID,ler_arte
from .tempo import FPS
from .producao import imagem
from tempfile import TemporaryDirectory
from pathlib import Path


def fragmento(nome,svg):
    exigir(isinstance(svg,str) and 5<len(svg)<24000 and not re.search(r'<!|<\?|xmlns|url\s*\(',svg,re.I),
           'Use apenas formas SVG locais em '+nome)
    try:
        g=ET.fromstring(f'<g xmlns="http://www.w3.org/2000/svg" id="{nome}">'+svg+'</g>')
    except ET.ParseError as e:
        raise ValueError(f'XML inválido em {nome} · {e}') from None
    exigir(len(g)>0 and len(list(g.iter()))<=180,'Desenho vazio ou complexo demais em '+nome)
    for no in g.iter():
        exigir(no.tag.split('}')[-1] in ('path','ellipse','rect','circle','polygon','g') and
               not (no.text or '').strip() and not (no.tail or '').strip(),
               'Use formas vetoriais sem texto em '+nome)
        for k,v in no.attrib.items():
            if k not in ('fill','stroke','stroke-linecap','stroke-linejoin','id'):
                for n in re.findall(r'[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?',v):
                    exigir(abs(float(n))<=20000,'Coordenada excessiva em '+nome)
    return g


def movimentos(p,c,i,inicio,fim,*,pausa=False):
    """Converte um relógio local de 0 a 1 em segundos do episódio."""
    canais=c.get('trilhas',{})
    relacoes=c.get('relacoes',[])
    exigir(isinstance(canais,dict) and len(canais)<=48 and
           isinstance(relacoes,list) and len(relacoes)<=16,'Excesso de canais ou ligações')
    prefixo=f'c{i}_'
    conhecidos={}
    def declarar(nome):
        exigir(re.fullmatch(ID,nome) and len(nome)<=60 and nome not in conhecidos,'Nome de canal inválido')
        return prefixo+nome

    def expressao(v):
        if isinstance(v,list):
            ref,m,b=v
            exigir(isinstance(ref,str),'Falta referência do canal')
            return [expressao(ref),numero(m),numero(b)]
        if isinstance(v,str):
            exigir(v in conhecidos,'Canal ausente ou fora de ordem: '+v)
            return prefixo+v
        return numero(v)

    def varia(v):
        if isinstance(v,list):return varia(v[0]) and v[1]!=0
        return isinstance(v,str) and conhecidos.get(v,False)

    for nome,dados in canais.items():
        chave=declarar(nome)
        exigir(2<=len(dados['chaves'])<=48 and dados.get('curva','suave') in ('suave','linear','degrau'),
               'Use de 2 a 48 pontos com curva suave, linear ou degrau')
        trilha=Trilha(dados)
        exigir(trilha.tempos[-1]<=1,'Os tempos do cartão vão de zero a um')
        pontos=[[(inicio+t*(fim-inicio-1))/FPS,v] for t,v in trilha.chaves]
        if pausa:pontos=[[t,pontos[0][1]] for t,_ in pontos]
        if inicio:pontos.insert(0,[0,pontos[0][1]])
        p['trilhas'][chave]=dict(curva=trilha.modo,chaves=pontos)
        conhecidos[nome]=len({v for _,v in pontos})>1

    for rel in relacoes:
        nome=rel['id']
        r=dict(rel,id=declarar(nome))
        if rel['tipo']=='orbita':
            campos(rel,'tipo id centro raio angulo')
            x,y=rel['centro']
            r.update(centro=[expressao(x),expressao(y)],angulo=expressao(rel['angulo']))
            exigir(0<numero(rel['raio'])<=1300,'Raio inválido')
            muda=any(varia(v) for v in (x,y,rel['angulo']))
        else:
            exigir(rel['tipo']=='guia','Relação desconhecida')
            campos(rel,'tipo id ponto y distancia lado')
            fonte=rel['ponto']
            exigir(fonte+'.x' in conhecidos and fonte+'.y' in conhecidos,'Ponto da guia ausente')
            r['ponto']=prefixo+fonte
            muda=conhecidos[fonte+'.x'] or conhecidos[fonte+'.y']
            conhecidos[nome+'.angulo']=muda
        p['relacoes'].append(r)
        conhecidos[nome]=False
        conhecidos[nome+'.x']=conhecidos[nome+'.y']=muda

    def camada(linha):
        if 'projecao' in linha:
            from .optica import mapear
            campos(linha,'projecao')
            variaveis=[]
            def canal(v):
                variaveis.append(varia(v))
                return expressao(v)
            saida=dict(projecao=mapear(linha['projecao'],canal))
            return saida,any(variaveis)
        campos(linha,'arte','x y escala giro alfa percurso papel ancora')
        saida=dict(arte=linha['arte'])
        if 'ancora' in linha:saida['ancora']=linha['ancora']
        if 'papel' in linha:
            exigir(linha['papel'] in ('assunto','apoio','instrumento'),'Papel inválido')
            saida['papel']=linha['papel']
        movel=False
        for k in ('x','y','escala','giro','alfa'):
            if k not in linha:continue
            saida[k]=expressao(linha[k])
            movel|=varia(linha[k])
        if 'percurso' in linha:
            caminho=linha['percurso']
            campos(caminho,'pontos fase passo','orientar tamanho crescer')
            exigir(2<=len(caminho['pontos'])<=48,'Percurso inválido')
            rota=Percurso(caminho['pontos'])
            passo=numero(caminho['passo'])
            exigir(passo>0 and rota.distancias[-1]/passo<256,'Espaçamento inválido')
            saida['percurso']=dict(caminho,fase=expressao(caminho['fase']))
            movel|=varia(caminho['fase'])
        return saida,movel
    return camada


def visibilidade(trilhas,ativo,i,a,b,transicao):
    """Dissolve o cartão anterior durante a entrada do seguinte."""
    trecho=numero(transicao)
    exigir(0<=trecho<=.25,'Transição acima de um quarto do cartão')
    pontos=([[0,0]] if a else [])+[[a,1],[b,0]]
    curva='degrau'
    if trecho and i>1:
        ate=a+(b-a)*trecho
        anterior=trilhas['ativo'+str(i-1)]
        if anterior['curva']=='degrau':
            inicio=anterior['chaves'][-2][0]
            if inicio>1/FPS:
                anterior['chaves'].insert(-2,[inicio-1/FPS,0])
        anterior['curva']='suave'
        anterior['chaves'][-1:]=[[a,1],[ate,0]]
        pontos=[[0,0],[a,0],[ate,1],[b-1/FPS,1],[b,0]]
        curva='suave'
    trilhas[ativo]=dict(curva=curva,chaves=pontos)


def conferir_visibilidade(trilhas,intervalos):
    canais=[Trilha(trilhas['ativo'+str(i+1)]) for i in range(len(intervalos))]
    for i,(a,b,transicao) in enumerate(intervalos):
        for n in range(a,b):
            valores=[canal.ler(n/FPS) for canal in canais]
            for j,alfa in enumerate(valores):
                if j!=i and not (j==i-1 and n-a<(b-a)*transicao):
                    exigir(abs(alfa)<1e-10,f'Cartão {j+1} fora de hora no quadro {n}')
            exigir(abs(sum(valores)-1)<1e-8,f'Opacidade incorreta no quadro {n}')


def animar(p,d,acervo):
    defs=ET.Element('{http://www.w3.org/2000/svg}defs')
    svg=ET.Element('{http://www.w3.org/2000/svg}svg')
    svg.append(defs)
    usados=set()
    erros=[]
    geral=[]
    intervalos=[]
    inicio=0
    trilhas=p['trilhas']
    def usar(nome):
        exigir(isinstance(nome,str) and re.fullmatch(ID,nome) and len(nome)<90,'Nome de peça inválido')
        if nome not in usados:
            if nome in acervo:
                defs.extend(importar(acervo[nome],nome))
            else:
                exigir(nome in d['pecas'],'Falta a peça '+nome)
                defs.append(fragmento(nome,d['pecas'][nome]))
            usados.add(nome)
    cenas=p['cenas']
    pergunta=inicio_pergunta(cenas) if cenas[-1]['texto'].rstrip('”"’»)').endswith('?') else len(cenas)+1
    for i,cena in enumerate(cenas,1):
        fim=inicio+cena['cartoes'][0]['quadros']
        try:
            # A pergunta inteira usa a mesma pose inicial, mesmo se a arte sugerir a resposta.
            pausa=i>=pergunta
            c=d['cartoes'][str(min(i,pergunta))]
            for k in ('ver','muda','ligacao'):campo(c,k,250)
            cena['objetivo']=c['ligacao']
            camadas=[]
            if c.get('lupa'):
                usar('lupa')
                camadas.append(dict(arte='lupa',papel='instrumento',x=384,y=426,escala=.662))
            exigir(1<=len(c['camadas'])<=14,'Use de 1 a 14 camadas')
            ativo='ativo'+str(i)
            grupo='quadro'+str(i)
            a,b=inicio/FPS,fim/FPS
            transicao=0 if pausa else c.get('transicao',0)
            visibilidade(trilhas,ativo,i,a,b,transicao)
            intervalos.append((inicio,fim,transicao))
            compilar=movimentos(p,c,i,inicio,fim,pausa=pausa)
            movel=False
            for j,linha in enumerate(c['camadas']):
                if isinstance(linha,dict):
                    camada,muda=compilar(linha)
                    if 'arte' in camada:
                        usar(camada['arte'])
                        exigir(camada['arte']!='lupa','Use o campo lupa para ampliar')
                    camadas.append(camada)
                    movel|=muda
                    continue
                nome,x,y,u,v,z,w,r,s=linha
                usar(nome)
                exigir(nome!='lupa','Use o campo lupa para ampliar')
                camada={'arte':nome}
                for k,de,ate,limite in [('x',x,u,1300),('y',y,v,1300),('escala',z,w,10),('giro',r,s,1800)]:
                    exigir(max(abs(numero(de)),abs(numero(ate)))<=limite,'Fora dos limites em '+k)
                    if k=='escala':exigir(min(de,ate)>.01,'Escala inválida')
                    if pausa or de==ate:camada[k]=de
                    else:
                        movel=True
                        trilha=f'm{i}_{j}_{k}'
                        trilhas[trilha]=dict(chaves=([[0,de]] if a else [])+[[a,de],[b-.1,ate]])
                        camada[k]=trilha
                camadas.append(camada)
            from .optica import vinculos
            vinculos(camadas,automatico=True)
            exigir(pausa or movel,'Falta movimento visível')
            if not pausa and c.get('som'):
                exigir(c['som'] in ('gota','apito'),'Som inexistente')
                p['sons'].append(dict(tipo=c['som'],quadro=(inicio+fim)//2))
            p['grupos'].append(dict(id=grupo,camadas=camadas))
            geral.append(dict(grupo=grupo,alfa=ativo))
        except (KeyError,TypeError,IndexError,ValueError,AttributeError) as e:
            erros.append(f'Cartão {i} · {e}')
        inicio=fim
    exigir(not erros,'\n'.join(erros))
    conferir_visibilidade(trilhas,intervalos)
    p['grupos'].append(dict(id='geral',camadas=geral))
    return ET.tostring(svg,encoding='unicode'),usados


def conteudo(t,plano,r,d,fontes,acervo):
    p=deepcopy(plano)
    p['enquadrar']=True
    svg,usados=animar(p,d,acervo)
    escolhido=d.get('capa',1)
    exigir(type(escolhido)==int and 1<=escolhido<=len(p['cenas']),'Cartão de capa inválido')
    tempos=[c['cartoes'][0]['quadros'] for c in p['cenas']]
    q=sum(tempos[:escolhido-1])+tempos[escolhido-1]//2
    edicao=dict(arquivo='Nico_'+t.id[:12],
                capa=dict(quadro=q,texto=r['capa'],palavra=1,rosto='curiosidade',alvo='publico'))
    publicacao=[p['titulo']]
    for rede,tag in [('TikTok','#Curiosidades'),('YouTube Shorts','#Shorts'),('Kwai','#Aprender')]:
        publicacao.append(f"{rede}\n{r['descricao']} #EstudioNico {tag}")
    creditos=['Fontes consultadas. A numeração indica página e trecho na pesquisa privada.']
    creditos.extend(f"{i}. {f['titulo']} · {f['url']}" for i,f in enumerate(fontes,1))
    creditos.extend(f"Cartão {i} · "+', '.join(c['fontes']) for i,c in enumerate(r['cartoes'],1))
    creditos+=['','Texto e desenhos feitos com assistência do Codex. Nenhuma imagem das fontes foi incorporada.',
               'Nico e efeitos sonoros originais do Estúdio Nico. Sem voz ou música.',
               'Montserrat Bold · SIL OFL 1.1 · https://github.com/JulietaUla/Montserrat']
    for k in sorted(usados & acervo.keys()):
        creditos.append(f"{k} · {acervo[k]['origem']} · {acervo[k]['licenca']}")
    return {'pecas.svg':svg,'plano.json':p,'edicao.json':edicao,
            'Publicacao.txt':'\n\n'.join(publicacao)+'\n',
            'Fontes_e_licencas.txt':'\n'.join(creditos)+'\n'}


def montagem_confere(t,pasta,plano,r,d,fontes,acervo):
    """Confere também trabalhos antigos, sem confiar no parecer de outra montagem."""
    from .pacote import ler_json
    if not (pasta/'plano.json').is_file():return False
    for nome,esperado in conteudo(t,plano,r,d,fontes,acervo).items():
        arq=pasta/nome
        if not arq.is_file() or arq.is_symlink():return False
        atual=ler_json(arq) if nome.endswith('.json') else arq.read_text('utf8')
        if nome=='plano.json' and 'enquadrar' not in atual:
            esperado.pop('enquadrar')
        if atual!=esperado:return False
    return True


def montar(t,pasta,plano,r,d,fontes,acervo):
    for nome,valor in conteudo(t,plano,r,d,fontes,acervo).items():
        arq=pasta/nome
        if nome.endswith('.json'):gravar(arq,valor)
        else:arq.write_text(valor,encoding='utf8')
    ler_arte(pasta,'pecas.svg')


def imagens(pasta,pranchas,numeros):
    leitor,config,_=preparar(pasta)
    capa(leitor,config['capa'],pranchas/'capa.png')
    miniaturas=pranchas/'revisao'
    miniaturas.mkdir(exist_ok=True)
    arquivos=[]
    p=leitor.plano
    limites=p.marcos+[p.total]

    def miniatura(arquivo):
        img=sk.Image.MakeFromEncoded(sk.Data.MakeWithCopy(arquivo.read_bytes()))
        exigir(img and img.width()==1080 and img.height()==1920,'Quadro de revisão incompleto')
        tela=sk.Surface(405,720)
        tela.getCanvas().drawImageRect(img,sk.Rect.MakeWH(405,720),sk.SamplingOptions(sk.FilterMode.kLinear))
        return tela.makeImageSnapshot()

    def anexar(nome,img):
        destino=miniaturas/nome
        destino.write_bytes(bytes(img.encodeToData(sk.kPNG,100)))
        arquivos.append(destino)

    # Todos os cartões automáticos exigem movimento. O quadro central já foi medido.
    with TemporaryDirectory(dir=pranchas) as tmp:
        amostra=Path(tmp)/'amostra.png'
        for i in numeros:
            a,b=limites[i-1:i+1]
            nome=f'{i:03}.png'
            tela=sk.Surface(3*405+2*8,720)
            cv=tela.getCanvas()
            cv.clear(0xff102341)
            for j,n in enumerate((a,(a+b)//2,b-1)):
                if j!=1:imagem(p,leitor,n,amostra)
                cv.drawImage(miniatura(pranchas/nome if j==1 else amostra),j*413,0)
            anexar(nome,tela.makeImageSnapshot())
    anexar('capa.png',miniatura(pranchas/'capa.png'))
    return arquivos
