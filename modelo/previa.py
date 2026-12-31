"""Valida materiais antes de abrir o codificador. Nenhuma falha é descartada."""
from . import palco
from .leitura import conferir
from .pacote import preparar, preparar_capa, ler_json, TEXTOS
from .redes import limites
from .tamanho import conferir_cenas
from .plano import leitura
from .producao import imagem

ERROS=(ValueError,KeyError,TypeError,IndexError,AttributeError,OSError,ArithmeticError)


def validar(pasta,pranchas=None):
    erros=[]
    def tentar(nome,fn,*args):
        try:
            return fn(*args)
        except ERROS as e:
            erros.append(f'{nome} · {e}')
    for nome in ('plano.json','edicao.json','roteiro.txt',*TEXTOS):
        arq=pasta/nome
        if not arq.is_file() or not arq.stat().st_size:
            erros.append('Ausente ou vazio · '+nome)
    if not (pasta/'plano.json').is_file():
        if not (pasta/'pecas.svg').is_file():erros.append('Ausente · pecas.svg')
        raise ValueError('\n'.join(erros))
    plano=ler_json(pasta/'plano.json')
    arte=plano.get('arte','')
    if not isinstance(arte,str) or not (pasta/arte).is_file():
        erros.append('Desenho ausente')
    for i,c in enumerate(plano.get('cenas',[]),1):
        tentar(f'Leitura da cena {i}',leitura,dict(plano,cenas=[c]))
    entrada=tentar('Projeto',preparar,pasta)
    if entrada:
        leitor,config,_=entrada
        p=leitor.plano
        resumo=tentar('Leitura',conferir,p)
        tentar('Capa',preparar_capa,leitor,config['capa'])
        tentar('Área segura',limites,p)
        for n in range(p.total):
            try:
                inst=p.instante(n)
                leitor.conferir(inst)
                palco.parts.clear()
                leitor.desenhar(inst,completo=True)
                palco.parts.clear()
            except ERROS as e:
                detalhe=str(e).split(',',1)[-1].split(' (')[0]
                if not any(detalhe in erro for erro in erros):
                    erros.append(f'Vínculos · {e}')
        medidas=tentar('Tamanho',conferir_cenas,leitor,erros)
        if resumo and medidas:resumo['cartoes_medidos']=len(medidas)
        if pranchas:
            pranchas.mkdir(parents=True,exist_ok=True)
            for i,(a,b) in enumerate(zip(p.marcos,p.marcos[1:]+[p.total]),1):
                tentar(f'Cartão {i}',imagem,p,leitor,(a+b)//2,pranchas/f'{i:03}.png')
    if erros:raise ValueError('\n'.join(dict.fromkeys(erros)))
    return resumo
