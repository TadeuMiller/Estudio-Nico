"""Compilador de dados editoriais para a gramática do leitor v2."""
from copy import deepcopy
import re
from xml.etree import ElementTree as ET
import skia as sk

from .editorial import campo, importar
from .execucao import gravar
from .leitura import exigir
from .movimento import numero
from .pacote import preparar, capa
from .pecas import ID,ler_arte
from .tempo import FPS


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


def animar(p,d,acervo):
    defs=ET.Element('{http://www.w3.org/2000/svg}defs')
    svg=ET.Element('{http://www.w3.org/2000/svg}svg')
    svg.append(defs)
    usados=set()
    erros=[]
    geral=[]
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
    for i,cena in enumerate(p['cenas'],1):
        fim=inicio+cena['cartoes'][0]['quadros']
        try:
            c=d['cartoes'][str(i)]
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
            trilhas[ativo]=dict(curva='degrau',chaves=([[0,0]] if a else [])+[[a,1],[b,0]])
            movel=False
            for j,linha in enumerate(c['camadas']):
                nome,x,y,u,v,z,w,r,s=linha
                usar(nome)
                exigir(nome!='lupa','Use o campo lupa para ampliar')
                camada={'arte':nome}
                for k,de,ate,limite in [('x',x,u,1300),('y',y,v,1300),('escala',z,w,10),('giro',r,s,1800)]:
                    exigir(max(abs(numero(de)),abs(numero(ate)))<=limite,'Fora dos limites em '+k)
                    if k=='escala':exigir(min(de,ate)>.01,'Escala inválida')
                    if de==ate:camada[k]=de
                    else:
                        movel=True
                        trilha=f'm{i}_{j}_{k}'
                        trilhas[trilha]=dict(chaves=([[0,de]] if a else [])+[[a,de],[b-.1,ate]])
                        camada[k]=trilha
                camadas.append(camada)
            exigir(movel,'Falta movimento visível')
            if c.get('som'):
                exigir(c['som'] in ('gota','apito'),'Som inexistente')
                p['sons'].append(dict(tipo=c['som'],quadro=(inicio+fim)//2))
            p['grupos'].append(dict(id=grupo,camadas=camadas))
            geral.append(dict(grupo=grupo,alfa=ativo))
        except (KeyError,TypeError,IndexError,ValueError,AttributeError) as e:
            erros.append(f'Cartão {i} · {e}')
        inicio=fim
    exigir(not erros,'\n'.join(erros))
    p['grupos'].append(dict(id='geral',camadas=geral))
    return ET.tostring(svg,encoding='unicode'),usados


def montar(t,pasta,plano,r,d,fontes,acervo):
    p=deepcopy(plano)
    svg,usados=animar(p,d,acervo)
    (pasta/'pecas.svg').write_text(svg,encoding='utf8')
    ler_arte(pasta,'pecas.svg')
    gravar(pasta/'plano.json',p)
    escolhido=d.get('capa',1)
    exigir(type(escolhido)==int and 1<=escolhido<=len(p['cenas']),'Cartão de capa inválido')
    tempos=[c['cartoes'][0]['quadros'] for c in p['cenas']]
    q=sum(tempos[:escolhido-1])+tempos[escolhido-1]//2
    gravar(pasta/'edicao.json',dict(arquivo='Nico_'+t.id[:12],
           capa=dict(quadro=q,texto=r['capa'],palavra=1,rosto='curiosidade',alvo='publico')))
    publicacao=[p['titulo']]
    for rede,tag in [('TikTok','#Curiosidades'),('YouTube Shorts','#Shorts'),('Kwai','#Aprender')]:
        publicacao.append(f"{rede}\n{r['descricao']} #EstudioNico {tag}")
    (pasta/'Publicacao.txt').write_text('\n\n'.join(publicacao)+'\n',encoding='utf8')
    creditos=['Fontes consultadas. A numeração indica página e trecho na pesquisa privada.']
    creditos.extend(f"{i}. {f['titulo']} · {f['url']}" for i,f in enumerate(fontes,1))
    creditos.extend(f"Cartão {i} · "+', '.join(c['fontes']) for i,c in enumerate(r['cartoes'],1))
    creditos+=['','Texto e desenhos feitos com assistência do Codex. Nenhuma imagem das fontes foi incorporada.',
               'Nico e efeitos sonoros originais do Estúdio Nico. Sem voz ou música.',
               'Montserrat Bold · SIL OFL 1.1 · https://github.com/JulietaUla/Montserrat']
    for k in sorted(usados & acervo.keys()):
        creditos.append(f"{k} · {acervo[k]['origem']} · {acervo[k]['licenca']}")
    (pasta/'Fontes_e_licencas.txt').write_text('\n'.join(creditos)+'\n',encoding='utf8')


def imagens(pasta,pranchas,numeros):
    leitor,config,_=preparar(pasta)
    capa(leitor,config['capa'],pranchas/'capa.png')
    miniaturas=pranchas/'revisao'
    miniaturas.mkdir(exist_ok=True)
    arquivos=[]
    for nome in [f'{i:03}.png' for i in numeros]+['capa.png']:
        img=sk.Image.MakeFromEncoded((pranchas/nome).read_bytes())
        exigir(img and img.width()==1080 and img.height()==1920,'Quadro de revisão incompleto')
        tela=sk.Surface(405,720)
        tela.getCanvas().drawImageRect(img,sk.Rect.MakeWH(405,720),sk.SamplingOptions(sk.FilterMode.kLinear))
        destino=miniaturas/nome
        destino.write_bytes(bytes(tela.makeImageSnapshot().encodeToData(sk.kPNG,100)))
        arquivos.append(destino)
    return arquivos
