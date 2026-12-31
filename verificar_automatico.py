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


class Estado(unittest.TestCase):
    def test_bloqueio(self):
        from modelo.execucao import bloquear
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as raiz, bloquear(Path(raiz)):
            with self.assertRaises(Interrupcao):
                with bloquear(Path(raiz)):pass

    def test_reuso_e_protecao(self):
        from modelo.execucao import Trabalho
        from tempfile import TemporaryDirectory
        from shutil import copytree
        with TemporaryDirectory() as tmp:
            base=Path(tmp)
            raiz=base/'programa'
            raiz.mkdir()
            for arq in ('AGENTS.md','nico','catalogo.json','requirements.txt'):
                (raiz/arq).write_text('v2')
            t=Trabalho(raiz,base,'Qual é o tema?')
            entrada=base/'insumos'
            copytree(RAIZ/'exemplos/chuva_completa',entrada)
            saida=base/'Saida'
            saida.mkdir()
            for n in range(7):(saida/str(n)).write_text('arquivo')
            t.registrar(entrada,saida,89)
            self.assertEqual(t.reaproveitar(entrada,base),saida)
            (saida/'3').write_text('mudou')
            self.assertIsNone(t.reaproveitar(entrada,base))
            (saida/'3').write_text('arquivo')
            (entrada/'roteiro.txt').write_text('novo')
            self.assertIsNone(t.reaproveitar(entrada,base))
            (raiz/'AGENTS.md').write_text('mudou')
            with self.assertRaises(ValueError):t.conferir_motor()

    def test_relatorio_reune_ausencias(self):
        from modelo.previa import validar
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as raiz:
            with self.assertRaises(ValueError) as e:validar(Path(raiz))
            for arq in ('plano.json','edicao.json','roteiro.txt','pecas.svg','Publicacao.txt','Fontes_e_licencas.txt'):
                self.assertIn(arq,str(e.exception))

if __name__=='__main__':
    unittest.main(verbosity=2)
