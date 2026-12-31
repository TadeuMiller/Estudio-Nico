"""Mede pixels da ilustração isolada. Não contabiliza cenário, apresentador e legendas."""
from math import ceil
import numpy as np
from .layout import PALCO, LARGURA_MIN, ALTURA_MIN, TOPO, DEGRAU, BOTOES
from .tempo import HEIGHT
from .leitura import exigir


def medir(mascara):
    # Desconsidera contornos residuais de transparência e pixels isolados.
    visivel=mascara>=64
    xs=np.flatnonzero(visivel.sum(axis=0)>=6)
    ys=np.flatnonzero(visivel.sum(axis=1)>=6)
    if not len(xs) or not len(ys):return (0,0,0)
    return int(xs[-1]-xs[0]+1),int(ys[-1]-ys[0]+1),int(visivel.sum())


def medir_quadro(leitor,n):
    inst=leitor.plano.instante(n)
    x,y,w,h,_=PALCO
    desenho=leitor.mascara(inst,{'assunto','instrumento'})
    largura,altura,area=medir(desenho)
    # A lente compõe o desenho, mas uma lente vazia não é uma explicação.
    assunto=leitor.mascara(inst,{'assunto'})
    assunto[:TOPO-y]=0
    assunto[DEGRAU-y:,BOTOES-x:]=0
    _,_,miolo=medir(assunto)
    ok=(largura>=ceil(w*LARGURA_MIN) and altura>=ceil(HEIGHT*ALTURA_MIN)
        and area>=.09*w*h and miolo>=.02*w*h)
    return dict(quadro=n,largura=largura,altura=altura,area=area,assunto=miolo,ok=bool(ok))


def conferir_cenas(leitor, erros=None):
    """Três instantes por cartão. Tolera uma transição breve numa das pontas."""
    plano=leitor.plano
    resultados=[]
    for i,(a,b) in enumerate(zip(plano.marcos,plano.marcos[1:]+[plano.total])):
        amostras=[medir_quadro(leitor,a+round((b-a)*k)) for k in (.25,.5,.75)]
        m=amostras[1]
        if not m['ok'] or sum(q['ok'] for q in amostras)<2:
            motivo=(f"Desenho pequeno ou ausente na cena {plano.instante(a).cena}, cartão {i+1}. "
                    f"Medidas em pixels {[(q['largura'],q['altura']) for q in amostras]}. "
                    f"Mínimos de {ceil(PALCO[2]*LARGURA_MIN)} × {ceil(HEIGHT*ALTURA_MIN)} e assunto visível.")
            if erros is None:exigir(False,motivo)
            erros.append(motivo)
        resultados.append(amostras)
    return resultados
