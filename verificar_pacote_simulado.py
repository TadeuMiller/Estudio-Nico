"""Teste integral lento. Iniciar com entrada fechada e rede bloqueada."""
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile
sys.path.insert(0,str(Path(__file__).resolve().parent))
import verificar_automatico as testes


class Completo(unittest.TestCase):
    setUp=testes.Fluxo.setUp

    def test_rascunho(self):
        from modelo.execucao import gravar
        from modelo.pacote import ler_json
        self.destino.mkdir()
        gravar(self.destino/'estado.json',dict(chamadas=10))
        recusa=testes.parecer()
        recusa['capa'].update(ok=False,problemas=['Capa confusa'])
        self.ia.respostas['revisao']=recusa
        pasta=self.chamar()
        self.assertEqual(pasta.parent.name,'rascunhos')
        self.assertEqual({f.name for f in pasta.iterdir()},{'RASCUNHO_EM_REVISAO.mp4','Problemas.txt'})
        self.assertIn('Capa confusa',(pasta/'Problemas.txt').read_text())
        self.assertNotIn('edicao',ler_json(self.destino/'estado.json'))
        self.assertEqual(self.ia.chamadas,['pesquisa','roteiro','arte','revisao'])

    def test_pacote(self):
        self.ia.falhas={'roteiro':['incompleto'],'arte':['errado']}
        d=self.chamar()
        self.assertEqual(self.ia.chamadas,['pesquisa','roteiro','roteiro','arte','arte','revisao'])
        self.assertEqual(len(self.ia.imagens[-1]),23)
        self.assertEqual(len(list(d.glob('*.mp4'))),2)
        with ZipFile(next(d.glob('*.zip'))) as z:
            self.assertEqual(len(z.namelist()),6)
            self.assertIsNone(z.testzip())
        self.assertEqual(self.chamar(),d)
        self.assertFalse((self.destino/'aprovados').exists())
        self.chamar('--nota','9','--comentario','Teste de movimento','--aprovar')
        self.assertTrue((self.destino/'aprovados/catalogo.json').exists())
        self.assertEqual(len(self.ia.chamadas),6)


if __name__=='__main__':unittest.main(verbosity=2)
