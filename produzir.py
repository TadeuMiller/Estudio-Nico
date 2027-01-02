"""Entrada oficial do Estúdio Nico v2."""
import argparse
import os
import subprocess
import sys
from pathlib import Path
from xml.etree.ElementTree import ParseError

RAIZ=Path(__file__).resolve().parent
sys.path.insert(0,str(RAIZ))
from modelo.execucao import Trabalho, bloquear, materiais
from modelo.pacote import localizar, produzir, ler_json
from modelo.previa import validar
from modelo.leitura import exigir


def argumentos(argv):
    cli=argparse.ArgumentParser(prog='nico',description='Produz um episódio local ou prepara uma pergunta nova.')
    cli.add_argument('episodio',help='Pergunta, nome no catálogo ou caminho explícito para um episódio')
    cli.add_argument('--saida',type=Path,default=RAIZ/'saidas',help='Pasta para novas edições')
    cli.add_argument('--processos',type=int,choices=range(1,7),default=min(5,max(1,(os.cpu_count() or 2)-2)))
    cli.add_argument('--conferir',action='store_true',help='Valida um projeto existente sem exportar')
    cli.add_argument('--refazer',action='store_true',help='Força nova exportação dos materiais')
    cli.add_argument('--por-etapas',action='store_true',help='Para após o roteiro e a prévia visual')
    cli.add_argument('--aprovar-roteiro',action='store_true')
    cli.add_argument('--aprovar-quadros',action='store_true')
    cli.add_argument('--nota',type=int,choices=range(1,11))
    cli.add_argument('--comentario',default='')
    cli.add_argument('--aprovar',action='store_true',help='Aprova esta edição e cataloga suas peças')
    return cli.parse_args(argv)


def executar(args,t,provedor=None):
    entrada=args.episodio.strip()
    exigir(entrada and len(entrada)<=512 and entrada.isprintable(),'Informe um tema curto e legível.')
    saida=args.saida.expanduser().resolve()
    explicito=entrada.startswith(('/','./','../','~/','exemplos/'))
    catalogo=ler_json(t.raiz/'catalogo.json')
    novo=not explicito and entrada not in catalogo
    pasta=t.local/'materiais' if novo else localizar(t.raiz,entrada)
    if not novo and pasta.is_relative_to(t.base.resolve()):
        raise ValueError('Use a pergunta para retomar materiais privados pela revisão.')
    if args.nota or args.aprovar:
        exigir(args.nota,'Informe uma nota de 1 a 10 com --nota.')
        return t.avaliar(pasta,saida,args.nota,args.comentario,args.aprovar)
    if not args.refazer and not args.conferir:
        with t.etapa('Reaproveitamento'):
            pronto=t.reaproveitar(pasta,saida)
            if pronto:
                t.conferir_motor()
                print(f"Edição íntegra de {t.estado['edicao']['duracao']:g} s em {pronto}")
                return pronto
    if novo and args.conferir:
        exigir((pasta/'plano.json').exists(),'Ainda não há materiais para conferir. Use a pergunta sem --conferir.')
    if novo and not args.conferir:
        from modelo.automatico import criar,LimiteDeProducao
        try:
            info=criar(t,entrada,pasta,args,provedor)
        except LimiteDeProducao as erro:
            if not t.estado.get('reprovado'):raise
            from modelo.pacote import rascunho
            with t.etapa('Rascunho em revisão',3600):
                destino=rascunho(t,saida,args.processos,erro)
            print(f'RASCUNHO EM REVISÃO · não publicar · {destino} · consulte Problemas.txt')
            return destino
        if info is None:return
    else:
        with t.etapa('Conferência do episódio',900):
            info=validar(pasta)
    t.conferir_motor()
    if args.conferir:
        print(info)
        return
    fonte=materiais(pasta)
    def conferir_entrega():
        t.conferir_motor()
        exigir(materiais(pasta)==fonte,'Os materiais mudaram durante a produção. Retome o episódio.')
    with t.etapa('Renderização e pacote',3600):
        destino=produzir(pasta,saida,args.processos,antes_de_entregar=conferir_entrega)
    t.conferir_motor()
    t.registrar(pasta,destino,info['segundos'])
    print(f"Edição conferida em {destino} · {info['segundos']:g} s")
    for arq in sorted(destino.iterdir()):print(' ',arq.name)
    return destino


def principal(argv=None,*,base=None,provedor=None):
    args=argumentos(argv)
    if base is None:base=Path.home()/'.local/state/estudio-nico'
    with bloquear(base):
        t=Trabalho(RAIZ,base,args.episodio.strip())
        try:
            return executar(args,t,provedor)
        finally:
            t.imprimir()
            t.conferir_motor()


if __name__=='__main__':
    os.umask(0o077)
    try:principal()
    except KeyboardInterrupt:
        sys.exit('Produção interrompida. Repita o comando para retomar.')
    except (ValueError,KeyError,IndexError,TypeError,AttributeError,OSError,ParseError,
            RuntimeError,subprocess.SubprocessError) as erro:
        sys.exit(f'Produção interrompida. {erro}')
