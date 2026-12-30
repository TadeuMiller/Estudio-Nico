"""Expressões do Nico e desenho dos lábios durante a fala visual e o repouso."""
import json
import math
from pathlib import Path
from dataclasses import dataclass
import skia as sk
from . import desenho as d

ROSTOS=json.loads(Path(__file__).with_name("expressoes.json").read_text("utf8"))
SORRISO=(22,0,0,0,6.4)
GANHO_ABERTURA=1.30

@dataclass(frozen=True)
class Estado:
    face: tuple
    piscar: float
    gesto: float
    expressao: str
    boca: tuple = SORRISO

def misturar(a,b,t):
    return tuple(x+(y-x)*t for x,y in zip(a,b))

def desenhar(estado,t,olhar):
    face,boca,pisca,gesto=estado.face,estado.boca,estado.piscar,estado.gesto
    altura,sobr,assim,ang,sorr,_,camera,pup=face
    for lado in (-1,1):
        x=43*lado
        d.oval(x*1.45,44,17,7+sorr*.17,"e88b65",0)
        h=altura*(1-pisca)
        if h<4:d.arc(x-21,12,x,1,x+21,12,5)
        else:
            d.oval(x,11,24,h,d.white,4)
            clip=sk.Path()
            clip.addOval(sk.Rect.MakeXYWH(x-22,11-h+1,44,2*h-2))
            d.c.save()
            d.c.clipPath(clip,doAntiAlias=True)
            dx=9*olhar[0]*(1-camera)+1.5*math.sin(t*2.3)
            dy=7*olhar[1]*(1-camera)+1.2*math.sin(t*3.1)+gesto*.2
            px=x+dx-lado*1.3
            d.oval(px,13+dy,12*pup,16*pup,d.ink,0)
            d.oval(px-3.5,6+dy,4.3,5.2,d.white,0)
            d.oval(px+4,18+dy,1.9,2,"BDDDFA",0)
            d.c.restore()
        y=sobr+lado*assim+2*pisca+1.1*math.sin(4*t)-gesto*.55
        d.arc(x-18,y-ang*lado,x,y-10,x+18,y+ang*lado,6.6)
    d.arc(-6,32,0,39,7,32,4)
    desenhar_boca(boca)


def desenhar_boca(pose):
    w,h,dentes,lingua,curva = pose
    centro = 64.4
    canto = centro-curva
    if h < 1:
        d.arc(-w,canto,0,centro+curva,w,canto,4.8)
        return

    # Escala só a abertura vertical, mantendo o ponto de apoio e a largura.
    h *= GANHO_ABERTURA
    topo = centro-.45*h
    base = topo+h
    forma = sk.Path()
    forma.moveTo(-w,canto)
    forma.cubicTo(-w,canto+.7*(topo-canto),-.57*w,topo,0,topo)
    forma.cubicTo(.57*w,topo,w,canto+.7*(topo-canto),w,canto)
    forma.cubicTo(w,canto+.64*(base-canto),.53*w,base,0,base)
    forma.cubicTo(-.53*w,base,-w,canto+.64*(base-canto),-w,canto)
    forma.close()
    d.c.drawPath(forma,d.paint("602137"))
    d.c.save()
    d.c.clipPath(forma,doAntiAlias=True)
    if lingua:
        d.oval(0,base+1,w*.68,min(11,h*.55)*lingua,"fa7181",0)
    if dentes:
        d.rect(-.85*w,topo-5,1.7*w,5+min(7.5,h*.62)*dentes,"fffaf1",4,0)
    d.c.restore()
    d.c.drawPath(forma,d.paint(d.ink,4.5))
