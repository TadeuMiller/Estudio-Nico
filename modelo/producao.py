"""Render local de PNG e exportação de temas completos. Nenhum sintetizador de fala."""
import ctypes as C
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess as sp
import skia as sk
from .tempo import FPS,W,HEIGHT
from .leitura import exigir,nico_legenda,conferir
from . import palco
from .conferencia import limites_nico, conferir_legendas

# Rasterização integral em memória, sem acesso externo.
def fn(lib,name,args,res):
    f=getattr(lib,name);f.argtypes=args;f.restype=res;return f
c=C.CDLL('libcairo.so.2')
rs=C.CDLL('librsvg-2.so.2')
gl=C.CDLL('libgobject-2.0.so.0')
v=C.c_void_p
read=fn(rs,'rsvg_handle_new_from_data',[C.c_char_p,C.c_size_t,v],v)
draw=fn(rs,'rsvg_handle_render_cairo',[v,v],C.c_int)
release=fn(gl,'g_object_unref',[v],None)
dest=fn(c,'cairo_image_surface_create_for_data',[v,C.c_int,C.c_int,C.c_int,C.c_int],v)
begin=fn(c,'cairo_create',[v],v)
flush=fn(c,'cairo_surface_flush',[v],None)
free=fn(c,'cairo_destroy',[v],None)
dispose=fn(c,'cairo_surface_destroy',[v],None)
bgra=sk.ImageInfo.Make(W,HEIGHT,sk.kBGRA_8888_ColorType,sk.kPremul_AlphaType)

def quadro(plano,tema,n):
    inst=plano.instante(n)
    tema.conferir(inst)
    palco.iniciar(plano.familia)
    tema.desenhar(inst)
    data=rasterizar(palco.fechar())
    surf=sk.Surface.MakeRasterDirect(bgra,data,W*4)
    nico_legenda(surf.getCanvas(),plano,inst)
    surf.getCanvas().flush()
    return data

def rasterizar(xml):
    data=bytearray(W*HEIGHT*4)
    off=(C.c_char*len(data)).from_buffer(data)
    pix=dest(off,0,W,HEIGHT,W*4)
    ctx=begin(pix)
    h=read(xml,len(xml),None)
    try:
        exigir(h and draw(h,ctx),"Falha na leitura ou rasterização do SVG")
        flush(pix)
    finally:
        if h:release(h)
        free(ctx)
        dispose(pix)
    return data

def imagem(plano,tema,n,arquivo):
    dados=quadro(plano,tema,n)
    img=sk.Surface.MakeRasterDirect(bgra,dados,W*4).makeImageSnapshot()
    png=bytes(img.encodeToData(sk.kPNG,100))
    copia=sk.Image.MakeFromEncoded(png)
    exigir(copia and (copia.width(),copia.height())==(W,HEIGHT),'PNG inválido')
    Path(arquivo).write_bytes(png)

def verificar_mp4(arq,plano):
    meta=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(arq)]))
    exigir(len(meta['streams'])==1,'O vídeo deve ter apenas uma faixa')
    st=meta['streams'][0]
    exigir((st['codec_type'],st['codec_name'],st['width'],st['height'],st['r_frame_rate'])==
           ('video','h264',W,HEIGHT,f'{FPS}/1'),'Formato de vídeo incorreto')
    exigir(int(st['nb_frames'])==plano.total,'Número de quadros incorreto')
    exigir(abs(float(meta['format']['duration'])-plano.total/FPS)<.002,'Tempo incorreto')
    conferir_legendas(arq,plano)

def exportar(plano,tema,arquivo):
    """Exige que o tema implemente todas as cenas e valide a própria geometria."""
    conferir(plano)
    exigir(set(tema.cenas)==set(range(1,len(plano.falas)+1)),'Tema com cenas pendentes')
    limites_nico(plano)
    arquivo=Path(arquivo)
    exigir(not arquivo.exists(),'A saída já existe')
    with TemporaryDirectory(dir=arquivo.parent) as pasta:
        tmp=Path(pasta)/'revisao.mp4'
        cmd=['ffmpeg','-nostdin','-v','error','-f','rawvideo','-pixel_format','bgra','-video_size',f'{W}x{HEIGHT}',
             '-framerate',str(FPS),'-i','pipe:0','-an','-vf','scale=out_color_matrix=bt709:flags=bicubic+accurate_rnd,format=yuv420p',
             '-c:v','libx264','-preset','veryfast','-crf','15','-threads','2','-g','60','-movflags','+faststart',
             '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',str(tmp)]
        with sp.Popen(cmd,stdin=sp.PIPE) as enc:
            for i in range(plano.total):
                dados=quadro(plano,tema,i)
                exigir(enc.stdin.write(dados)==len(dados),'Quadro incompleto')
            enc.stdin.close()
            exigir(enc.wait()==0,'Falha na codificação')
        verificar_mp4(tmp,plano)
        tmp.rename(arquivo)
