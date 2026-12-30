"""Gera somente imagens estáticas pelo fluxo compartilhado. Nenhuma chamada externa."""
import sys
from pathlib import Path
raiz=Path(__file__).resolve().parent
sys.path.insert(0,str(raiz))
from modelo.leitura import Plano, conferir
from modelo.producao import imagem
from temas.eclipse.cena import Totalidade
from temas.vapor.cena import Caldeira

EXEMPLOS={
    'Eclipse_solar': ('temas/eclipse/roteiro.txt','temas/eclipse/leitura.json',Totalidade,22),
    'Maquina_a_vapor': ('testes/vapor.txt','testes/vapor.json',Caldeira,6)
}

def preparar(exemplo):
    roteiro,leitura,arte,cartao=EXEMPLOS[exemplo]
    plano=Plano.carregar(raiz/roteiro,raiz/leitura)
    a,b=plano.cartoes[cartao][:2]
    from modelo.tempo import FPS
    return plano,arte(),round((a+b)*FPS/2)

def main():
    for nome in EXEMPLOS:
        plano,tema,n=preparar(nome)
        print(nome,plano.familia,conferir(plano))
        arquivo=raiz/f'{nome}_modelo_global.png'
        imagem(plano,tema,n,arquivo)
        print(arquivo)

if __name__=='__main__':
    main()
