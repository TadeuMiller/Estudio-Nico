"""Ativo vetorial da caldeira, extraído do protótipo no segundo 22,1."""
from pathlib import Path
from hashlib import sha256
from modelo import palco
from modelo.leitura import exigir

class Caldeira:
    cenas=(4,)
    def __init__(self):
        fonte=Path(__file__).with_name('caldeira.svg').read_bytes()
        exigir(sha256(fonte).hexdigest()=='cda6c7667c2b592376b7a9209c9c1a2e6554eb7874a9b1c4349db824925580e1',
               'Revisar a geometria da caldeira após modificar o desenho')
        self.pecas=fonte.decode('utf8').split('>',1)[1].rsplit('</svg>',1)[0]

    def conferir(self,inst):
        exigir(inst.cena==4 and inst.cartao==6,'Esta prancha ilustra a gotinha na caldeira')

    def desenhar(self,inst):
        palco.put(self.pecas)
