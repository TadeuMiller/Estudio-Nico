"""Cenários reutilizáveis com planos de fundo, meio e primeiro plano."""
from math import sin,cos,pi
from random import Random
from unicodedata import normalize,combining
from .palco import put, box, path, circ, oval, camada, url, grad, N, WHITE


def escolher(familia=None):
    texto='cotidiano' if familia is None else familia
    nome=''.join(c for c in normalize('NFD',texto.lower().strip()) if not combining(c)).replace(' ','_')
    if nome not in FAMILIAS:
        raise ValueError(f"Família desconhecida {texto}")
    return nome


def escuro(familia):
    return escolher(familia) in ('espaco','corpo_humano')


def fundo(cores):
    put('<defs>')
    grad('ambiente',cores)
    put('</defs>')
    box(0,0,1080,1920,0,url('ambiente'),N,0)


def luz(nome,cor):
    put(f'<defs><radialGradient id="{nome}"><stop stop-color="{cor}" stop-opacity=".87"/>'
        f'<stop offset="100%" stop-color="{cor}" stop-opacity="0"/></radialGradient></defs>')


def brilho(x,y,r,cor):
    with camada(f'translate({x} {y}) scale({r/12})'):
        path("M0 -15 Q1 -1 12 0 Q1 1 0 15 Q-1 1 -12 0 Q-1 -1 0 -15Z",cor,N,0)


def espaco():
    fundo([(0,'#091737'),(33,'#102652'),(53,'#1c3263'),(65,'#435590'),
           (73,'#d78798'),(78,'#ffc88c'),(95,'#274276')])
    luz('nebulosa','#5966cb')
    luz('gas','#16b5bf')
    luz('poeira','#bd84f7')
    for x,y,r,c in [(920,440,520,'gas'),(110,768,488,'nebulosa'),(59,314,329,'poeira'),
                    (745,1170,550,'nebulosa')]:
        oval(x,y,r,r*.91,url(c),N,0,'opacity=".53"')
    g=Random(8001)
    with camada('rotate(-26 540 636)'):
        for i in range(35):
            oval(g.randrange(-100,1240),g.randrange(408,672),g.randrange(120,414),
                 g.randrange(35,165),url('poeira'),N,0,'opacity=".048"')
        for i in range(570):
            circ(g.randint(-200,1200),g.gauss(525,85),g.uniform(.45,1.9),'#e7e5ff',N,0,'opacity=".31"')
    for i in range(381):
        x,y=g.randint(0,1080),g.randint(0,1350)
        c=g.choice(('#d6defb','#fff9cc','#d1fbff'))
        circ(x,y,g.uniform(.5,2.6),c,N,0,f'opacity="{g.uniform(.26,.9)}"')
    for x,y,z in [(69,169,12),(1018,347,10),(980,561,8),(348,611,6),(67,741,8),
                  (83,1003,7),(957,1099,11),(399,1032,6),(1055,774,9),(662,1288,6)]:
        circ(x,y,z*3,url('nebulosa'),N,0)
        brilho(x,y,z,'#fff3c8')
    # Luz difusa atrás do esquema para destacar também as áreas escuras dos desenhos.
    luz('arco_nebulosa','#9bdffa')
    oval(582,873,644,226,url('arco_nebulosa'),N,0,'opacity=".69"')
    # Horizonte observado do solo. As cristas sobrepostas afastam o céu do plano de Nico.
    path('M0 1264 L92 1284 186 1245 310 1348 412 1289 469 1314 558 1256 632 1282 705 1250 766 1286 911 1206 991 1267 1080 1240 V1920 H0Z','#626293',N,0)
    path('M380 1308 L412 1289 469 1314 415 1302 399 1315Z M800 1267 L911 1206 981 1261 911 1225 891 1248 875 1242Z','#eba9ae',N,0)
    path('M0 1292 L132 1395 305 1340 425 1385 490 1332 594 1368 631 1355 694 1371 799 1308 875 1321 1025 1251 1080 1281 V1920 H0Z','#394877',N,0)
    path('M0 1341 L122 1416 292 1465 379 1469 488 1440 603 1457 728 1390 859 1377 989 1332 1080 1314 V1920 H0Z','#192f55',N,0)
    for i in range(52):
        x=g.randrange(1080)
        if 64<x<383:continue
        y=1530-185*(x/1080)**2
        with camada(f'translate({x} {y}) scale({g.uniform(.42,1.35)})'):
            path('M0 -95 L-18 -45 -10 -48 -25 -15 -14 -20 -32 15 32 15 14 -20 25 -15 10 -48 18 -45Z','#162747',N,0)
    path('M0 1515 Q381 1546 1080 1320 V1920 H0Z','#122649',N,0)
    path('M0 1721 Q162 1746 382 1719 T1080 1678 V1920 H0Z','#48618b',N,0)
    path('M0 1742 Q211 1765 406 1733 T1080 1721 V1920 H0Z','#30476b',N,0)
    for i in range(48):
        x,y=g.randrange(1080),g.randrange(1785,1920)
        oval(x,y,g.uniform(4,39),g.uniform(1,5),g.choice(('#4b6889','#253a5a')),N,0)
    path('M0 1791 L42 1806 78 1882 294 1892 354 1871 430 1883 559 1841 748 1851 954 1820 1080 1826 V1920 H0Z','#192c4c',N,0)


