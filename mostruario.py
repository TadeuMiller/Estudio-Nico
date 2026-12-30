"""Imprime uma amostra dos ambientes do módulo comum, sem artes de episódios."""
import sys
from pathlib import Path
raiz=Path(__file__).resolve().parent
sys.path.insert(0,str(raiz))
import skia as sk
from modelo.producao import rasterizar,bgra
from modelo.palco import iniciar,fechar
from modelo.leitura import font
from modelo.desenho import paint
from modelo.cenarios import FAMILIAS

def imprimir():
    pagina=sk.Surface(1848,758)
    cv=pagina.getCanvas()
    cv.clear(0xfff8f4e9)
    for i,nome in enumerate(FAMILIAS):
        x=8+368*i
        iniciar(nome)
        dados=rasterizar(fechar())
        im=sk.Surface.MakeRasterDirect(bgra,dados,1080*4).makeImageSnapshot()
        cv.drawImageRect(im,sk.Rect.MakeXYWH(x,8,360,640),sk.SamplingOptions(sk.FilterMode.kLinear))
        titulo={'espaco':'Espaço','corpo_humano':'Corpo humano','maquinas':'Máquinas'}.get(nome,nome.capitalize())
        ft=font(35)
        cv.drawString(titulo,x+180-ft.measureText(titulo)/2,716,ft,paint('113348'))
    (raiz/'Cenarios.png').write_bytes(bytes(pagina.makeImageSnapshot().encodeToData(sk.kPNG,100)))

if __name__=='__main__':
    imprimir()
