"""Prancheta vetorial de uma composição por vez. Unidades em pixels do quadro final."""
from contextlib import contextmanager
from html import escape
from math import isfinite
from .layout import ESCALA_CENA, ORIGEM_X, ORIGEM_Y
from .tempo import W, HEIGHT, FIM_DA_CENA, u, step, mix

N="#123349"
TEAL="#007f83"
GOLD="#ffb534"
MOVE="#00857e"
WHITE="#fffef4"
def url(k):return f"url(#{k})"
def num(n):return f"{n:.5f}".rstrip("0").rstrip(".") if isinstance(n,float) else str(n)
parts=[]
def put(line):parts.append(line)
def group(key="", transform="", extra=""):
    idtag=f' id="{key}"' if key else ""
    tr=f' transform="{transform}"' if transform else ""
    put(f"<g{idtag}{tr} {extra}>")
def end():put("</g>")
def styl(fill,stroke,w,extra):
    return f'fill="{fill}" stroke="{stroke if w else "none"}" stroke-width="{w}" {extra}'
def path(d,f="none",s=N,w=5,e=""):
    put(f'<path d="{d}" {styl(f,s,w,e)}/>')
def box(x,y,w,h,r=0,f=WHITE,s=N,b=5,e=""):
    put(f'<rect x="{num(x)}" y="{num(y)}" rx="{r}" width="{num(w)}" height="{num(h)}" {styl(f,s,b,e)}/>')
def oval(x,y,rx,ry,f,s=N,b=4,e=""):
    put(f'<ellipse cx="{num(x)}" cy="{num(y)}" rx="{rx}" ry="{ry}" {styl(f,s,b,e)}/>')