def engrenagem(x,y,r,cor):
    with camada(f'translate({x} {y}) scale({r/100})'):
        for i in range(14):
            with camada(f'rotate({360*i/14})'):
                box(-9,73,18,27,3,cor,N,0)
        for i in range(3):
            with camada(f'rotate({60*i})'):
                box(-8,-70,16,140,0,cor,N,0)
        circ(0,0,70,'none',cor,23)
        circ(0,0,19,'none',cor,14)


def assoalho(y,perto,longe,veio):
    put('<defs>')
    grad('piso',[(0,longe),(100,perto)])
    put('</defs>')
    box(0,y,1080,1920-y,0,url('piso'),N,0)
    for x in range(-2300,3600,300):
        ini=486+(x-486)*.22
        path(f'M{ini} {y} L{x} 1920','none',veio,4,'opacity=".49"')
    for j in range(1,9):
        yy=y+(1920-y)*(j/9)**2
        box(0,yy,1080,3,0,veio,N,0,'opacity=".59"')
        box(0,yy+4,1080,2,0,'#ffedbb',N,0,'opacity=".42"')


def maquinas():
    # Oficina industrial. Luz quente de uma janela em arco, vigas, bancada e piso em perspectiva.
    fundo([(0,'#63453f'),(25,'#c98b5d'),(65,'#ce8559'),(100,'#503439')])
    g=Random(17)
    for j in range(25):
        for k in range(-1,8):
            box(k*157+j%2*77,63*j,152,58,6,g.choice(('#ad5940','#f39d69','#d77952')),N,0,'opacity=".36"')
    put('<defs>')
    grad('janela_oficina',[(0,'#9cd2d3'),(43,'#ffe8af'),(100,'#ffb660')])
    put('<clipPath id="vidro"><path d="M122 1163 V465 A418 418 0 0 1 958 465 V1163Z"/></clipPath></defs>')
    janela='M122 1163 V465 A418 418 0 0 1 958 465 V1163Z'
    path(janela,url('janela_oficina'),'#5b3d37',47)
    with camada(extra='clip-path="url(#vidro)"'):
        for x,y in [(124,375),(590,438),(719,285)]:
            path(f'M{x} {y} q27 -35 87 -27 q27 -60 99 -24 q50 -7 75 34 l63 17Z','#fff1c6',N,0)
        for i in range(14):
            x=g.randrange(110,950)
            box(x,g.randint(660,930),g.randrange(54,130),564,4,'#da975f',N,0,'opacity=".41"')
        for x in [275,455,625,805]:
            box(x,0,14,1190,0,'#a8754d',N,0,'opacity=".8"')
        for y in (362,659,949):
            box(60,y,960,15,0,'#ae7548',N,0)
        path('M112 362 Q534 -129 968 362','none','#a87446',14)
    path(janela,'none','#ecb36b',11)
    for x in (14,1010):
        box(x,0,56,1520,7,'#273842',N,0)
        box(x+6,0,9,1520,0,'#7e7470',N,0)
        for j in range(8):
            circ(x+33,85+j*177,7,'#9a8a78','#101f2e',2)
    for d in [1,-1]:
        with camada(f'translate({0 if d==1 else 1080} 0) scale({d} 1)'):
            path('M-40 379 L375 -16','none','#39353b',48)
            path('M-40 373 L375 -22','none','#977554',8)
            path('M55 844 H79 Q118 844 118 884 V1404','none','#623331',45)
            path('M55 844 H79 Q118 844 118 884 V1404','none','#ed9750',31)
            for yy in (927,1067,1122):
                box(94,yy,48,21,6,'#a96a42','#6e3b2f',5)
    path('M533 92 L787 147 L305 1499 H-78Z','#fff7c1',N,0,'opacity=".16"')
    path('M793 300 L917 378 L664 1523 H392Z','#fff6bf',N,0,'opacity=".20"')
    luz('lampe','#ffdf77')
    for x,y in ((144,266),(938,242)):
        path(f'M{x} 0 V{y}','none','#283239',10)
        circ(x,y+30,111,url('lampe'),N,0)
        circ(x,y+10,28,'#fffad0','#eec569',5)
        box(x-18,y-60,36,49,9,'#523d33',N,0)
        path(f'M{x-64} {y} q10 -40 64 -42 q49 0 64 42Z','#176062','#293540',7)
        box(x-69,y-5,138,14,5,'#efaa47','#4f393a',4)
    luz('reflexo_ambar','#fff0c9')
    oval(515,651,595,711,url('reflexo_ambar'),N,0,'opacity=".42"')
    box(0,1180,1080,323,0,'#664236',N,0)
    box(0,1170,1080,57,6,'#a8653e','#4b3630',6)
    box(0,1160,1080,24,6,'#f9c17a','#634333',6)
    for x in range(0,1080,266):
        box(x,1241,259,235,9,'#986044','#513839',7)
        box(x+81,1268,88,22,6,'#e6b771','#533631',6)
        box(x+15,1320,223,130,4,'#7a4a3d','#573537',6)
    for x,y,ra in [(-19,1240,119),(1004,1325,117),(849,1350,65)]:
        engrenagem(x+6,y+9,ra,'#493339')
        engrenagem(x,y,ra,'#344a56')
        circ(x,y,ra*.69,'none','#6e8284',4)
    assoalho(1480,'#935332','#ffd396','#793c2f')
    for i in range(50):
        x,y=g.randrange(1080),g.randrange(1480,1919)
        oval(x,y,g.randint(8,49),g.randint(1,3),'#f7bd74',N,0,'opacity=".41"')

