"""Entrada oficial do Estúdio Nico v2."""
import argparse
import os
import subprocess
import sys
from pathlib import Path
from xml.etree.ElementTree import ParseError

RAIZ=Path(__file__).resolve().parent
sys.path.insert(0,str(RAIZ))
from modelo.pacote import localizar, produzir, preparar, preparar_capa

def main():
    cli=argparse.ArgumentParser(prog='nico',description='Produz um episódio preparado no Estúdio Nico v2.')
    cli.add_argument('episodio',help='Nome no catálogo ou pasta com plano.json e dados de publicação')
    cli.add_argument('--saida',type=Path,default=RAIZ/'saidas',help='Pasta para novas edições')
    cli.add_argument('--processos',type=int,choices=range(1,7),default=min(5,max(1,(os.cpu_count() or 2)-2)))
    cli.add_argument('--conferir',action='store_true',help='Valida o projeto sem produzir arquivos')
    args=cli.parse_args()
    try:
        pasta=localizar(RAIZ,args.episodio)
        if args.conferir:
            l,c,_=preparar(pasta)
            preparar_capa(l,c['capa'])
            print(l.validar())
        else:
            destino=produzir(pasta,args.saida.expanduser().resolve(),args.processos)
            print(f'Edição conferida em {destino}')
            for arq in sorted(destino.iterdir()):print(' ',arq.name)
    except (ValueError,KeyError,IndexError,TypeError,AttributeError,OSError,ParseError,subprocess.CalledProcessError) as erro:
        cli.exit(1,f'Produção interrompida. {erro}\n')

if __name__=='__main__':
    main()
