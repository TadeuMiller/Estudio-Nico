"""Óptica geométrica em corte lateral. Todas as posições pertencem à mesma camada."""
from math import sqrt,radians,tan

from . import palco as p
from .leitura import exigir
from .movimento import numero,valor


def mapear(d,converter):
    """Usado na compilação dos canais e na leitura de cada quadro."""
    obrigatorios={'fonte','objeto','tela'}
    exigir(isinstance(d,dict) and obrigatorios<=d.keys()<=obrigatorios|{'raio','perfil','emissor','feixe','largura'},
           'Indique fonte, objeto, tela e raio ou perfil na projeção')
    exigir(('raio' in d)!=('perfil' in d),'Escolha raio ou perfil para o objeto')
    r={}
    for k,n in [('fonte',2),('objeto',2),('tela',3),('feixe',2)]:
        if k in d:
            exigir(isinstance(d[k],list) and len(d[k])==n,'Dimensão inválida em '+k)
            r[k]=[converter(v) for v in d[k]]
    for k in ('emissor','raio','largura'):
        if k in d:r[k]=converter(d[k])
    if 'perfil' in d:
        pts=d['perfil']
        exigir(isinstance(pts,list) and 3<=len(pts)<=32,'Use de 3 a 32 vértices no perfil')
        r['perfil']=[[numero(x),numero(y)] for x,y in pts]
    return r


def vinculos(camadas,*,automatico=False):
    """Associa cada desenho à geometria da própria projeção, sem procurar nomes de peças."""
    efeitos=[(i,c['projecao']) for i,c in enumerate(camadas) if 'projecao' in c]
    ligados=[(i,c) for i,c in enumerate(camadas) if 'ancora' in c]
    if not ligados and not (automatico and efeitos):return {}
    exigir(len(efeitos)==1,'Vincule as peças a uma projeção por grupo')
    indice,projecao=efeitos[0]
    papeis={'fonte','objeto','tela'}
    exigir({c['ancora'] for _,c in ligados}==papeis,
           'A projeção precisa dos desenhos de fonte, objeto e tela vinculados')
    for i,c in ligados:
        exigir('arte' in c and 'percurso' not in c and (i<indice)==(c['ancora']=='tela'),
               'Desenhe a tela antes do efeito e os demais objetos depois')
        exigir(all(type(c.get(k,0)) in (int,float) for k in ('x','y')),
               'Anime a posição na projeção. O deslocamento da peça é fixo.')
    return {id(c):projecao for _,c in ligados}


def posicao(d,ancora,estado):
    if ancora!='tela':
        return tuple(valor(v,estado) for v in d[ancora])
    tx,a,b=(valor(v,estado) for v in d['tela'])
    largura=valor(d.get('largura',32),estado)
    sinal=1 if tx>valor(d['fonte'][0],estado) else -1
    return tx+sinal*largura/2,(a+b)/2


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
    largura=dados.pop('largura',32)
    exigir(0<largura<=2000,'Largura de projeção inválida')
    esquerda=tx if tx>sx else tx-largura
    amostras=17 if raio else 1
    for i in range(amostras):
        y=sy+(2*i/(amostras-1)-1)*raio if raio else sy
        luz,sombra,poligono=_raios((sx,y),**dados)
        if not luz:continue
        alpha=1-.38**(1/amostras)
        p.path(caminho(poligono),'#FFDC67','none',0,f'fill-opacity="{alpha}"')
        if not sombra:continue
        u,v=sombra
        op=1-.04**(1/amostras)
        if 'perfil' in dados:
            z=(tx-sx)/(ox-sx)
            pts=[(esquerda+largura/2+x*z,y+(oy-y+dy)*z) for x,dy in dados['perfil']]
            for eixo,limite,s in [(0,esquerda,1),(0,esquerda+largura,-1),(1,u,1),(1,v,-1)]:
                saida=[]
                for a,b in zip(pts,pts[1:]+pts[:1]):
                    dentro=(a[eixo]-limite)*s>=0
                    if dentro:saida.append(a)
                    if dentro!=((b[eixo]-limite)*s>=0):
                        f=(limite-a[eixo])/(b[eixo]-a[eixo])
                        saida.append(tuple(m+f*(n-m) for m,n in zip(a,b)))
                pts=saida
            if len(pts)>=3:p.path(caminho(pts),'#253657','none',0,f'fill-opacity="{op}"')
        else:
            p.box(esquerda,u,largura,v-u,0,'#253657','none',0,f'fill-opacity="{op}"')
