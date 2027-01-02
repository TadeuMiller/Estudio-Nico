"""Óptica geométrica em corte lateral. Todas as posições pertencem à mesma camada."""
from math import sqrt,radians,tan

from . import palco as p
from .leitura import exigir
from .movimento import numero,valor


def mapear(d,converter):
    """Usado na compilação dos canais e na leitura de cada quadro."""
    obrigatorios={'fonte','objeto','tela'}
    exigir(isinstance(d,dict) and obrigatorios<=d.keys()<=obrigatorios|{'raio','perfil','emissor','feixe'},
           'Indique fonte, objeto, tela e raio ou perfil na projeção')
    exigir(('raio' in d)!=('perfil' in d),'Escolha raio ou perfil para o objeto')
    r={}
    for k,n in [('fonte',2),('objeto',2),('tela',3),('feixe',2)]:
        if k in d:
            exigir(isinstance(d[k],list) and len(d[k])==n,'Dimensão inválida em '+k)
            r[k]=[converter(v) for v in d[k]]
    for k in ('emissor','raio'):
        if k in d:r[k]=converter(d[k])
    if 'perfil' in d:
        pts=d['perfil']
        exigir(isinstance(pts,list) and 3<=len(pts)<=32,'Use de 3 a 32 vértices no perfil')
        r['perfil']=[[numero(x),numero(y)] for x,y in pts]
    return r


def frente_poligono(pontos,inicio,fim):
    """Entre duas direções de vértices, o mesmo lado é o primeiro a interceptar o raio."""
    cortes=sorted({inicio,fim}|{y/x for x,y in pontos if inicio<y/x<fim})
    lados=list(zip(pontos,pontos[1:]+pontos[:1]))
    frente=[]
    for a,b in zip(cortes,cortes[1:]):
        # Um vértice pode coincidir com o limite do cone até o erro de ponto flutuante.
        if b-a<=1e-12*max(1,abs(a),abs(b)):continue
        meio=(a+b)/2
        candidatos=[]
        for (x,y),(u,v) in lados:
            if (y-meio*x)*(v-meio*u)>=0:continue
            # Interseção do segmento com a reta y = inclinação * x.
            dx,dy=u-x,v-y
            det=x*dy-y*dx
            candidatos.append((det/(dy-meio*dx),det,dx,dy))
        exigir(candidatos,'Perfil degenerado ou sem interseção')
        _,det,dx,dy=min(candidatos)
        for k in (a,b):
            x=det/(dy-k*dx)
            frente.append((x,k*x))
    return frente


def _raios(fonte,objeto,tela,*,raio=None,perfil=None,feixe=None):
    sx,sy=map(numero,fonte)
    ox,oy=map(numero,objeto)
    tx,topo,base=map(numero,tela)
    sinal=1 if tx>sx else -1
    dist=abs(tx-sx)
    dx,dy=(ox-sx)*sinal,oy-sy
    exigir(0<dx<dist and topo<base,'Objeto fora do caminho entre fonte e tela')
    if feixe is not None:
        a,b=map(numero,feixe)
        exigir(-89<a<b<89,'Ângulos do feixe fora dos limites')
        topo=max(topo,sy+dist*tan(radians(a)))
        base=min(base,sy+dist*tan(radians(b)))
    exigir((perfil is None)!=(raio is None),'Objeto indefinido')
    if raio is not None:
        r=numero(raio)
        exigir(0<r<min(dx,dist-dx),'Disco intercepta a fonte ou a tela')
        # Tangentes exatas à circunferência, inclusive para objeto fora do eixo.
        q=dx*dx-r*r
        h=r*sqrt(q+dy*dy)
        lo,hi=(dx*dy-h)/q,(dx*dy+h)/q
    else:
        pts=[(dx+sinal*numero(x),dy+numero(y)) for x,y in perfil]
        exigir(3<=len(pts)<=32 and all(0<x<dist for x,y in pts),'Perfil fora do caminho')
        direcoes=[y/x for x,y in pts]
        lo,hi=min(direcoes),max(direcoes)
        exigir(lo<hi,'Perfil sem espessura angular')
    if base<=topo:return None,None,[]
    luz=(topo,base)
    a=max(topo,sy+lo*dist)
    b=min(base,sy+hi*dist)
    # A borda é construída na ordem angular. Não existe luz atrás do obstáculo.
    pontos=[(sx,sy)]
    if a>=b:return luz,None,pontos+[(tx,topo),(tx,base)]
    if topo<a:pontos.extend([(tx,topo),(tx,a)])
    # Preserve a inclinação original nas tangências, sem projetar e dividir de novo.
    k1=max(lo,(topo-sy)/dist)
    k2=min(hi,(base-sy)/dist)
    if raio is None:
        frente=frente_poligono(pts,k1,k2)
    else:
        frente=[]
        for k in (k1,k2):
            x=(dx+k*dy-sqrt(max(0,r*r*(1+k*k)-(dy-k*dx)**2)))/(1+k*k)
            frente.append((x,x*k))
    pontos.extend((sx+sinal*x,sy+y) for x,y in frente)
    if b<base:pontos.extend([(tx,b),(tx,base)])
    return luz,(a,b),pontos


def projetar(fonte,objeto,tela,**forma):
    """Intervalos do feixe incidente e da oclusão na superfície, em pixels."""
    return _raios(fonte,objeto,tela,**forma)[:2]


def caminho(pontos):
    return 'M'+' L'.join(f'{p.num(x)} {p.num(y)}' for x,y in pontos)+'Z'


def desenhar(d,estado):
    dados=mapear(d,lambda v:valor(v,estado))
    sx,sy=dados.pop('fonte')
    raio=dados.pop('emissor',0)
    tx,topo,base=dados['tela']
    ox,oy=dados['objeto']
    exigir(0<=raio<=300,'Extensão de fonte inválida')
    # A faixa escura é a superfície receptora vista de lado. A luz só cobre
    # os intervalos atingidos. A soma visual das amostras aproxima a penumbra.
    esquerda=tx if tx>sx else tx-32
    p.box(esquerda-5,topo-6,42,base-topo+12,7,'#314363',p.N,3)
    amostras=17 if raio else 1
    for i in range(amostras):
        y=sy+(2*i/(amostras-1)-1)*raio if raio else sy
        luz,sombra,poligono=_raios((sx,y),**dados)
        if not luz:continue
        alpha=1-.38**(1/amostras)
        p.path(caminho(poligono),'#FFDC67','none',0,f'fill-opacity="{alpha}"')
        a,b=luz
        faixas=[luz] if not sombra else [(a,sombra[0]),(sombra[1],b)]
        for u,v in faixas:
            if u<v:p.box(esquerda,u,32,v-u,0,'#FFF3AF','none',0,
                         f'fill-opacity="{1-.015**(1/amostras)}"')
    if 'perfil' in dados:
        pts=[(ox+x,oy+y) for x,y in dados['perfil']]
        p.path(caminho(pts),'#EB704D',p.N,5)
    else:
        r=dados['raio']
        p.circ(ox,oy,r,'#344368',p.N,4)
        p.circ(ox-r*.28,oy-r*.22,r*.32,'#48577D','none',0)
    if raio:
        p.box(sx-8,sy-raio,16,2*raio,7,'#FFF1A0','#F49B36',3)
    else:
        p.circ(sx,sy,13,'#FFF5AF','#F4AA38',4)
        p.circ(sx,sy,6,'#FFFFFF','none',0)
