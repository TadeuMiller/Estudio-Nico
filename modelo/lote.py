"""Quadros locais em ordem, com fila limitada e sem salvar PNGs intermediários."""
import ctypes
import multiprocessing as mp
from collections import deque
from .tempo import W,HEIGHT

TAMANHO=W*HEIGHT*4


def _iniciar(plano,tema,memoria,slots):
    global _plano,_tema,_memoria,_slots
    _plano,_tema,_memoria,_slots=plano,tema,memoria,slots


def _produzir(n):
    from .producao import quadro
    dados=quadro(_plano,_tema,n)
    if len(dados)!=TAMANHO:raise ValueError('Tamanho incorreto do quadro')
    pos=(n%_slots)*TAMANHO
    ctypes.memmove(ctypes.addressof(_memoria)+pos,
                   ctypes.addressof(ctypes.c_char.from_buffer(dados)),TAMANHO)
    return n


def quadros(plano,tema,processos):
    """O slot só é reutilizado depois de o FFmpeg receber o quadro anterior."""
    from .producao import quadro
    if not 1<=processos<=6:raise ValueError('Use de 1 a 6 processos')
    if processos==1:
        for n in range(plano.total):
            yield quadro(plano,tema,n)
        return
    ctx=mp.get_context('fork')
    slots=2*processos
    memoria=ctx.RawArray('B',slots*TAMANHO)
    buf=memoryview(memoria).cast('B')
    with ctx.Pool(processos,initializer=_iniciar,initargs=(plano,tema,memoria,slots)) as pool:
        fila=deque(pool.apply_async(_produzir,(i,)) for i in range(min(slots,plano.total)))
        for n in range(plano.total):
            if fila.popleft().get(timeout=180)!=n:
                raise ValueError('Quadros fora de ordem')
            pos=(n%slots)*TAMANHO
            yield buf[pos:pos+TAMANHO]
            if n+slots<plano.total:
                fila.append(pool.apply_async(_produzir,(n+slots,)))
