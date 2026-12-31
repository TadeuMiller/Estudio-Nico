"""Efeitos originais de curta duração, sem amostras, rede ou sintetizador de voz."""
import wave
import struct
import subprocess as sp
import numpy as np
from .tempo import FPS
from .leitura import exigir

TAXA = 48000
DURACAO = {'pulo':.146,'gota':.37,'apito':.39}

def programar(plano,sons):
    eventos=[(n,'pulo',.091) for n in plano.marcos]
    exigir(isinstance(sons,list) and len(sons)<=plano.total//3,'Lista de sons inválida')
    for s in sons:
        exigir(isinstance(s,dict) and {'tipo','quadro'}<=s.keys()<={'tipo','quadro','ganho'},
               'Evento de som inválido')
        n,tipo=s['quadro'],s['tipo']
        exigir(tipo in DURACAO and type(n) is int and 0<=n<=plano.total-DURACAO[tipo]*FPS,
               'Efeito desconhecido ou fora do vídeo')
        ganho=s.get('ganho',.18)
        exigir(type(ganho) in (int,float) and 0<ganho<=.35,'Volume inválido')
        eventos.append((n,tipo,ganho))
    return tuple(sorted(eventos))

def sintetizar(tipo):
    t=np.arange(round(TAXA*DURACAO[tipo]))/TAXA
    def onda(freq):
        return np.sin(2*np.pi*np.cumsum(freq)/TAXA)
    def sopro(largura):
        ruido=np.random.default_rng(54).normal(size=len(t))
        return np.convolve(ruido,np.hanning(largura),'same')/np.sqrt(largura)
    def bordas(ataque,soltura):
        return np.sin(np.pi/2*np.minimum(1,t/ataque))**2*np.sin(
            np.pi/2*np.minimum(1,(t[-1]-t)/soltura))**2
    if tipo=='pulo':
        sinal=onda(310+345*(1-np.exp(-t/.048)))*bordas(.011,.075)*np.exp(-12*t)
    elif tipo=='gota':
        f=525+642*(1-np.exp(-t/.047))
        eco=np.maximum(t-.055,0)
        sinal=(onda(f)*np.exp(-16*t)+.32*onda(430+530*(1-np.exp(-eco/.028)))*
               (1-np.exp(-eco/.007))*np.exp(-18*eco)+.24*sopro(15)*np.exp(-10*t))*bordas(.006,.11)
    else:
        f=715+251*np.sin(np.pi*t/.50)+7*np.sin(35*t)
        sinal=(onda(f)+.06*onda(2*f)+.12*sopro(26))*bordas(.066,.19)
    return sinal/np.max(np.abs(sinal))

def trilha(plano):
    mix=np.zeros(plano.total*TAXA//FPS)
    for n,tipo,ganho in plano.sons:
        inicio=n*TAXA//FPS
        onda=sintetizar(tipo)
        mix[inicio:inicio+len(onda)]+=ganho*onda
    exigir(np.max(np.abs(mix))<.65,'Efeitos sobrepostos muito altos')
    return mix

def sonorizar(plano,fonte,destino):
    wav=destino.with_suffix('.wav')
    with wave.open(str(wav),'wb') as out:
        out.setparams((1,2,TAXA,0,'NONE',''))
        out.writeframes((trilha(plano)*32767).astype('<i2').tobytes())
    # O AAC padrão do FFmpeg 6.1.1 distorce o primeiro pulo seguido de silêncio.
    # O quantizador fast conserva o ataque em 4.2 e 6.1 com o mesmo bitrate.
    sp.run(['ffmpeg','-nostdin','-v','error','-i',str(fonte),'-i',str(wav),
            '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-aac_coder','fast','-b:a','128k',
            '-movflags','+faststart',str(destino)],check=True)

    _duracao_apresentada(destino,plano.total)

def _duracao_apresentada(destino,quadros):
    """Compatibilidade com o muxer MP4 4.2.7 do Ubuntu 20.04.

    O atraso do AAC (1024 amostras) já sai na lista de edição, mas o muxer
    antigo o soma de novo aos cabeçalhos do filme e da faixa. Só sincroniza
    esses dois campos quando as duas listas confirmam a duração exata.
    """
    with destino.open('r+b') as f:
        def ler(pos):
            f.seek(pos)
            return struct.unpack('>I',f.read(4))[0]
        def caixas(inicio,fim):
            while inicio+8<=fim:
                tam=ler(inicio)
                tipo=f.read(4)
                if tam<8 or inicio+tam>fim:return
                yield tipo,inicio+8,inicio+tam
                inicio+=tam
        for tipo,a,b in caixas(0,destino.stat().st_size):
            if tipo!=b'moov':continue
            raiz=list(caixas(a,b))
            filme=next(pos for tipo,pos,_ in raiz if tipo==b'mvhd')
            if ler(filme)>>24:return
            escala=ler(filme+12)
            dur=round(quadros*escala/FPS)
            excesso=ler(filme+16)-dur
            if escala!=1000 or excesso not in (21,22):return
            cabecalhos=[]
            for tipo,ini,fim in raiz:
                if tipo!=b'trak':continue
                faixa=list(caixas(ini,fim))
                cab=next(pos for tipo,pos,_ in faixa if tipo==b'tkhd')
                if ler(cab)>>24:return
                listas=[p for tag,i,j in faixa if tag==b'edts'
                        for nome,p,q in caixas(i,j) if nome==b'elst' and q-p>=20]
                if len(listas)!=1:return
                lista=listas[0]
                if ler(lista)!=0 or ler(lista+4)!=1 or ler(lista+8)!=dur:return
                cabecalhos.append(cab+20)
            if len(cabecalhos)!=2 or [ler(c) for c in cabecalhos]!=[dur,dur+excesso]:return
            for pos in (filme+16,cabecalhos[1]):
                f.seek(pos)
                f.write(struct.pack('>I',dur))
            return

def conferir_audio(arq,st,plano):
    exigir((st['codec_type'],st['codec_name'],int(st['sample_rate']),st['channels'])==
           ('audio','aac',TAXA,1),'Faixa de efeitos incorreta')
    ref=trilha(plano)
    som=np.frombuffer(sp.check_output(['ffmpeg','-v','error','-xerror','-i',str(arq),
        '-map','0:a:0','-f','f32le','pipe:1']),dtype='<f4')
    exigir(len(ref)<=len(som)<len(ref)+1024 and np.max(np.abs(som))<.75,'Duração ou pico incorreto')
    exigir(np.linalg.norm(som[:len(ref)]-ref)<.15*np.linalg.norm(ref),
           'O áudio difere dos efeitos programados')
