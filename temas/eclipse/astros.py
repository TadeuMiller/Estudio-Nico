"""Ilustrações didáticas do sistema Sol, Lua e Terra."""
from math import sin,cos,pi
from random import Random
from modelo.palco import (put, grad, url, camada, circ, path, oval, N, WHITE)
from .ceu import radial


def sol(x,y,r):
    put('<defs>')
    radial('sol',[(0,'#fffcad',1),(54,'#ffdd4a',1),(88,'#ff9d1e',1),(100,'#fa631a',1)],'.39','.33','.71')
    radial('brilho',[(0,'#ffd948',1),(63,'#ffde52',.85),(100,'#ffdd59',0)])
    put('</defs>')
    g=Random(42)
    with camada(f'translate({x} {y}) scale({r/155})'):
        circ(0,0,204,url('brilho'),N,0)
        for i in range(31):
            with camada(f'rotate({i*360/31})'):
                l=g.uniform(167,187)
                path(f'M139 -24 Q158 -11 {l} -12 Q{l-17} -2 151 15Z','#ffb21c','#f37d14',3)
        circ(0,0,155,url('sol'),'#cc511c',6)
        circ(0,0,150,'none','#ffe46b',4)
        for _ in range(75):
            a=g.random()*pi*2
            rr=g.uniform(34,144)
            circ(rr*cos(a),rr*sin(a),g.uniform(1.2,6),g.choice(['#ff8e1b','#fff8a6']),N,0,'opacity=".48"')
        for a in (-35,45,75,113,175,247):
            with camada(f'rotate({a})',.74):
                path('M110 -70 Q147 -34 129 17 Q127 27 132 48 Q105 34 111 10 Q129 -38 110 -70Z','#ff9924',N,0)
                path('M129 62 Q123 80 94 103','none','#ffe96f',7)
        path('M-127 -24 A130 130 0 0 1 -53 -117 M-30 -125 L-19 -128','none','#fff9b3',12)


def lua(x,y,r):
    put('<defs>')
    radial('lua',[(0,'#ffefcd',1),(35,'#d1d6df',1),(76,'#8c9ab4',1),(100,'#7382a0',1)],'.24','.3','.85')
    put('</defs>')
    with camada(f'translate({x} {y}) scale({r/66})'):
        circ(0,0,66,url('lua'),N,6)
        path('M-11 -64 C21 -47 18 36 -11 64 A65 65 0 0 0 -11 -64Z','#384969',N,0)
        for x1,y1,ra,rb in [(-27,-25,15,12),(-39,13,9,10),(-13,30,12,9),(-9,-4,6,5),(28,11,16,14),(33,-28,7,10),(12,44,6,5)]:
            oval(x1,y1,ra,rb,'#233960',N,0,'opacity=".36"')
            path(f'M{x1-ra} {y1} a{ra} {rb} 0 0 0 {ra*1.82} {rb*.55}','none',WHITE,2,'opacity=".49"')
        path('M-54 -22 Q-46 -43 -24 -53','none','#fff6cd',5)
        circ(0,0,66,'none',N,5)


def terra(x,y,r):
    put('<defs>')
    radial('oceano',[(0,'#83ede9',1),(41,'#38c6e7',1),(74,'#2284ce',1),(100,'#104490',1)],'.24','.28','.81')
    grad('continentes',[(0,'#cced7b'),(53,'#78d477'),(100,'#27a583')])
    put('<clipPath id="globo"><circle r="140"/></clipPath></defs>')
    with camada(f'translate({x} {y}) scale({r/142})'):
        circ(0,0,155,'#93e2e7',N,0,'opacity=".42"')
        circ(0,0,147,'#a3f4fb',N,0)
        circ(0,0,142,url('oceano'),N,5)
        with camada(extra='clip-path="url(#globo)"'):
            # Costas estilizadas das Américas e da margem atlântica da África.
            for litoral in (
                'M-141 -68 L-130 -114 -83 -155 -5 -139 -26 -120 -39 -115 -52 -96 -27 -83 -29 -102 -13 -111 2 -103 9 -88 28 -82 7 -75 -3 -66 -16 -63 -27 -48 -23 -31 -37 -41 -48 -43 -56 -37 -55 -26 -42 -28 -51 -16 -38 -8 -27 1 -33 8 -46 -5 -56 -11 -76 -17 -95 -48 -103 -64 -123 -77Z',
                'M-31 7 L-21 1 -10 4 2 1 15 10 27 12 32 21 57 27 67 35 59 51 50 57 47 72 32 86 21 105 12 111 7 126 11 135 -2 130 -9 115 -10 99 -18 76 -20 61 -36 49 -45 31Z',
                'M14 -147 L78 -141 70 -121 55 -108 42 -106 33 -91 20 -95 17 -116 6 -124Z',
                'M89 -96 L103 -107 108 -78 130 -87 156 -22 162 36 121 85 112 42 91 40 81 27 82 9 97 -12 98 -24 119 -29 112 -44 99 -38 105 -56 88 -64Z'):
                path(litoral,url('continentes'),'#197e76',3)
            path('M-38 -24 l16 1 7 6 M-8 -16 l9 2 M7 -13 l5 1','none','#b8e677',4)
            for x0,y0,k in [(-47,-70,.81),(-112,-46,.7),(35,-46,.7),(7,35,.95),(-114,48,.8),(47,93,.65)]:
                with camada(f'translate({x0} {y0}) scale({k})',.87):
                    path('M-30 1 Q-28 -4 -15 -6 Q-5 -17 6 -6 Q19 -9 25 -2 L45 2 L15 5 -36 5Z',WHITE,N,0)
                    path('M-24 10 H4 M-52 2 H-42','none',WHITE,3)
            path('M5 -142 C52 -100 65 61 0 145 A145 145 0 0 0 5 -142Z','#0a2658',N,0,'opacity=".59"')
            path('M-124 -49 A133 133 0 0 1 -42 -126','none','#ebfff7',6,'opacity=".9"')
        circ(0,0,142,'none',N,5)