def natureza():
    fundo([(0,'#54b8da'),(52,'#d8f4d2'),(83,'#ffeba8'),(100,'#9fcc77')])
    luz('luz_manha','#fff2a8')
    circ(879,193,290,url('luz_manha'),N,0)
    circ(879,193,89,'#fff3bc',N,0)
    for x,y,k in [(-52,196,1),(711,398,1.4),(318,582,.7)]:
        with camada(f'translate({x} {y}) scale({k})',.7):
            path('M0 0 Q10 -48 76 -47 Q112 -154 216 -92 Q270 -110 312 -32 Q352 -35 363 0Z',WHITE,N,0)
    for y,cor in [(850,'#94cec5'),(1005,'#6ebaa2'),(1170,'#479970')]:
        path(f'M-80 {y} q241 -320 430 0 q274 -194 410 0 q220 -300 400 0 V1920 H-80Z',cor,N,0)
    path('M0 1302 Q297 1145 614 1252 T1080 1190 V1920 H0Z','#9ccb55',N,0)
    path('M550 1230 C777 1388 112 1527 78 1920 H801 C320 1568 929 1423 558 1230Z','#ffd589',N,0)
    g=Random(25)
    for x in (34,1051):
        path(f'M{x} 1334 Q{x-23} 825 {x+29} 187','none','#734534',92)
        path(f'M{x} 1220 Q{x+30} 709 {x-7} 132','none','#bc7950',18)
        for _ in range(17):
            circ(x+g.randint(-202,172),g.randint(0,354),g.randint(93,179),
                 g.choice(['#236859','#38925b','#73b746']),N,0)
        for i in range(16):
            circ(x+g.randint(-124,120),g.randint(1220,1596),g.randint(62,121),
                 g.choice(['#21806a','#55a550','#71ba50']),N,0)
    for i in range(61):
        x=g.randrange(1080)
        y=g.choice([g.randrange(1835,1990),g.randrange(1480,1820) if x<62 or x>976 else 1980])
        with camada(f'translate({x} {y}) rotate({g.randint(-49,49)})'):
            path('M0 70 Q-75 10 -8 -80 Q29 -45 0 70Z',g.choice(['#155f59','#479944','#86c84b']),N,0)
            path('M0 69 L-6 -53','none','#abd452',4)


