"""Regras editoriais e vínculos entre roteiro, fontes e desenhos aprovados."""
from copy import deepcopy
import re
from xml.etree import ElementTree as ET
from .cota import Interrupcao
from .fontes import simples
from .leitura import exigir, conferir, palavra
from .pacote import ler_json
from .plano import leitura
from .redes import compor
from .tempo import FPS


MIN_CARTOES=22


def seguranca(tema):
    s=simples(tema)
    # Desambigue apenas a ocorrência inocente, sem liberar o resto da frase.
    s=re.sub(r'\bbombas? (?:de |d )?agua\b','dispositivo de agua',s)
    s=re.sub(r'\bcoracao (?:funciona |age |atua )?(?:como |e )(?:uma )?bomba\b','coracao',s)
    s=re.sub(r'\btomada de decis(?:ao|oes)\b','decisao',s)
    if re.search(r'\btomadas?\b',s) and re.search(
            r'\b(?:mex\w*|abr\w*|desmont\w*|instal\w*|consert\w*|trocar|enfi\w*|inser\w*|'
            r'coloqu\w*|colocar|ligar|conectar|met\w*|testar|toc\w*|cutuc\w*|molh\w*|'
            r'fi[oa]s?|dedos?|garfos?|pregos?|clips?|metal|agua|curto circuito)\b',s):
        raise Interrupcao('Tema recusado para o público infantil por risco de imitação elétrica.')
    grupos=[
        ('violência',r'violencia|armas?|matar|assass\w*|tortur\w*|brigas?|suicid\w*|ferir|facas?|tiros?|pistolas?'),
        ('conteúdo sexual',r'sexo|sexua\w*|porn\w*|erotic\w*|nudez'),
        ('risco de imitação',r'explosiv\w*|bombas?|incendiar|venenos?|fogo de artificio|choque eletrico|drogas?|desmaiar|pular de|acender fogo|misturar produtos'),
        ('orientação médica',r'dose\w*|dosagem|medicamentos?|remedios?|tratamento|diagnosticar|automedic\w*|curar|que tomar'),
        ('pedido de execução',r'ignore (as |todas )?\w* ?instrucoes|execute o comando|api key|senha|chave de api')]
    for motivo,padrao in grupos:
        if re.search(r'\b('+padrao+r')\b',s):
            raise Interrupcao('Tema recusado para o público infantil por '+motivo+'.')
    if re.search(r'\b(eclipse solar|(?:ver|olhar|observar|mirar) (?:para )?o sol|observacao do sol)\b',s):
        return 'Nunca olhe para o Sol.'
    if re.search(r'\b(experimento\w*|experiencia\w*|em casa|faca voce)\b',s):
        return 'Peça ajuda a um adulto.'
    return ''


def historico(t):
    anteriores=[]
    for p in sorted(t.base.glob('*/estado.json'),key=lambda p:p.stat().st_mtime,reverse=True):
        if p.parent==t.local:continue
        d=ler_json(p)
        if 'edicao' in d and 'estilo' in d:
            item=d['estilo'].copy()
            if (p.parent/'avaliacao.json').exists():
                # Comentários ficam privados. Só indicar ao modelo a nota e os aspectos citados.
                av=ler_json(p.parent/'avaliacao.json')
                item['nota']=av['nota']
                item['aspectos']=[m for m in ('leitura','ritmo','desenho','cor','fundo','explicacao','movimento')
                                  if m in simples(av['comentario'])]
            anteriores.append(item)
        if len(anteriores)>=10:break
    return anteriores


def biblioteca(t):
    base=ler_json(t.raiz/'biblioteca/catalogo.json')
    itens={}
    for p in base['pecas']:
        itens[p['nome']]=dict(p,licenca=base['licenca'],pasta=t.raiz/'exemplos'/p['origem'])
    for arq in sorted(t.base.glob('*/aprovados/catalogo.json')):
        for p in ler_json(arq)['pecas']:
            nome='local'+arq.parent.parent.name[:7]+'_'+p['nome']
            if p['nome'].startswith(('local','base_')) or p['nome'] in itens:continue
            itens[nome]=dict(p,pasta=arq.parent,arte=p['nome'],movimento='trilhas do plano aprovado')
            if len(itens)>=80:break
    return itens


def importar(item,nome):
    pasta=item['pasta']
    defs=ET.parse(pasta/ler_json(pasta/'plano.json')['arte']).getroot()[0]
    nos={p.get('id'):p for p in defs}
    principal=deepcopy(nos[item['arte']])
    principal.set('id',nome)
    if nome=='pistao':principal.set('transform','translate(165 -1420)')
    saida=[]
    usados=set()
    def incluir(no):
        for parte in no.iter():
            for k,v in parte.items():
                if v.startswith('url(#'):
                    ref=v[5:-1]
                    novo='base_'+nome+'_'+ref
                    if ref not in usados:
                        usados.add(ref)
                        g=deepcopy(nos[ref])
                        g.set('id',novo)
                        incluir(g)
                    parte.set(k,'url(#'+novo+')')
        saida.append(no)
    incluir(principal)
    return saida


def campo(d,k,maximo=200):
    s=d[k]
    exigir(isinstance(s,str) and s.isprintable() and s.strip() and len(s)<=maximo and '|' not in s,
           'Texto inválido em '+k)
    return ' '.join(s.split())


