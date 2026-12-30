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

    def test_balao_v2_mesmo_relogio_e_posicoes(self):
        import numpy as np
        from modelo.redes import compor, acender, limites, borda, deslocamento
        from modelo.fala_visual import articular
        from modelo.rosto import SORRISO
        self.dados['versao']=2
        p=self.carregar().plano
        limites(p)
        self.assertEqual(len({borda(t) for t in ('O quê?', 'Olha!', 'Aqui.')}),3)
        self.assertGreater(deslocamento(0)-deslocamento(.17),13)
        self.assertLess(abs(deslocamento(1)),3)
        fala=p.articulacoes[0]
        for i,a,b in fala.palavras:
            self.assertEqual(acender(fala,(a+b)//2),(i,1))
            self.assertTrue(any(fala.boca(n)!=SORRISO for n in range(a,b)))
        self.assertEqual(acender(fala,fala.fim),(None,0))
        self.assertEqual(fala.boca(fala.fim),SORRISO)
        self.assertEqual([i for i,_,_ in articular('Vai, vai! 12.',120).palavras],[0,1,2])
        for texto in ('Já!', 'Olhe aqui.', 'Olha só|que legal!', 'A água dessa|poça pode|virar chuva?'):
            tam,celulas=compor(texto)
            for i,(_,x,y,l) in enumerate(celulas):
                self.assertLess(abs(x)+l*.53,248)
                if i and celulas[i-1][2]==y:
                    self.assertGreater(x-l*.53,celulas[i-1][1]+.53*celulas[i-1][3])
        # O pulinho é comum a todas as letras. Só muda um bloco quando se
        # acende uma única palavra, mesmo se o movimento do balão for suspenso.
        from unittest.mock import patch
        l=self.carregar()
        with patch('modelo.redes.deslocamento',return_value=0):
            a,b=fala.palavras[0][1:]
            n=(a+b)//2
            def pixels():
                return np.frombuffer(quadro(l.plano,l,n),np.uint8).reshape(1920,1080,4)
            aceso=pixels()
            with patch('modelo.redes.acender',return_value=(None,0)):
                ref=pixels()
            _,celulas=compor('Olhe aqui.')
            from modelo.redes import X,Y
            corte=round(X+celulas[1][1]-celulas[1][3]*.53)
            self.assertTrue(np.array_equal(aceso[Y-100:Y+100,corte:],ref[Y-100:Y+100,corte:]))
            self.assertFalse(np.array_equal(aceso[Y-100:Y+100,:corte],ref[Y-100:Y+100,:corte]))

    def test_reprova_desenho_pequeno_ou_baixo(self):
        self.dados['versao']=2
        self.item.update(x=384,y=432)
        for escala in (1,11,12.5):
            self.item['escala']=escala
            with self.assertRaisesRegex(ValueError,'Desenho pequeno'):
                self.carregar().validar()
        self.item['escala']=14
        self.assertEqual(self.carregar().validar()['cartoes_medidos'],1)

    def test_fundo_rotulo_e_lupa_vazia_nao_aprovam(self):
        self.dados.update(versao=2,paisagem='amplo')
        grande=dict(arte='bola',x=384,y=432,escala=14)
        self.dados['grupos'].insert(0,dict(id='amplo',camadas=[grande]))
        camadas=self.dados['grupos'][1]['camadas']
        camadas.append(dict(rotulo='GRANDE',x=390,y=690,tamanho=160))
        camadas.append(dict(grupo='amplo'))
        for papel in ('apoio','rotulo','instrumento'):
            camadas[-1]['papel']=papel
            with self.assertRaisesRegex(ValueError,'Desenho pequeno'):
                self.carregar().validar()

    def test_um_cartao_ruim_reprova_toda_a_cena(self):
        self.dados.update(versao=2)
        self.cartao['quadros']=60
        self.cena['cartoes'].append(self.cartao.copy())
        self.cena['texto']='Olhe aqui. Olhe aqui.'
        self.dados['trilhas']['tamanho']=dict(curva='degrau',chaves=[[0,14],[2,1]])
        self.item.update(x=384,y=432,escala='tamanho')
        with self.assertRaisesRegex(ValueError,'cartão 2'):
            self.carregar().validar()

    def test_efeitos_invalidos_ou_fora_da_cena(self):
        self.dados['versao']=2
        for s in [dict(tipo='voz',quadro=3),dict(tipo='gota',quadro=59),
                  dict(tipo='apito',quadro=12,ganho=1),dict(tipo='pulo',quadro=-3),
                  dict(tipo='gota',quadro=2,arquivo='a.wav')]:
            self.dados['sons']=[s]
            with self.assertRaises(ValueError): self.carregar()
        self.dados['versao']=1
        with self.assertRaises(ValueError): self.carregar()

    def test_exportacao_dupla_e_sem_voz(self):
        from modelo.producao import exportar, verificar_mp4
        import subprocess as sp
        self.item.update(x=384,y=432,escala=14)
        self.dados.update(versao=2,sons=[dict(tipo='gota',quadro=12),dict(tipo='apito',quadro=32)])
        l=self.carregar()
        sonoro,mudo=self.pasta/'som.mp4',self.pasta/'mudo.mp4'
        with self.assertRaises(ValueError): exportar(l.plano,l,sonoro,sem_som=sonoro)
        exportar(l.plano,l,sonoro,sem_som=mudo)
        with self.assertRaises(ValueError): verificar_mp4(sonoro,l.plano,com_som=False)
        with self.assertRaises(ValueError): verificar_mp4(mudo,l.plano,com_som=True)
        def video(arquivo):
            return sp.check_output(['ffmpeg','-v','error','-i',str(arquivo),
                                    '-map','0:v:0','-c','copy','-f','hash','pipe:1'])
        self.assertEqual(video(sonoro),video(mudo))
        with self.assertRaisesRegex(ValueError,'já existe'):exportar(l.plano,l,sonoro)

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
