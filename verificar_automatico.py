"""Testes do modo de produção automática, sem iniciar sessões de IA."""
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

RAIZ=Path(__file__).resolve().parent
sys.path.insert(0,str(RAIZ))
sys.path.insert(0,str(RAIZ/'testes'))
from modelo.cota import avaliar, ambiente, Interrupcao
from codex_simulado import Simulado,saldo


class Cota(unittest.TestCase):
    def test_inicio(self):
        self.assertEqual(avaliar(saldo(20))['semanal'],20)
        for valor in [19,15,0]:
            with self.assertRaisesRegex(Interrupcao,'Retome'):
                avaliar(saldo(valor))

    def test_durante(self):
        self.assertEqual(avaliar(saldo(15),inicio=False)['semanal'],15)
        with self.assertRaisesRegex(Interrupcao,'15%'):
            avaliar(saldo(14),inicio=False)
        with self.assertRaisesRegex(Interrupcao,'5 horas'):
            avaliar(saldo(50,0))

    def test_sem_creditos(self):
        for c in [None,{},dict(balance='10',unlimited=False,hasCredits=True),
                  dict(balance='0',unlimited=True,hasCredits=False)]:
            with self.assertRaises(Interrupcao):
                avaliar(dict(saldo(),credits=c))
        for kv in [dict(planType='api'),dict(primary={}),dict(secondary=None),dict(spendControlReached=True)]:
            with self.assertRaises(Interrupcao):
                avaliar(dict(saldo(),**kv))

    def test_chaves_nao_repassadas(self):
        with patch.dict('os.environ',{'CODEX_API_KEY':'X','OPENAI_API_KEY':'Y','CODEX_HOME':'Z'}):
            self.assertEqual(set(ambiente()),{'PATH','HOME','LANG'})

    def test_simulador(self):
        s=Simulado({'arte':{'ok':True}},{'arte':['incompleto','errado','limite']})
        self.assertEqual(s.pedir('arte',''),{})
        self.assertEqual(s.pedir('arte','')['cenas'],'erro')
        with self.assertRaisesRegex(Interrupcao,'Retome'):
            s.pedir('arte','')
        self.assertEqual(len(s.chamadas),3)
        self.assertTrue(Simulado({'arte':True}).pedir('arte',''))


if __name__=='__main__':
    unittest.main(verbosity=2)
