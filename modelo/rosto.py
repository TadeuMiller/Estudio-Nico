"""A atuação silenciosa usa somente olhos, sobrancelhas, inclinação e sorriso fixo."""
import json
import math
from pathlib import Path
from dataclasses import dataclass
import skia as sk
from . import desenho as d

ROSTOS=json.loads(Path(__file__).with_name("expressoes.json").read_text("utf8"))
SORRISO=(22,0,0,0,6)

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
    w,h,dentes,lingua,curva_boca=boca
    d.arc(-w,58,0,58+1.6*min(sorr,curva_boca+3),w,58,4.8)
