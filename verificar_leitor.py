"""Testes com formas neutras e planos descobertos no disco, sem cadastrar assuntos."""
import json
import sys
import unittest
from math import hypot
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from modelo.movimento import Percurso, Trilha, vincular
from modelo.plano import Leitor
from modelo.producao import quadro

ARTE = ('<svg xmlns="http://www.w3.org/2000/svg"><defs><g id="bola">'
        '<circle r="30" fill="#ee0044"/></g></defs></svg>')


class Movimento(unittest.TestCase):
    def test_curvas(self):
        for modo,esperado in [('degrau',0), ('linear',.25), ('suave',.103515625)]:
            tr = Trilha(dict(curva=modo,chaves=[[0,0],[1,1]]))
            self.assertAlmostEqual(tr.ler(.25),esperado)
            self.assertEqual(tr.ler(1),1)
            self.assertEqual(tr.ler(2),1)
        self.assertAlmostEqual(Trilha(dict(curva='tangentes',
            chaves=[[0,0,2],[1,1,0]])).ler(.5),.75)

    def test_tempos(self):
        for ch in [[],[[1,1]],[[0,0],[0,1]],[[0,0],[1,float('nan')]]]:
            with self.assertRaises(ValueError):
                Trilha(dict(chaves=ch))

    def test_vinculos(self):
        for ang in range(360):
            st = {}
            vincular(st,dict(tipo='orbita', id='a', centro=[1,2],raio=3,angulo=ang))
            vincular(st,dict(tipo='guia', id='b', ponto='a',distancia=7,y=1,lado=1))
            self.assertAlmostEqual(hypot(st['a.x']-1,st['a.y']-2),3)
            self.assertAlmostEqual(hypot(st['a.x']-st['b.x'],st['a.y']-1),7)
        with self.assertRaisesRegex(ValueError,'inalcançável'):
            vincular(st,dict(tipo='guia',id='c',ponto='a',distancia=1,y=30,lado=1))

    def test_percurso(self):
        caminho = Percurso([[2,3],[2,53],[2,63,12,63],[22,63,22,63,32,63]])
        x,y,ang,op,q = next(caminho.amostras(30,40))
        self.assertEqual((x,y,ang,op),(2,33,90,1))
        with self.assertRaises(ValueError):
            list(caminho.amostras(0,0))


class Entrada(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.pasta = Path(temp.name)
        self.svg = self.pasta/'formas.svg'
        self.svg.write_text(ARTE, encoding='utf8')
        self.item = dict(arte='bola', x='abscissa', y=240)
        self.cartao = dict(texto='Olhe aqui.',quadros=60,destaque='aqui',rosto='alegre',alvo='olhar')
        self.cena = dict(id='inicio',objetivo='Acompanhar',texto='Olhe aqui.',cartoes=[self.cartao])
        self.dados = dict(versao=1,titulo='Ponto',arte='formas.svg',familia='cotidiano',
            cenas=[self.cena],alvos={},relacoes=[],trilhas=dict(abscissa=dict(chaves=[[0,90],[2,420]])),
            grupos=[dict(id='geral',camadas=[self.item])],vista='geral',conferencias=[])

    def carregar(self):
        arq = self.pasta/'plano.json'
        arq.write_text(json.dumps(self.dados),encoding='utf8')
        return Leitor(arq)

    def test_estado_e_repetibilidade(self):
        leitor = self.carregar()
        self.assertEqual(leitor.validar()['quadros'],60)
        inicio = quadro(leitor.plano,leitor,0)
        self.assertNotEqual(inicio,quadro(leitor.plano,leitor,45))
        self.assertEqual(inicio,quadro(leitor.plano,leitor,0))

    def test_boca_nos_pixels_sem_marcas_no_json(self):
        # Mesmo quadro, rosto e legenda. O recorte só muda se os lábios forem desenhados.
        from unittest.mock import patch
        from modelo.rosto import SORRISO
        import numpy as np
        leitor=self.carregar()
        fala=leitor.plano.articulacoes[0]
        pico=max(range(fala.fim),key=lambda n:fala.boca(n)[1])
        def pixels(n):
            dados=quadro(leitor.plano,leitor,n)
            return np.frombuffer(dados,np.uint8).reshape(1920,1080,4)
        aberta=pixels(pico)
        pausa=pixels(fala.fim)
        with patch('modelo.fala_visual.Articulacao.boca',return_value=SORRISO):
            fechada=pixels(pico)
            self.assertTrue(np.array_equal(pausa,pixels(fala.fim)))
        self.assertGreater(np.count_nonzero(aberta[1440:1530,120:250]!=fechada[1440:1530,120:250]),100)
        self.assertTrue(np.array_equal(aberta[:,430:],fechada[:,430:]))
        self.assertTrue(np.array_equal(aberta[1420:1740,460:1020],pausa[1420:1740,460:1020]))

    def test_arte_ativa_ou_externa(self):
        for trecho in ['<script/>','<use href="https://invalid/"/>','<g onclick="x"/>',
                       '<path fill="url(file:///x)"/>','<foreignObject/>']:
            self.svg.write_text(ARTE.replace('</g>',trecho+'</g>'),encoding='utf8')
            with self.assertRaises(ValueError):
                self.carregar()

    def test_sem_peca_ou_grupo(self):
        for item in [dict(arte='xyz'),dict(grupo='geral'),dict(arte='bola',funcao='extra')]:
            self.dados['grupos'][0]['camadas'] = [item]
            with self.assertRaises(ValueError):
                self.carregar()

    def test_canal_ausente_em_camada_oculta(self):
        self.item.update(alfa=0,x='ausente')
        with self.assertRaisesRegex(ValueError,'Canal'):
            self.carregar().validar()

    def test_texto_e_leitura(self):
        self.cartao['texto'] = 'O texto foi trocado'
        with self.assertRaisesRegex(ValueError,'texto aprovado'):
            self.carregar()
        self.cena['texto'] = self.cartao['texto']
        self.cartao['destaque'] = 'texto'
        with self.assertRaisesRegex(ValueError,'9 caracteres'):
            self.carregar()
        self.dados['ritmo'] = 'referencia'
        self.carregar().validar()

    def test_conferencia_interior(self):
        self.dados['conferencias'] = [dict(nome='distância', soma=['abscissa'],
                                            limites=[0,100],quadros=[30,31])]
        with self.assertRaisesRegex(ValueError,'Quadro 30'):
            self.carregar().validar()

    def test_planos_entregues(self):
        arquivos = sorted((ROOT/'exemplos').glob('*/plano.json'))
        self.assertTrue(arquivos)
        for arq in arquivos:
            with self.subTest(plano=arq.parent.name):
                leitor = Leitor(arq)
                leitor.validar()
                for n in leitor.plano.marcos:
                    self.assertTrue(quadro(leitor.plano,leitor,n))


if __name__=='__main__':
    unittest.main(verbosity=2)
