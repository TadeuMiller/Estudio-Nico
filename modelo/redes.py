"""Balão e área comum dos planos v2. Nenhum conhecimento do assunto da cena."""
from functools import lru_cache
from itertools import combinations
from math import cos, sin, pi
import skia as sk
from . import desenho as d, gestos
from .layout import APRESENTADOR, PALCO, seguro, TOPO, BASE, ESQUERDA, DIREITA, DEGRAU, BOTOES, CENTRO_BALAO, RAIOS_BALAO
from .leitura import exigir, font, atuar, palavra
from .tempo import step

X,Y=CENTRO_BALAO
METADE,ALTURA=RAIOS_BALAO
LARGURA=2*METADE-20
CONDENSACAO=.866

@lru_cache(512)
def compor(frase):
    """Reserva o tamanho máximo de cada palavra antes do primeiro quadro."""
    palavras=frase.replace('|',' ').split()
    exigir(1<=len(palavras)<=10,'Divida a frase em cartões mais curtos')
    candidatas=[]
    for n in range(1,min(4,len(palavras))+1):
        for cortes in combinations(range(1,len(palavras)),n-1):
            linhas=[palavras[i:j] for i,j in zip((0,)+cortes,cortes+(len(palavras),))]
            for tam in range((86,81,68,58)[n-1],56,-1):
                ft=font(tam)
                celulas=[]
                larguras=[]
                for l,linha in enumerate(linhas):
                    medidas=[ft.measureText(w)*CONDENSACAO*1.066 for w in linha]
                    intervalo=tam*.175
                    largura=sum(medidas)+(len(linha)-1)*intervalo
                    if largura>LARGURA:break
                    larguras.append(largura)
                    x=-largura/2
                    for w,m in zip(linha,medidas):
                        celulas.append((w,x+m/2,(l-(n-1)/2)*tam*1.075,m/1.066))
                        x+=m+intervalo
                else:
                    custo=86-tam+2*n+5*(1-min(larguras)/max(larguras))
                    if '|'.join(' '.join(l) for l in linhas)==frase:custo-=5
                    custo+=9*sum(l[-1].lower() in ('do','o','a','da','de','e','um','uma','na') for l in linhas[:-1])
                    candidatas.append((custo,tam,tuple(celulas)))
                    break
    exigir(candidatas,f'Texto pequeno demais para o celular, divida o cartão “{frase}”')
    return min(candidatas)[1:]

def borda(texto):
    t=texto.rstrip(' ”"’')
    return 'ffce60' if t.endswith('?') else 'ff9080' if t.endswith('!') else '58ecdb'

def cor(a,b,p):
    return ''.join(f'{round(int(a[i:i+2],16)*(1-p)+int(b[i:i+2],16)*p):02x}' for i in (0,2,4))

def acender(fala,n):
    for i,a,b in fala.palavras:
        if a<=n<b:
            r=min(3.,(b-a)*.47)
            return i,step(0,r,min(n-a+.5,b-n-.5))
    return None,0.

def deslocamento(t):
    # Pulinho de 18 px. O texto já está inteiramente visível no primeiro quadro.
    return 9*cos(2*pi*t/.34)*(1-step(.09,.48,t))+2.7*sin(3.6*t)

def contorno():
    p=sk.Path()
    w,h=METADE,ALTURA
    r=36
    p.moveTo(-w+r,-h)
    p.lineTo(w-r,-h)
    p.quadTo(w,-h,w,-h+r)
    p.lineTo(w,h-r)
    p.quadTo(w,h,w-r,h)
    p.lineTo(-w+r,h)
    p.quadTo(-w,h,-w,h-r)
    p.lineTo(-w,-84)
    p.quadTo(-w-21,-84,-w-45,-107)
    p.quadTo(-w-16,-99,-w+1,-113)
    p.quadTo(-w+5,-h,-w+r,-h)
    p.close()
    return p

def balao(cv,plano,inst):
    i=inst.cartao
    inicio,_,fr,chaves,*_=plano.cartoes[i]
    dt=inst.t-inicio
    antes=plano.cartoes[max(0,i-1)][2]
    tom=cor(borda(antes),borda(fr),step(0,.24,dt))
    cv.save()
    cv.translate(X,Y+deslocamento(dt))
    p=contorno()
    cv.save()
    cv.translate(1,8)
    cv.drawPath(p,d.paint('0c2746',20,.4))
    cv.restore()
    cv.drawPath(p,d.paint('102341',21))
    cv.drawPath(p,d.paint(tom,13))
    cv.drawPath(p,d.paint('132c4b'))
    local=inst.quadro-plano.marcos[i]
    fala=plano.articulacoes[i]
    ativo,peso=acender(fala,local)
    pausa=step(fala.fim,fala.fim+5,local) if getattr(plano,'realce_pausa',False) else 0.
    tam,celulas=compor(fr)
    for k,(w,x,y,l) in enumerate(celulas):
        q=peso if k==ativo else 0.
        cv.save()
        cv.translate(x,y)
        cv.scale(CONDENSACAO*(1+.06*q),1+.06*q)
        luz=max(q,pausa) if palavra(w) in chaves else q
        cv.drawString(w,-l/(2*CONDENSACAO),tam*.33,font(tam),d.paint(cor('fffdf5','ffce49',luz)))
        cv.restore()
    cv.restore()

