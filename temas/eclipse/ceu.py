"""Aparência do céu na totalidade. Arte vetorial própria, sem fotos ou serviços externos."""
from math import pi, cos, sin
from random import Random
from modelo.palco import (box, path, circ, txt, put, url, grad, camada, WHITE)


def radial(nome,cores,cx='.5',cy='.5',r='.5'):
    put(f'<radialGradient id="{nome}" cx="{cx}" cy="{cy}" r="{r}">')
    for off,cor,op in cores:
        put(f'<stop offset="{off}%" stop-color="{cor}" stop-opacity="{op}"/>')
    put('</radialGradient>')


def estrela(x,y,k):
    with camada(f'translate({x} {y}) scale({k})'):
        path('M0 -13 Q1 -2 10 0 Q1 1 0 13 Q-1 1 -10 0 Q-1 -2 0 -13Z','#fffadb',WHITE,0)


def coroa():
    """A cromosfera rosada é fina. A coroa é clara e difusa, sem disco solar exposto."""
    g=Random(7387)
    put('<defs>')
    radial('aureola',[(0,'#ffffff',1),(32,'#ffffff',1),(40,'#c0f6ff',.89),
                      (54,'#7cc9ff',.41),(77,'#728adb',.20),(100,'#849bfb',0)])
    radial('perola',[(0,'#ffffff',1),(48,'#ffffff',1),(53,'#fcffff',.98),
                     (57,'#dcf7ff',.73),(66,'#d1f2ff',.27),(85,'#bddfff',.06),(100,'#ffffff',0)])
    grad('disco',[(0,'#111c40'),(45,'#0b1632'),(100,'#050e24')])
    put('</defs>')
    with camada('translate(540 290)'):
        circ(0,0,367,url('aureola'),WHITE,0)
        # Filamentos e feixes curvos distribuídos de forma determinística.
        for i in range(144):
            a=2*pi*i/144
            l=181+g.random()*56+110*abs(cos(a+.21))**13+26*(sin(a*5)**2)
            w=6+g.random()*24
            curva=sin(2*a)*25+g.random()*8
            with camada(f'rotate({i*2.5})',.042+.11*g.random()):
                path(f'M119 {-w} Q184 {curva} {l} {curva*2} Q180 {curva*.7+w*.6} 119 {w}Z','#dcf9ff',WHITE,0)
        circ(0,0,268,url('perola'),WHITE,0)
        for a,z in [(16,.62),(55,1.06),(68,.55),(111,.64),(185,.86),(192,.53),(240,.91),(283,.52),(321,.82)]:
            with camada(f'rotate({a}) translate(133 0) scale({z})'):
                path('M0 -18 Q10 -12 10 -6 C25 0 21 9 15 10 Q15 1 8 4 L7 15 0 20Z','#ff7788',WHITE,1)
        circ(0,0,137,url('disco'),'#fffef5',3)
        path('M-132 -17 A134 134 0 0 1 -36 -129','none','#27395a',2)


def pino(x,y,h,cor):
    with camada(f'translate({x} {y}) scale({h/100})'):
        path('M-3 0 L-2 -22 -29 -20 -14 -41 -23 -38 -11 -57 -17 -56 -5 -84 0 -100 8 -77 16 -59 11 -60 22 -39 13 -42 29 -22 3 -24 4 0Z',cor,cor,0)


def paisagem():
    put('<defs>')
    grad('noite',[(0,'#081d42'),(40,'#214879'),(61,'#56649c'),(74,'#cf7ca4'),
                  (83,'#ffad8c'),(89,'#ffe08d'),(100,'#ffdca2')])
    grad('serra',[(0,'#495685'),(100,'#846897')])
    grad('lago',[(0,'#e9a1a4'),(40,'#957aac'),(100,'#334e7e')])
    put('</defs>')
    box(44,48,992,624,0,url('noite'),WHITE,0)
    g=Random(5173)
    for i in range(106):
        x,y=g.uniform(60,1020),g.uniform(58,463)
        if (x-540)**2+(y-290)**2>218**2:
            circ(x,y,g.uniform(.7,2.7),'#fffded',WHITE,0,f'opacity="{g.uniform(.25,.94)}"')
    for x,y,k in [(157,209,.93),(284,136,.61),(935,173,.69),(819,270,.87),(221,329,.6),(882,388,.51)]:
        estrela(x,y,k)
    coroa()
    for x,y,z in ((69,394,1),(1011,462,-1),(111,470,.83),(987,367,-.65)):
        with camada(f'translate({x} {y}) scale({z} {abs(z)})',.55):
            path('M0 9 Q20 5 51 5 Q62 -5 78 -3 Q96 -23 117 -6 Q140 -8 156 2 L223 10Z','#e89bc2',WHITE,0)
            path('M35 15 L183 15 M210 22 L246 22','none','#ffddb6',3)
    path('M36 410 L99 398 157 439 178 428 233 480 284 464 309 473 368 437 403 474 463 492 504 527 601 488 632 505 696 444 724 459 798 391 827 422 855 414 948 490 1039 425 1040 620 H35Z',url('serra'),WHITE,0)
    path('M283 488 L368 437 403 474 368 457 346 476 347 463Z M721 464 L798 391 827 422 806 414 787 431 788 417Z M99 398 L157 439 107 417 131 445Z','#d996aa',WHITE,0)
    path('M35 455 L139 461 253 516 347 495 433 526 534 541 652 518 712 509 795 461 832 479 947 412 1040 445 V626 H35Z','#334d74',WHITE,0)
    box(45,545,990,133,0,url('lago'),WHITE,0)
    for j in range(27):
        x,y=g.randrange(250,787),g.randrange(547,628)
        path(f'M{x} {y} h{g.randint(12,116)}','none','#ffd5c1',g.choice((1,2,3)),'opacity=".59"')
    path('M35 517 Q191 507 348 561 L230 564 432 618 H704 L809 568 733 559 Q821 523 1046 482 V684 H35Z','#16334f',WHITE,0)
    for lado in (1,-1):
        with camada(f'translate({0 if lado==1 else 1080} 0) scale({lado} 1)'):
            for j in range(22):
                x=52+j*12+g.randint(-6,7)
                if lado==1:
                    t=(x-35)/313
                    linha=517-20*t+54*t*t
                else:
                    t=(((176*176+548*(347-x))**.5)-176)/274
                    linha=559-72*t-5*t*t
                pino(x,linha+2,95*(1-j/23)*g.uniform(.47,1.23),'#16334f')
            for x,h in ((74,199),(112,246),(162,165),(208,110),(251,86),(294,55)):
                pino(x,644,h*g.uniform(.86,1.1),'#0a233d')
    path('M40 580 Q212 575 380 586 Q552 577 714 586 Q849 580 1041 564 V691 H40Z','#0a233d',WHITE,0)
    txt(540,645,'Eclipse total',52,WHITE)