def circ(x,y,r,f=WHITE,s=N,b=4,e=""):oval(x,y,r,r,f,s,b,e)
_noturno=False
def txt(x,y,t,size=38,col=N,anchor="middle",e=""):
    if _noturno and col in (N,"#3e6869"):
        put(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="DejaVu Sans, Verdana, sans-serif" font-weight="bold" font-size="{size}" fill="#102142" stroke="#102142" stroke-width="8">{escape(t)}</text>')
        col=WHITE if col==N else "#c3e4ff"
    put(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-family="DejaVu Sans, Verdana, sans-serif" font-weight="bold" font-size="{size}" fill="{col}" stroke="none" {e}>{escape(t)}</text>')
def grad(k,colors,hor=False):
    put(f'<linearGradient id="{k}" x2="{int(hor)}" y2="{int(not hor)}">')
    for off,c in colors:put(f'<stop offset="{off}%" stop-color="{c}"/>')
    put('</linearGradient>')
def arrow(x,y,a=0,scale=1,fill=WHITE,edge="none"):
    group(transform=f"translate({x} {y}) rotate({a}) scale({scale})")
    path("M-19 -5 H1 V-13 L20 0 1 13 V5 H-19Z",fill,edge,1.6 if edge!="none" else 0)
    end()
def rivet(x,y,r=7,fill="#99ede3"):
    circ(x,y+2,r+1,"#12435a",N,1)
    circ(x,y,r,fill,N,2)
    path(f"M{x-r*.5} {y-r*.18} q2 -4 {r*.7} -3","none",WHITE,2)
def leader(d,x,y):
    path(d,"none",WHITE,10)
    path(d,"none",N,3.4)
    circ(x,y,6,N,WHITE,2.5)
def screw(x,y,r=11):
    circ(x,y,r,url("brass"),N,3)
    path(f"M{x-r*.43} {y+r*.39} l{r*.86} {-r*.78}","none","#945322",2.5)
def defs():
    put("<defs>")
    grad("sky",[(0,"#fff6df"),(45,"#fffaf0"),(100,"#e5f6f2")])
    grad("brass",[(0,"#fff0a6"),(27,"#ffd458"),(68,"#ffae2e"),(100,"#dc691d")])
    grad("wheel",[(0,"#ff7961"),(40,"#f34843"),(100,"#b42138")])
    put('<pattern id="dots" width="32" height="32" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="1.6" fill="#467b7a" opacity=".12"/></pattern>')
    put(f'<clipPath id="cena"><rect x="{-ORIGEM_X/ESCALA_CENA}" width="{W/ESCALA_CENA}" height="{FIM_DA_CENA}"/></clipPath>')
    put('<clipPath id="janela"><rect x="44" y="48" rx="44" width="992" height="624"/></clipPath>')
    put('</defs>')

def iniciar(familia="cotidiano",redes=False):
    from .cenarios import desenhar_fundo, escuro
    global _noturno
    _noturno=escuro(familia)
    parts.clear()
    put(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{HEIGHT}" viewBox="0 0 {W} {HEIGHT}" stroke-linejoin="round" stroke-linecap="round">')
    defs()
    desenhar_fundo(familia)
    if redes:
        group()
        group()
        return
    group(transform=f'translate({ORIGEM_X} {ORIGEM_Y}) scale({ESCALA_CENA})')
    group(extra='clip-path="url(#cena)"')

def fechar():
    end()
    end()
    put('</svg>')
    return ''.join(parts).encode('utf8')

@contextmanager
def camada(transform="",opacity=1,extra=""):
    group(transform=transform,extra=f'opacity="{u(opacity):.5f}" {extra}')
    try:
        yield
    finally:
        end()

def encaixe(origem,destino):
    """Preserva a área inteira, sem distorção, esticamento ou corte."""
    x,y,w,h=origem
    a,b,l,r=destino
    if not all(isfinite(v) for v in (*origem,*destino)) or min(w,h,l,r)<=0:
        raise ValueError("Caixa inválida para o zoom")
    escala=min(l/w,r/h)
    return escala, a+(l-w*escala)/2-x*escala, b+(r-h*escala)/2-y*escala

def zoom(desenhar,origem,destino=(62,66,956,588),abertura=1):
    escala,x,y=encaixe(origem,destino)
    z=step(0,1,abertura)
    cx,cy=destino[0]+destino[2]/2,destino[1]+destino[3]/2
    with camada(f'translate({cx} {cy}) scale({.82+.18*z}) translate({-cx} {-cy}) translate({x} {y}) scale({escala})',z):
        desenhar()

def transicao(antes,depois,progresso):
    """Duas vistas inteiras encolhem e crescem em regiões contíguas da janela."""
    a=step(0,1,progresso)
    for fn,sz,direcao in ((antes,1-a,1),(depois,a,-1)):
        if sz<.001:continue
        with camada(f'translate(540 {360+direcao*312*(1-sz)}) scale({sz}) translate(-540 -360)',step(.04,.39,sz)):
            fn()

def painel(desenhar,abertura=1,fundo='#eff9f4',pontos=True):
    """Janela da vista ampliada. O desenho principal continua visível logo abaixo."""
    global _noturno
    z=u(abertura)
    if z<.001:return
    with camada(f'translate(540 360) scale({.82+.18*z}) translate(-540 -360)',step(.05,.98,z)):
        box(34,48,1012,652,55,'#2a6d6a',N,0,'opacity=".16"')
        box(30,34,1020,652,56,'#fbfbec',N,6)
        box(42,46,996,628,46,fundo,'#88c9bc',4)
        with camada(extra='clip-path="url(#janela)"'):
            if pontos:box(44,48,992,624,44,url('dots'),N,0)
            tema_original=_noturno
            _noturno=False
            try:desenhar()
            finally:_noturno=tema_original
        for x in (68,1012):
            for y in (76,645):screw(x,y,10)

def seguir(x=529,y=885,opacidade=1):
    with camada(f'translate({x-529} {y-885})',opacidade):
        box(529,885,440,108,54,N,N,0)
        box(535,879,428,100,50,url('wheel'),N,5)
        circ(594,929,27,WHITE,N,0)
        path("M580 929 H608 M594 915 V943","none","#e53731",7)
        txt(787,943,"Seguir o Nico",41,WHITE)

def rotulo(x,y,nome,trajeto,alvo,tamanho=48):
    leader(trajeto,*alvo)
    txt(x,y,nome,tamanho,N,e='paint-order="stroke"')

def realce(x,y,r,pulso=0,cor="#efa226"):
    circ(x,y,r+2*pulso,'none',WHITE,10)
    circ(x,y,r+2*pulso,'none',cor,6)

def pausa(x=485,y=883,opacidade=1):
    """Aparece apenas numa parada didática intencional."""
    with camada(f'translate({x} {y})',opacidade):
        box(0,0,510,107,50,N,N,0)
        box(33,30,15,44,6,'#ffcb5b',N,0)
        box(61,30,15,44,6,'#ffcb5b',N,0)
        txt(105,67,'pausa para olhar',40,WHITE,'start')