def apresentar(cv,plano,inst):
    balao(cv,plano,inst)
    d.c=cv
    x,y,z=APRESENTADOR
    cv.drawOval(sk.Rect.MakeXYWH(x-145*z,y+352*z,290*z,47*z),d.paint('16354a',0,.3))
    estado,olhar,bracos=atuar(plano,inst)
    gestos.apresentar(x,y,z,estado,inst.t*.51,olhar,bracos)

def limites(plano):
    x,y,w,h,z=PALCO
    exigir(x>=ESQUERDA and x+w*z<=DIREITA and y>=0 and y+h*z<=BASE,'Palco inválido')
    nx,ny,nz=APRESENTADOR
    # Mede o contorno real, inclusive em inclinações, piscadas e transições.
    import numpy as np
    from math import sin
    inicio=int(y+h*z)-60
    pixels=np.zeros((460,840,4),np.uint8)
    surf=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(840,460),pixels,840*4)
    cv=surf.getCanvas()
    cv.translate(0,-inicio)
    d.c=cv
    alpha=pixels[:,:,3]
    cabeca=np.zeros((400,420),np.uint8)
    for n in range(plano.total):
        inst=plano.instante(n)
        estado,olhar,bracos=atuar(plano,inst)
        t=inst.t*.51
        cv.clear(0)
        d.at(nx,ny+3*sin(5*t)*nz,nz)
        gestos.cabeca(estado,t,olhar)
        cv.restore()
        cv.flush()
        np.maximum(cabeca,alpha[:400,:420],out=cabeca)
        cv.clear(0)
        gestos.apresentar(nx,ny,nz,estado,t,olhar,bracos)
        cv.flush()
        exigir(not alpha[:60].any(),f'Nico cobre a ilustração no quadro {n}')
        corpo=alpha[:400,:440].copy()
        cv.clear(0)
        balao(cv,plano,inst)
        cv.flush()
        exigir(not (alpha[:60].any() or alpha[:,:ESQUERDA].any()
                    or alpha[:,BOTOES:].any() or alpha[BASE-inicio:].any()),
               f'Balão fora da área segura ou sobre o desenho no quadro {n}')
        exigir(not np.logical_and(corpo,alpha[:400,:440]).any(),
               f'Nico e balão sobrepostos no quadro {n}')
    ys,xs=np.nonzero(cabeca)
    caixa=(int(xs.min()),int(ys.min()+inicio),int(xs.max()),int(ys.max()+inicio))
    exigir(seguro(*caixa) and caixa[1]>y+h*z,'Cabeça ou boné fora da área segura')
    return caixa

def simular(cv):
    """Sobreposição só para inspeção. Não faz parte do vídeo."""
    claro='fffdf4'
    marca='80ffe8'
    def texto(s,x,y,tam,tom=claro):
        cv.drawString(s,x,y,font(tam),d.paint(tom))
    pol=sk.Path()
    pol.moveTo(ESQUERDA,TOPO)
    for a,b in [(DIREITA,TOPO),(DIREITA,DEGRAU),(BOTOES,DEGRAU),(BOTOES,BASE),(ESQUERDA,BASE)]:
        pol.lineTo(a,b)
    pol.close()
    cv.save()
    cv.clipPath(pol,sk.ClipOp.kDifference)
    cv.drawColor(sk.ColorSetARGB(186,8,22,49))
    cv.restore()
    cv.drawPath(pol,d.paint('102340',7))
    cv.drawPath(pol,d.paint(marca,4))
    texto('SIMULAÇÃO   /   1080 × 1920',82,92,35,marca)
    texto('Área comum das três redes',82,153,48)
    texto('TOPO    288 px',121,258,31)
    texto('192 px',916,553,32)
    texto('120',27,773,32)
    texto('px',41,810,29)
    texto('300 px',830,906,33)
    for y in (1010,1170,1330,1490):
        cv.drawCircle(961,y,54,d.paint('0c1b3b',0,.44))
    cv.drawCircle(961,992,17,d.paint(claro))
    cv.drawOval(sk.Rect.MakeXYWH(932,1015,58,31),d.paint(claro))
    p=sk.Path()
    p.moveTo(961,1201)
    p.cubicTo(882,1143,946,1119,961,1153)
    p.cubicTo(976,1119,1040,1143,961,1201)
    cv.drawPath(p,d.paint(claro))
    cv.drawRoundRect(sk.Rect.MakeXYWH(929,1306,64,45),15,15,d.paint(claro))
    for x in (945,961,977):cv.drawCircle(x,1328,4,d.paint('283751'))
    p=sk.Path()
    p.moveTo(926,1516)
    p.quadTo(932,1474,965,1475)
    for x,y in ((965,1457),(1002,1488),(965,1518),(965,1500)):p.lineTo(x,y)
    p.quadTo(944,1496,926,1516)
    cv.drawPath(p,d.paint(claro))
    texto('BASE    672 px',121,1311,31)
    texto('@ Nome do canal',75,1554,46)
    texto('Descrição • legendas da plataforma',75,1626,39)
    texto('Botões e navegação',75,1688,39)
    cv.drawLine(72,1770,1008,1770,d.paint('9dabbc',5))
    cv.drawLine(72,1770,337,1770,d.paint(marca,6))
    texto('Máscara de referência, sem escala de aparelho.',74,1855,32,marca)
