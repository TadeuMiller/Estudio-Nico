"""Câmera dos cartões automáticos. Mede tinta vetorial antes de aplicar a moldura."""
import ctypes as C
from functools import lru_cache

from . import palco
from .layout import PALCO
from .leitura import exigir
from .movimento import valor
from .producao import fn,c,v,read,draw,begin,free,dispose,release

criar=fn(c,'cairo_recording_surface_create',[C.c_int,v],v)
extremos=fn(c,'cairo_recording_surface_ink_extents',[v]+[C.POINTER(C.c_double)]*4,None)


def limites_svg(xml):
    # Superfície vetorial sem bordas. Inclui traços, giros e recortes internos.
    tela=criar(0x3000,None)
    ctx=begin(tela)
    svg=read(xml,len(xml),None)
    try:
        exigir(svg and draw(svg,ctx),'Não foi possível medir a ilustração')
        pontos=[C.c_double() for _ in range(4)]
        extremos(tela,*(C.byref(p) for p in pontos))
        x,y,w,h=(p.value for p in pontos)
        if w and h:return x,y,x+w,y+h
    finally:
        if svg:release(svg)
        free(ctx)
        dispose(tela)


def ajustar(leitor):
    """Uma transformação por cartão, incluindo a parte visível nas dissoluções."""
    _,_,w,h,_=PALCO
    margem=9
    camadas=leitor.grupos[leitor.vista]
    caixa={}
    def abrir(camada):
        nome=camada['grupo']
        exigir(set(camada)<={'grupo','alfa'},'A câmera automática exige um grupo simples por cartão')
        itens=leitor.grupos[nome]
        exigir(all('grupo' not in item for item in itens),'Cartão automático não admite subgrupos')
        ids={item.get('arte') for item in itens}
        defs=''.join(txt for k,txt in leitor.originais.items()
                     if k in ids or leitor.ids[k]!='g')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                f'width="{w}" height="{h}" overflow="visible" stroke-linejoin="round" stroke-linecap="round">'
                f'<defs>{defs}</defs>')
    cabecalhos={c['grupo']:abrir(c) for c in camadas}
    # Cache local à leitura. Não reter desenhos privados no processo.
    medir=lru_cache(maxsize=128)(limites_svg)
    try:
        for n in range(leitor.plano.total):
            estado=leitor.estado(n)
            for camada in camadas:
                if valor(camada.get('alfa',1),estado)<=0:continue
                nome=camada['grupo']
                palco.parts.clear()
                palco.put(cabecalhos[nome])
                for item in leitor.grupos[nome]:leitor._camada(item,estado)
                palco.put('</svg>')
                tinta=medir(''.join(palco.parts).encode('utf8'))
                if not tinta:continue
                a,b,d,e=caixa.get(nome,tinta)
                x,y,u,v=tinta
                caixa[nome]=(min(a,x),min(b,y),max(d,u),max(e,v))
    finally:
        medir.cache_clear()
        palco.parts.clear()
    for i,camada in enumerate(camadas,1):
        nome=camada['grupo']
        exigir(nome in caixa,f'Cartão {i} sem desenho visível')
        a,b,d,e=caixa[nome]
        escala=min((w-2*margem)/(d-a),(h-2*margem)/(e-b))
        exigir(.05<=escala<=30,f'Cartão {i} com escala impraticável')
        camada.update(x=(w-escala*(a+d))/2,y=(h-escala*(b+e))/2,escala=escala)
