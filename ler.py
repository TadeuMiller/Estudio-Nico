"""Ponto de entrada independente, sem cadastro de temas."""
import argparse
from pathlib import Path
import sys
from xml.etree.ElementTree import ParseError
sys.path.insert(0,str(Path(__file__).resolve().parent))
from modelo.plano import Leitor
from modelo.producao import exportar, imagem


def main():
    parser = argparse.ArgumentParser(description="Conferir ou renderizar um plano de cena local")
    parser.add_argument("plano",type=Path)
    grupo = parser.add_mutually_exclusive_group()
    grupo.add_argument("--saida",type=Path,help="Novo MP4 sem som")
    grupo.add_argument("--imagem",type=Path,help="Novo PNG do quadro indicado")
    parser.add_argument("--quadro",type=int,default=0)
    args = parser.parse_args()
    if args.quadro and not args.imagem:
        parser.error("--quadro requer --imagem")
    try:
        leitor = Leitor(args.plano)
        print(leitor.validar(),flush=True)
        if args.saida:
            if args.saida.suffix.lower() != '.mp4':
                parser.error('A saída deve terminar em .mp4')
            exportar(leitor.plano,leitor,args.saida)
            print(args.saida.resolve())
        if args.imagem:
            if args.imagem.suffix.lower() != '.png' or args.imagem.exists():
                parser.error('Indique um arquivo .png novo')
            imagem(leitor.plano,leitor,args.quadro,args.imagem)
            print(args.imagem.resolve())
    except (ValueError, TypeError, KeyError, IndexError, AttributeError, ParseError, OSError) as e:
        parser.error(f'Falha ao carregar ou produzir o plano ({e})')


if __name__ == "__main__":
    main()
