"""Execute com python -I -B verificar.py. Sem arquivos de vídeo, serviços externos ou motor antigo."""
import sys
from pathlib import Path
import unittest
from dataclasses import replace
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
from modelo import palco
from modelo.tempo import step, window
from modelo.leitura import Plano, conferir, atuar
from modelo.fala_visual import articular, PAUSA_MINIMA
from modelo.rosto import SORRISO
from modelo.tempo import FPS
from unittest.mock import patch
from modelo.conferencia import limites_nico
from modelo.producao import exportar, rasterizar, quadro
from modelo.cenarios import FAMILIAS, escolher
from modelo.leitura import diagramar, largura, font
from modelo.layout import CAIXA, LARGURA_TEXTO, BASE_CENA, NICO_Z
from modelo.conferencia import referencia
from previa import preparar, EXEMPLOS
import hashlib
import numpy as np
from temas.eclipse.cena import Totalidade, Astro, Alinhamento


class Modelo(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        pasta=ROOT/'temas'/'eclipse'
        cls.eclipse=Plano.carregar(pasta/'roteiro.txt',pasta/'leitura.json')
        cls.vapor=Plano.carregar(ROOT/'testes'/'vapor.txt',ROOT/'testes'/'vapor.json')

    def test_regressao_do_vapor(self):
        self.assertEqual(conferir(self.vapor),dict(cenas=16,telas=39,quadros=4200,
            segundos=140,palavras=195,menor_fonte=65,max_caracteres_s=8.33))

    def test_roteiro_do_eclipse(self):
        est=conferir(self.eclipse)
        self.assertEqual((est['cenas'],est['palavras'],est['telas']),(16,199,33))
        self.assertGreaterEqual(est['menor_fonte'],65)

    def test_articulacao_e_pausa_em_todos_os_cartoes(self):
        # Antes o sorriso era obrigatório em todos os quadros. Agora só no repouso.
        for p in (self.vapor,self.eclipse):
            for i,ini in enumerate(p.marcos):
                fim=round(p.cartoes[i][1]*FPS)
                bocas=[atuar(p,p.instante(n))[0].boca for n in range(ini,fim)]
                parada=p.articulacoes[i].fim
                self.assertEqual(bocas[0],SORRISO)
                self.assertGreater(max(b[1] for b in bocas),8)
                self.assertGreaterEqual(fim-ini-parada,PAUSA_MINIMA)
                self.assertTrue(all(b==SORRISO for b in bocas[parada:]))

    def test_poses_dependem_das_palavras(self):
        def pico(texto):
            fala=articular(texto,90)
            return max((fala.boca(n) for n in range(fala.fim)),key=lambda b:b[1])
        self.assertGreater(pico('Pá')[1],pico('Pi')[1])
        self.assertLess(pico('Pó')[0],pico('Pi')[0])
        for palavra in ('pá','bá','má'):
            self.assertEqual(articular(palavra,90).boca(2)[1],0)
        self.assertGreater(pico('12')[1],0)
        self.assertEqual(articular('…',60).fim,0)

    def test_abertura_vertical_preserva_contorno_e_repouso(self):
        import skia as sk
        from modelo import desenho,rosto
        from modelo.fala_visual import VOGAIS

        def limites(pose):
            imagem=np.zeros((110,120,4),dtype=np.uint8)
            tela=sk.Surface.MakeRasterDirect(sk.ImageInfo.MakeN32Premul(120,110),imagem,480)
            cv=tela.getCanvas()
            cv.translate(60,0)
            with patch.object(desenho,'c',cv):
                rosto.desenhar_boca(pose)
            cv.flush()
            y,x=np.nonzero(imagem[:,:,3])
            return (x.min(),x.max(),y.min(),y.max())

        for pose in (*VOGAIS.values(),SORRISO):
            with patch.object(rosto,'GANHO_ABERTURA',1):
                anterior=limites(pose)
            atual=limites(pose)
            if pose==SORRISO:
                self.assertEqual(atual,anterior)
                continue
            self.assertEqual(atual[:2],anterior[:2])
            self.assertGreater(atual[2],40)  # abaixo do nariz
            self.assertLess(atual[3],92)     # acima do queixo
            ganho=int(atual[3]-atual[2])-int(anterior[3]-anterior[2])
            self.assertAlmostEqual(ganho,.30*pose[1],delta=2)

    def test_pontuacao_e_quebra(self):
        normal=articular('Vem cá',90)
        self.assertEqual(normal,articular('Vem|cá',90))
        virgula=articular('Vem, cá',90)
        self.assertGreater(virgula.fim,normal.fim)
        self.assertTrue(any(virgula.boca(n)==SORRISO for n in range(3,virgula.fim-2)))

    def test_fala_curta_nao_estica_com_a_legenda(self):
        a=articular('Oi!',60)
        b=articular('Oi!',180)
        self.assertEqual(a,b)
        self.assertGreater(a.fim,0)
        self.assertLess(a.fim,FPS)
        self.assertTrue(all(b.boca(n)==SORRISO for n in range(b.fim,180)))

    def test_conferencia_rejeita_boca_parada_ou_aberta_na_pausa(self):
        p=Plano(['Tudo bem?'],[[('Tudo bem?',2,'','alegre','olhar')]],{})
        for pose,erro in [(SORRISO,'Falta articulação'),((21,15,1,.5,5),'Boca aberta na pausa')]:
            with patch('modelo.fala_visual.Articulacao.boca',return_value=pose):
                with self.assertRaisesRegex(ValueError,erro):
                    conferir(p)

    def test_sem_invasao_de_legenda(self):
        for plano in (self.vapor,self.eclipse):
            x1,y1,x2,y2=limites_nico(plano)
            print(plano.familia,'limites do Nico em pixels',(x1,y1,x2,y2),flush=True)
            self.assertLess(x2,CAIXA[0]-4)
            self.assertGreater(y1,BASE_CENA)
            self.assertTrue(590<y2-y1+1<660)
            self.assertAlmostEqual(NICO_Z/.57,2,delta=.08)

    def test_todas_as_familias(self):
        self.assertEqual(set(FAMILIAS),{'espaco','natureza','maquinas','corpo_humano','cotidiano'})
        self.assertEqual(escolher('máquinas'),'maquinas')
        self.assertEqual(escolher('corpo humano'),'corpo_humano')
        with self.assertRaises(ValueError):escolher('espaço sideral desconhecido')
        hashes=set()
        for nome in FAMILIAS:
            palco.iniciar(nome)
            xml=palco.fechar()
            ElementTree.fromstring(xml)
            buf=rasterizar(xml)
            pixels=np.frombuffer(buf,np.uint8).reshape(1920,1080,4)
            self.assertEqual(pixels[:,:,3].min(),255)
            self.assertGreater(np.std(pixels[::19,::19,:3]),12)
            hashes.add(hashlib.sha256(buf).digest())
        self.assertEqual(len(hashes),5)

    def test_heranca_de_cenario(self):
        self.assertEqual(self.vapor.familia,'maquinas')
        self.assertEqual(self.eclipse.familia,'espaco')
        for nome in EXEMPLOS:
            plano,arte,n=preparar(nome)
            a=np.frombuffer(quadro(plano,arte,n),np.uint8).reshape(1920,1080,4)
            plano.familia='natureza'
            b=np.frombuffer(quadro(plano,arte,n),np.uint8).reshape(1920,1080,4)
            self.assertFalse(np.array_equal(a[:780,:75],b[:780,:75]))
            self.assertTrue(np.array_equal(a[1430:1750,464:1030],b[1430:1750,464:1030]))
            self.assertTrue(np.array_equal(a[1380:1540,135:214],b[1380:1540,135:214]))

    def test_todas_as_legendas(self):
        for p in (self.eclipse,self.vapor):
            for i,(_,_,fr,*_) in enumerate(p.cartoes):
                linhas,tam,sx=diagramar(fr)
                self.assertEqual(' '.join(linhas),fr.replace('|',' '))
                self.assertLessEqual(len(linhas),3)
                self.assertGreaterEqual(tam,65)
                for linha in linhas:
                    self.assertLessEqual(sx*largura(font(tam),linha),LARGURA_TEXTO+.001)
                ref=referencia(p,i)
                self.assertGreater(ref.max()-ref.min(),100)

    def test_fronteiras(self):
        for plano in (self.vapor,self.eclipse):
            for k,n in enumerate(plano.marcos):
                self.assertEqual(plano.instante(n).cartao,k)
                if n:self.assertEqual(plano.instante(n-1).cartao,k-1)
            with self.assertRaises(ValueError):plano.instante(plano.total)

    def test_rejeita_erro_de_texto(self):
        with self.assertRaisesRegex(ValueError,'texto aprovado'):
            Plano(['Uma lua.'],[[('Uma lua!',3,'lua','alegre','olhar')]],{})

    def test_rejeita_legenda_rapida_ou_comprida(self):
        for texto,tempo in [('Muito rápido.',1.9),('A linguagem infantil deve ser clara.',3),
                            ('A palavra superextraordinariamente é grande.',7)]:
            with self.subTest(texto=texto), self.assertRaises(ValueError):
                Plano([texto],[[(texto,tempo,'','alegre','olhar')]],{})

    def test_rejeita_destaque_e_alvo_inexistentes(self):
        for palavra,alvo in [('oceano','olhar'),('céu','inexistente')]:
            with self.assertRaises(ValueError):
                Plano(['Céu!'],[[('Céu!',3,palavra,'alegre',alvo)]],{})

    def test_outro_tema_sem_constantes_de_duracao(self):
        p=Plano(['Um livro!'],[[('Um livro!',3.2,'livro','surpresa','objeto')]],{'objeto':[450,912]})
        self.assertEqual(conferir(p)['quadros'],96)

    def test_encaixe_horizontal_e_vertical(self):
        for origem in [(0,0,732,81),(42,95,101,576),(0,0,700,500)]:
            x,y,w,h=origem
            f,a,b=palco.encaixe(origem,(62,66,956,588))
            self.assertGreaterEqual(a+x*f,61.999)
            self.assertGreaterEqual(b+y*f,65.999)
            self.assertLessEqual(a+(x+w)*f,1018.001)
            self.assertLessEqual(b+(y+h)*f,654.001)

    def test_transicao_sem_estouro(self):
        for i in range(31):
            z=i/30
            desenhados=[]
            def troca():
                palco.transicao(lambda:desenhados.append('a'),lambda:desenhados.append('b'),z)
            palco.iniciar()
            palco.painel(troca)
            ElementTree.fromstring(palco.fechar())
            self.assertTrue(desenhados)
            if i in (0,30):self.assertEqual(desenhados,['a' if not i else 'b'])
        self.assertEqual([step(0,1,x) for x in (0,.5,1)],[0,.5,1])
        self.assertEqual(window(.5,0,.2,.8,1),1)

    def test_geometria_total(self):
        a=Alinhamento()
        a.validar()
        self.assertGreater(a.metade(a.observador),0)
        with self.assertRaisesRegex(ValueError,'observador'):
            replace(a,lua=Astro(532,32)).validar()

    def test_bloqueia_video_incompleto(self):
        with TemporaryDirectory() as pasta:
            alvo=Path(pasta)/'nao_gerar.mp4'
            with self.assertRaisesRegex(ValueError,'cenas pendentes'):
                exportar(self.eclipse,Totalidade(),alvo)
            self.assertFalse(alvo.exists())


if __name__=='__main__':
    unittest.main(verbosity=2)
