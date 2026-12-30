"""Texto aprovado -> cartões de leitura e atuação sem áudio. Não conhece o tema."""
from pathlib import Path
from functools import lru_cache
from math import cos, sin, pi, radians, degrees, atan2, isfinite
from bisect import bisect_right
from itertools import combinations
from .layout import (NICO_X,NICO_Y,NICO_Z,OMBRO_X,OMBRO_Y,CAIXA,LARGURA_TEXTO,mundo)
from .cenarios import escolher
from dataclasses import dataclass
import json
import skia as sk
from . import desenho as d, gestos
from .rosto import ROSTOS, Estado, SORRISO, misturar
from .fala_visual import articular, PAUSA_MINIMA
from .tempo import FPS, W, FIM_DA_CENA, step, u

def rounded(canvas,x,y,w,h,r,col):
    canvas.drawRoundRect(sk.Rect.MakeXYWH(x,y,w,h),r,r,d.paint(col))
@lru_cache(None)
def font(size):
    obj=sk.Font(d.face,size)
    obj.setSubpixel(True)
    return obj


def exigir(ok,erro):
    if not ok:
        raise ValueError(erro)

def palavra(w):
    return w.strip('!"“”.,?:…').casefold()

def largura(ft,l):
    return sum(ft.measureText(w) for w in l.split())+ft.measureText(' ')*l.count(' ')

@lru_cache(512)
def diagramar(fr):
    """Mantém a divisão editorial quando cabe. Procura quebras melhores quando necessário."""
    palavras=fr.replace('|',' ').split()
    teto=94 if len(fr)<=6 and '|' not in fr else 78
    if len(palavras)>10 or not palavras:return (),0,1
    candidatas=[]
    for n in range(1,min(len(palavras),3)+1):
        for cortes in combinations(range(1,len(palavras)),n-1):
            linhas=[' '.join(palavras[i:j]) for i,j in zip((0,)+cortes,cortes+(len(palavras),))]
            peso=0 if '|'.join(linhas)==fr else 5
            peso+=sum(8 for l in linhas[:-1] if l.split()[-1].lower() in
                      ('a','o','os','as','uma','um','de','na','da','do','no','ao','que','e','para'))
            est=max(largura(font(65),l) for l in linhas)
            if est>LARGURA_TEXTO/.91:continue
            size=teto
            while size>65 and max(largura(font(size),l) for l in linhas)>LARGURA_TEXTO:size-=1
            widths=[largura(font(size),l) for l in linhas]
            sx=min(1,LARGURA_TEXTO/max(widths))
            custo=peso+(teto-size)*.75+110*(1-sx)+4*n+4*(1-min(widths)/max(widths))
            candidatas.append((custo,tuple(linhas),size,sx))
    return min(candidatas)[1:] if candidatas else ((),0,1)

def tamanho(fr):
    return diagramar(fr)[1]


@dataclass(frozen=True)
class Instante:
    quadro: int
    cena: int
    cartao: int
    t: float
    progresso: float
    leitura: float