def corpo_humano():
    # Fundo microscópico abstrato. Evita sugerir sangue em todo assunto de anatomia.
    fundo([(0,'#10264b'),(46,'#155477'),(77,'#318b8f'),(100,'#144061')])
    luz('micro_a','#63e4cf')
    luz('micro_b','#a5a3ff')
    g=Random(122)
    for i in range(65):
        x,y=g.randrange(1080),g.randrange(1920)
        circ(x,y,g.randint(38,145),url(g.choice(['micro_a','micro_b'])),N,0,'opacity=".21"')
    for i in range(132):
        x,y=g.randrange(1080),g.randrange(1920)
        circ(x,y,g.uniform(1,6),'#baecf7',N,0,'opacity=".34"')
    for x,y,r,k in [(-15,371,202,.41),(1075,296,181,.42),(980,932,110,.17),
                    (320,1140,115,.15),(1090,1352,168,.57),(66,1824,194,.45),(873,2010,243,.8)]:
        with camada(f'translate({x} {y}) scale({r/100})',k):
            path('M-85 -39 C-42 -132 65 -110 93 -24 S43 108 -25 98 Q-121 80 -85 -39Z','#329eae','#9af9ed',4)
            oval(0,18,43,36,'#40589b','#a7eae0',3)
            for j in range(25):
                a=g.uniform(0,2*pi)
                circ(65*cos(a),62*sin(a),g.uniform(1,6),'#91ffec',N,0)
    for j,c in enumerate(['#186986','#155779','#133b63']):
        path(f'M0 {1630+j*102} C410 {1510+j*134} 721 {1910+j*48} 1080 {1600+j*93} V1920 H0Z',c,N,0)


def cotidiano():
    fundo([(0,'#a8dcdf'),(55,'#fff0cb'),(93,'#edb679'),(100,'#e8a367')])
    box(123,82,835,825,43,'#85cfee','#ffffff',35)
    for x,y in [(178,310),(604,417)]:
        path(f'M{x} {y} q15 -57 60 -46 q58 -122 144 -17 q53 0 69 63Z',WHITE,N,0)
    for i in range(8):
        box(136+101*i,741-(i*85)%210,110,152+(i*85)%210,4,'#5c9eb6',N,0)
    box(529,83,24,824,0,WHITE,N,0)
    box(127,486,831,21,0,WHITE,N,0)
    box(70,899,934,45,16,'#c97c45','#935532',6)
    for d in (1,-1):
        with camada(f'translate({0 if d==1 else 1080} 0) scale({d} 1)'):
            path('M-8 0 H313 Q259 375 118 611 Q197 747 200 1026 H-10Z','#238687',N,0)
            path('M218 0 Q224 275 93 601 M149 0 Q173 285 56 558','none','#47b5ad',25)
            box(5,584,139,49,18,'#f5bb50','#a9623e',6)
    box(0,1268,1080,267,0,'#b86e47',N,0)
    box(0,1250,1080,45,5,'#f9ce88','#8f5234',5)
    for x in range(0,1080,288):
        box(x+22,1316,250,203,8,'#995c3d',N,0)
        for i,c in enumerate(['#d2584a','#27988b','#f4bc55','#8fc5cb','#e5794e']):
            box(x+35+46*i,1340+(41*i)%63,43,170-(41*i)%63,5,c,'#704638',3)
    assoalho(1535,'#bd774a','#ffdfa9','#a56641')
    oval(514,1810,649,143,'#2d9095','#85d3c6',16)
    oval(514,1810,558,98,'none','#abe1cc',7)


FAMILIAS={'espaco':espaco, 'natureza':natureza, 'maquinas':maquinas,
          'corpo_humano':corpo_humano, 'cotidiano':cotidiano}


def desenhar_fundo(familia):
    FAMILIAS[escolher(familia)]()
