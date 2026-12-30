"""Cena 12. Uma vista da superfície e o alinhamento que a explica."""
from dataclasses import dataclass
from math import sqrt, hypot
from modelo import palco as p
from modelo.leitura import exigir
from .ceu import paisagem
from .astros import sol, lua, terra

@dataclass(frozen=True)
class Astro:
    x: float
    r: float

@dataclass(frozen=True)
class Alinhamento:
    sol: Astro=Astro(195,155)
    lua: Astro=Astro(532,66)
    terra: Astro=Astro(879,142)
    y: float=1068

    @property
    def observador(self):
        return self.terra.x-self.terra.r

    @property
    def fim(self):
        return self.lua.x+self.lua.r*(self.lua.x-self.sol.x)/(self.sol.r-self.lua.r)

    @property
    def tangente(self):
        # Distância perpendicular da reta a cada centro = raio correspondente.
        d=self.fim-self.lua.x
        return self.lua.r/sqrt(d*d-self.lua.r**2)

    def metade(self,x):
        return self.tangente*(self.fim-x)

    def validar(self):
        s,m,e=self.sol,self.lua,self.terra
        exigir(s.r>m.r>0 and e.r>0,'Raios incompatíveis')
        exigir(0<s.x-s.r and s.x+s.r<m.x-m.r and m.x+m.r<self.observador and e.x+e.r<1080,'Alinhamento inválido')
        exigir(self.fim>self.observador and self.metade(self.observador)>0,'A sombra total não alcança o observador')
        exigir(m.r/(self.observador-m.x)>s.r/(self.observador-s.x),'O disco do Sol não está totalmente coberto')
        for obj in (s,m):
            exigir(abs(self.metade(obj.x)/hypot(1,self.tangente)-obj.r)<1e-6,'Raio de luz não tangente')


def esquema(a):
    s,m,e=a.sol,a.lua,a.terra
    y=a.y
    # Representar o cone de sombra total. Os dois segmentos saem tangentes ao Sol.
    sx=s.x+s.r**2/(a.fim-s.x)
    mx=m.x+m.r**2/(a.fim-m.x)
    sy=a.metade(sx)
    my=a.metade(mx)
    p.put('<defs>')
    p.grad('luz',[(0,'#ffda52'),(100,'#ffefac')],True)
    p.grad('sombra',[(0,'#273456'),(100,'#506295')],True)
    p.put('</defs>')
    p.path(f'M{sx} {y-sy} L{mx} {y-my} V{y+my} L{sx} {y+sy}Z',p.url('luz'),p.N,0,'opacity=".58"')
    for k in (-1,1):
        p.path(f'M{sx} {y+k*sy} L{mx} {y+k*my}','none','#ef982c',5)
    p.path(f'M{mx} {y-my} L{a.fim} {y} L{mx} {y+my}Z',p.url('sombra'),p.N,3)
    sol(s.x,y,s.r)
    lua(m.x,y,m.r)
    terra(e.x,y,e.r)
    for nome,obj in (('Sol',s),('Lua',m),('Terra',e)):
        fim=y-obj.r-5
        p.rotulo(obj.x,813,nome,f'M{obj.x} 838 V{fim}',(obj.x,fim),55)
    # O ponto amarelo marca o observador no lado iluminado da Terra.
    p.circ(a.observador,y,20,p.WHITE,p.N,4)
    p.circ(a.observador,y,10,'#ffbd26',p.N,3)
    p.rotulo(537,1320,'Sombra da Lua','M537 1262 V1196 L642 1073',(642,1073),50)
    p.txt(537,1410,'Esquema fora de escala',32,'#3e6869')

class Totalidade:
    cenas=(12,)
    def __init__(self):
        self.sistema=Alinhamento()

    def conferir(self,inst):
        exigir(inst.cena in self.cenas,'Somente a vista da totalidade foi preparada para aprovação')
        self.sistema.validar()

    def desenhar(self,inst):
        area=(44,48,992,624)
        p.painel(lambda:p.zoom(paisagem,area,area),pontos=False)
        esquema(self.sistema)