class Plano:
    def __init__(self,falas,grupos,alvos,familia=None,*,limite_cps=9,versao=1):
        self.versao=versao
        exigir(limite_cps in (9,10),"Ritmo de leitura inválido")
        self.familia=escolher(familia)
        exigir(len(falas)==len(grupos)>0,"Número de falas diferente do roteiro")
        self.alvos={}
        for nome,pos in alvos.items():
            exigir(nome not in ('aceno','olhar','publico'),f'Alvo reservado {nome}')
            if isinstance(pos,(list,tuple)):
                x,y=pos
                exigir(0<=x<=W and 0<=y<FIM_DA_CENA,f'Alvo fora da cena {nome}')
                if versao==2:
                    from .layout import PALCO,APRESENTADOR
                    px,py,_,h,z=PALCO
                    exigir(y<h,'Alvo abaixo da área útil do desenho')
                    x,y=px+z*x,py+z*y
                    nx,ny,nz=APRESENTADOR
                    ox,oy=nx+67*nz,ny+127*nz
                else:
                    x,y=mundo(x,y)
                    ox,oy=OMBRO_X,OMBRO_Y
                ang=max(-89,min(-29,degrees(atan2(y-oy,x-ox))))
            else:
                ang=float(pos)
            exigir(-90<=ang<=-25,f'Ângulo inseguro para o gesto em {nome}')
            self.alvos[nome]=ang
        self.cartoes=[]
        self.marcos=[]
        self.articulacoes=[]
        self.cenas=[]
        self.falas=tuple(falas)
        n=0
        for k,(fala,telas) in enumerate(zip(falas,grupos),1):
            self.cenas.append(n)
            exigir(telas and ' '.join(x[0].replace('|',' ') for x in telas)==fala,
                   f'Cena {k} não reproduz o texto aprovado')
            for texto,seg,destaques,rosto,alvo in telas:
                linhas=texto.split('|')
                limpo=texto.replace('|',' ')
                msg=f'Cena {k} / {texto}'
                exigir(isfinite(seg) and seg>=2,msg+' — menos de 2 s')
                frames=round(seg*FPS)
                exigir(len(limpo)*FPS<=limite_cps*frames,msg+f' — leitura acima de {limite_cps} caracteres/s')
                exigir(len(linhas)<=3 and all(l and l.strip()==l for l in linhas),msg+' — linhas')
                if versao==2:
                    from .redes import compor
                    compor(texto)
                else:
                    exigir(len(limpo.split())<=10 and tamanho(texto)>=65,msg+' — reduza a linha')
                exigir(rosto in ROSTOS,msg+' — expressão desconhecida')
                exigir(alvo in self.alvos or alvo in ('aceno','olhar','publico'),msg+' — alvo ausente')
                chaves=destaques.casefold().split()
                exigir(set(chaves)<={palavra(w) for w in limpo.split()},msg+' — destaque ausente')
                self.marcos.append(n)
                self.articulacoes.append(articular(limpo,frames))
                self.cartoes.append((n/FPS,(n+frames)/FPS,texto,chaves,rosto,alvo))
                n+=frames
        self.cenas.append(n)
        self.total=n

    @classmethod
    def carregar(cls,roteiro,plano):
        dados=json.loads(Path(plano).read_text('utf8'))
        return cls(Path(roteiro).read_text('utf-8-sig').splitlines(),dados['grupos'],dados['alvos'],dados.get('familia'))

    def instante(self,n):
        exigir(isinstance(n,int) and 0<=n<self.total,'Quadro fora do roteiro')
        k=bisect_right(self.cenas,n)-1
        i=bisect_right(self.marcos,n)-1
        ini,fim=self.cenas[k:k+2]
        a,b=self.cartoes[i][:2]
        return Instante(n,k+1,i,n/FPS,(n-ini)/(fim-ini),(n/FPS-a)/(b-a))

def atuar(plano,inst):
    i,t=inst.cartao,inst.t
    cartoes,alvos=plano.cartoes,plano.alvos
    a,b,fr,douradas,nome,alvo=cartoes[i]
    dt=t-a
    anterior=cartoes[max(0,i-1)][4]
    face=list(misturar(ROSTOS[anterior],ROSTOS[nome],step(0,.44,dt)))
    face[4]=8
    # O braço não precisa descer entre duas telas dedicadas à mesma peça.
    segurar=i+1<len(cartoes) and cartoes[i+1][5]==alvo and alvo in alvos
    continuar=i>0 and cartoes[i-1][5]==alvo and alvo in alvos
    pausa=(1 if continuar else step(a+.42,a+.76,t))*(1 if segurar else 1-step(b-.62,b-.18,t))
    # Primeiro olha, depois levanta o braço. Nas perguntas, volta os olhos para o público.
    foco=(1 if continuar else step(a,a+.50,t))*(1 if segurar else 1-step(b-.45,b,t))
    ang=alvos.get(alvo,-73)
    levantar=alvo in alvos
    aceno=alvo=='aceno'
    pergunta=alvo=='publico'
    if levantar or alvo=='olhar':
        face[6]=1-foco
    else:
        face[6]=1
    olhar=(cos(radians(ang))*1.34,sin(radians(ang))*1.37)
    pisca=step(.106,.028,abs(dt-(b-a)*.79)) if i%4!=2 else 0
    acento=0.
    if nome in ('descoberta','satisfacao','alegre','surpresa'):
        acento=-7*sin(2*pi*u((dt-.25)/.89))
    if pergunta:
        face[5]+=5*pausa
    boca=plano.articulacoes[i].boca(inst.quadro-plano.marcos[i])
    estado=Estado(tuple(face),pisca,acento,nome,boca)
    relaxar=77+2.3*sin(2.3*t)
    esq=(relaxar,-7,0)
    dir=(relaxar,-7,0)
    if levantar:
        # Limita a flexão do braço para que o dedo não toque no rosto.
        ombro=-9
        ang=max(-65,ang)
        # A ponta do indicador acompanha a direção da peça em destaque.
        ombro+=2.5*sin(3.2*t)
        dir=misturar(dir,(ombro,ang-ombro+2*sin(4*t),1),pausa)
    if pergunta:
        esq=misturar(esq,(70,-12,0),pausa)
        dir=misturar(dir,(22,-43,0),pausa)
    if aceno:
        dir=misturar(dir,(-12,-41+11*sin(9*dt),0),pausa)
    if plano.versao==2:
        # Dobra o cotovelo para manter a mão ao lado do balão.
        if levantar or aceno:
            # O antebraço gira antes de abrir o ombro e estender o dedo.
            ombro=relaxar+(88-relaxar)*step(0,.34,pausa)
            ombro+=(41+2*sin(3*t)-88)*step(.59,1,pausa)
            ponta=(-73+2*sin(4*t)) if levantar else (-69+9*sin(9*dt))
            angulo=relaxar-7+(ponta-relaxar+7)*pausa
            dir=(ombro,angulo-ombro,step(.75,1,pausa) if levantar else 0)
        elif pergunta:
            dir=misturar((relaxar,-7,0),(46,-45,0),pausa)
    return estado,olhar,(esq,dir)


