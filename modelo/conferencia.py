"""Verifica pixels e enquadramento. A checagem científica permanece a cargo de cada tema."""
from pathlib import Path
import subprocess as sp
import skia as sk
import numpy as np
from . import desenho as d, gestos
from .leitura import exigir, atuar, nico_legenda
from .tempo import FPS
from .layout import NICO_X,NICO_Y,NICO_Z,BASE_CENA,CAIXA,RECORTE,RECORTE_BALAO


def limites_nico(plano):
    if plano.versao==2:
        from .redes import limites
        return limites(plano)
    # Desenha apenas o personagem na margem, sem produzir cenas ou arquivos.
    a=np.zeros((790,500,4),dtype=np.uint8)
    surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(500,790),a,500*4)
    cv=surf.getCanvas()
    cv.translate(0,-1130)
    d.c=cv
    mascara=np.zeros(a.shape[:2],np.uint8)
    for i in range(plano.total):
        inst=plano.instante(i)
        cv.clear(0)
        e,o,b=atuar(plano,inst)
        gestos.apresentar(NICO_X,NICO_Y,NICO_Z,e,inst.t*.51,o,b)
        cv.flush()
        np.maximum(mascara,a[:,:,3],out=mascara)
    y,x=np.nonzero(mascara)
    exigir(len(y)>0,'Personagem ausente')
    limites=(int(x.min()),int(y.min())+1130,int(x.max()),int(y.max())+1130)
    x1,y1,x2,y2=limites
    exigir(x1>0 and y1>BASE_CENA and x2<CAIXA[0]-4 and y2<1919,f'Nico fora da margem {limites}')
    return limites


def referencia(plano,indice,n=None):
    # Apenas o texto e o fundo azul. O braço do personagem fica fora desta caixa.
    x,y0,w,h=RECORTE_BALAO if plano.versao==2 else RECORTE
    buf=np.zeros((h,w,4),np.uint8)
    info=sk.ImageInfo.Make(w,h,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)
    surf=sk.Surface.MakeRasterDirect(info,buf,w*4)
    cv=surf.getCanvas()
    cv.translate(-x,-y0)
    if plano.versao==2:
        from .redes import balao
        balao(cv,plano,plano.instante(n))
    else:
        nico_legenda(cv,plano,plano.instante(plano.marcos[indice]))
    cv.flush()
    y=buf[:,:,0]*.0722+buf[:,:,1]*.7152+buf[:,:,2]*.2126
    return y.reshape(h//4,4,w//4,4).mean(axis=(1,3)).astype(np.int16).ravel()


def conferir_legendas(arq,plano):
    """Compara a região da legenda no vídeo decodificado com cada tela esperada."""
    x0,y0,w,h=RECORTE_BALAO if plano.versao==2 else RECORTE
    tam=(w//4)*(h//4)
    cmd=['ffmpeg','-nostdin','-xerror','-v','error','-i',str(Path(arq)),
         '-vf',f'crop={w}:{h}:{x0}:{y0},scale={w//4}:{h//4}:flags=area,format=gray',
         '-vsync','0','-f','rawvideo','pipe:1']
    maior=0
    with sp.Popen(cmd,stdout=sp.PIPE) as proc:
        try:
            for i,(a,b,texto,*_) in enumerate(plano.cartoes):
                for n in range(round(a*FPS),round(b*FPS)):
                    if plano.versao==2 or n==plano.marcos[i]:
                        alvo=referencia(plano,i,n)
                        exigir(alvo.max()-alvo.min()>100,'Legenda sem contraste')
                    dados=proc.stdout.read(tam)
                    exigir(len(dados)==tam,'O arquivo terminou antes das legendas')
                    tela=np.frombuffer(dados,np.uint8)
                    erro=float(np.abs(tela-alvo).mean())
                    maior=max(erro,maior)
                    exigir(erro<4.5 and int(tela.max())-int(tela.min())>95,
                           f'Verifique a legenda no quadro {n} ({texto})')
            exigir(not proc.stdout.read(1) and proc.wait()==0,'Quadros excedentes ou corrompidos')
        finally:
            if proc.poll() is None:proc.terminate()
    return maior