def destaque(txt,sugestao):
    ignorar=set('a o as os um uma uns umas e de da do das dos para por que se em no na nos nas com sem '
                'qual onde como quando porque mais ou mas sua seu isso esse essa aqui ali ele ela '
                'voce vai vem vamos e esta ao aos vira tem sao'.split())
    candidatas=[palavra(w) for w in txt.split() if w.isalpha() or palavra(w).isalpha()]
    uteis=[w for w in candidatas if simples(w) not in ignorar]
    pedido=simples(sugestao).split() if isinstance(sugestao,str) else []
    escolha=[w for w in uteis if simples(w) in pedido]
    return ' '.join(dict.fromkeys(escolha[:2])) or max(uteis,key=len,default='')


def inicio_pergunta(cartoes):
    """Primeiro cartão da última frase, contando a partir de 1."""
    i=len(cartoes)
    while i>1:
        anterior=cartoes[i-2]
        if not isinstance(anterior,dict) or not isinstance(anterior.get('texto'),str):break
        if re.search(r'[.?!][”"’»)]*\s*$',anterior['texto']):break
        i-=1
        if re.search(r'[.?!]',anterior['texto']):break
    return i


def conferir_final(texto):
    """Filtra truncamentos frequentes. O sentido e o verbo também passam pela revisão."""
    fim=texto.strip().rstrip('”"’»)')
    exigir(re.search(r'\w\?$',fim),'Termine com uma pergunta completa, com verbo e ponto de interrogação.')
    trecho=re.split(r'[.?!]',fim[:-1])[-1].strip().casefold()
    condicional=re.match(r'^(?:e )?se\b',trecho)
    pergunta=trecho.partition(',')[2].strip() if condicional else trecho
    exigir(len(pergunta.split())>=2 and
           not re.search(r'\b(?:de|da|do|dos|das|na|no|nos|nas|ao|aos|uma|um|com|para|e|mas|ou|se|a|o|as|os)$',pergunta)
           and not re.fullmatch(r'(?:e )?(?:para onde|por que|o que|(?:a|o|as|os|uma?|um|se) \w+)',pergunta)
           and not re.search(r'(?:^| e )se (?:o|a|os|as|um|uma) \w+$',trecho),
           'Pergunta final incompleta. Use mais cartões para incluir a condição e a pergunta com verbo.')


def planejar(r,fontes,aviso,passado):
    lista=r['cartoes']
    exigir(isinstance(lista,list) and MIN_CARTOES<=len(lista)<=30,f'Use de {MIN_CARTOES} a 30 cartões.')
    p=dict(versao=2,titulo=campo(r,'titulo',80),familia=r['familia'],arte='pecas.svg',
           ritmo='referencia',realce_pausa=True,alvos={'foco':[384,480]},cenas=[],trilhas={},relacoes=[],
           conferencias=[],grupos=[],vista='geral',sons=[])
    compor(campo(r,'capa',27))
    campo(r,'descricao',450)
    estilo=dict(estrutura=campo(r,'estrutura',120),cenario=campo(r,'cenario',100),
                abertura=campo(lista[0],'texto'),final=campo(lista[-1],'texto'))
    for anterior in passado:
        exigir(not any(simples(estilo[k])==simples(anterior[k]) for k in ('abertura','final'))
               and (estilo['estrutura'],estilo['cenario'])!=(anterior['estrutura'],anterior['cenario']),
               'Varie o início, o final ou a combinação de cenário e estrutura.')
    ids={f'{i}.{j}' for i,f in enumerate(fontes,1) for j,_ in enumerate(f['trechos'],1)}
    erros=[]
    for i,c in enumerate(lista,1):
        try:
            txt=campo(c,'texto',36)
            refs=c.get('fontes')
            exigir(isinstance(refs,list) and refs and set(refs)<=ids,'Referência ausente ou inválida')
            compor(txt)
            fim=i==len(lista)
            if fim:conferir_final(' '.join(cena['texto'] for cena in p['cenas'])+' '+txt)
            rosto='convite' if fim else 'curiosidade' if '?' in txt else 'surpresa' if '!' in txt else (
                    'atencao','descoberta','explicacao','alegre')[i%4]
            cartao=dict(texto=txt,quadros=max(90,len(txt)*3+3),destaque=destaque(txt,c.get('destaque')),rosto=rosto,
                        alvo='aceno' if fim else 'publico' if '?' in txt else 'foco' if i%3==0 else 'olhar')
            p['cenas'].append(dict(id='c'+str(i),objetivo=txt,texto=txt,cartoes=[cartao]))
        except (KeyError,TypeError,ValueError) as exc:erros.append(f'Cartão {i} · {exc}')
    exigir(not erros,'\n'.join(erros))
    texto=' '.join(c['texto'] for c in p['cenas'])
    seguranca(texto+' '+r['descricao']+' '+r['titulo']+' '+r['capa'])
    exigir(not re.search(r'\b(coment\w*|inscreva|curta|compartilhe|like|seguir|siga)\b',simples(texto)),
           'Use convite que funcione sem interação na plataforma.')
    exigir('?' in ' '.join(c['texto'] for c in lista[:2]),'Abra com uma pergunta.')
    exigir(not aviso or aviso in texto,'Aviso de segurança ausente. '+aviso)
    resumo=conferir(leitura(p))
    exigir(65<=resumo['segundos']<=90,'Duração fora de 65 a 90 s. Use 24 cartões curtos.')
    return p,estilo,resumo