def nico_legenda(cv,plano,inst):
    if plano.versao==2:
        from .redes import apresentar
        return apresentar(cv,plano,inst)
    t=inst.t
    d.c=cv
    cv.drawOval(sk.Rect.MakeXYWH(24,1804,345,72),d.paint("101b36",0,.36))
    estado,olhar,bracos=atuar(plano,inst)
    gestos.apresentar(NICO_X,NICO_Y,NICO_Z,estado,t*.51,olhar,bracos)
    i=inst.cartao
    _,_,fr,douradas,_,_=plano.cartoes[i]
    # A legenda não é um balão. Texto imóvel, com espaço para as três linhas.
    x0,y0,w0,h0=CAIXA
    rounded(cv,x0+3,y0+12,w0,h0,50,'0a1f36')
    rounded(cv,x0-4,y0-4,w0+8,h0+8,53,'ffe9af')
    rounded(cv,x0,y0,w0,h0,49,'113348')
    linhas,size,sx=diagramar(fr)
    ft=font(size)
    y=y0+h0/2+size*.335-(len(linhas)-1)*size*.615
    cv.save()
    cv.translate(x0+w0/2,0)
    cv.scale(sx,1)
    for ln in linhas:
        x=-largura(ft,ln)/2
        for w in ln.split():
            key=palavra(w) in douradas
            cv.drawString(w,x,y,ft,d.paint("ffda55" if key else "fffdf5"))
            x+=ft.measureText(w)+ft.measureText(" ")
        y+=size*1.23
    cv.restore()


def conferir(plano):
    falados=set()
    for n in range(plano.total):
        inst=plano.instante(n)
        rosto,olhar,bracos=atuar(plano,inst)
        i=inst.cartao
        local=n-plano.marcos[i]
        fala=plano.articulacoes[i]
        exigir(all(isfinite(v) for v in rosto.boca) and 0<=rosto.boca[1]<=30,
               f'Boca inválida no quadro {n}')
        if local >= fala.fim:
            exigir(rosto.boca==SORRISO,f'Boca aberta na pausa do cartão {i+1}')
        elif rosto.boca[1]>=8:
            falados.add(i)
        exigir(all(isfinite(v) for b in bracos for v in b),'Braço sem direção')
    for i,(a,b,texto,*_) in enumerate(plano.cartoes):
        exigir(round((b-a)*FPS)-plano.articulacoes[i].fim>=PAUSA_MINIMA,
               f'Pausa de leitura insuficiente no cartão {i+1}')
        exigir(i in falados or not any(c.isalnum() for c in texto),
               f'Falta articulação no cartão {i+1}')
    medir=tamanho
    if plano.versao==2:
        from .redes import compor
        medir=lambda frase:compor(frase)[0]
    return dict(cenas=len(plano.falas),telas=len(plano.cartoes),quadros=plano.total,
                segundos=plano.total/FPS,palavras=len(' '.join(plano.falas).split()),
                menor_fonte=min(medir(c[2]) for c in plano.cartoes),
                max_caracteres_s=round(max(len(c[2])/(c[1]-c[0]) for c in plano.cartoes),2))
