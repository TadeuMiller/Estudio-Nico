"""Testes offline do comando oficial e do padrão de publicação v2."""
import json
from pathlib import Path
import subprocess as sp
import sys
from tempfile import TemporaryDirectory
from unittest import TestCase, main
from unittest.mock import patch
from zipfile import ZipFile

RAIZ=Path(__file__).resolve().parent
sys.path.insert(0,str(RAIZ))
from modelo import redes
from modelo.layout import PALCO,APRESENTADOR,seguro
from modelo.pacote import localizar, preparar, legendas, tempo_srt, preparar_capa
from modelo.producao import quadro
from modelo.plano import Leitor

class Oficial(TestCase):
    def setUp(self):
        tmp=TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.base=Path(tmp.name)
        self.entrada=self.base/'material'
        self.saida=self.base/'entregas'
        self.entrada.mkdir()
        self.texto='Olhe aqui!'
        self.plano=dict(versao=2,titulo=self.texto,familia='natureza',arte='pecas.svg',
            cenas=[dict(id='unica',objetivo='Exibir o círculo',texto=self.texto,
                        cartoes=[dict(texto=self.texto,quadros=60,destaque='',rosto='alegre',alvo='publico')])],
            trilhas={},alvos={},relacoes=[],conferencias=[],vista='vista',
            grupos=[dict(id='vista',camadas=[dict(arte='circulo',x=384,y=430,escala=14)])])
        self.cfg=dict(arquivo='Teste',capa=dict(quadro=19,texto=self.texto,palavra=2,rosto='alegre',alvo='publico'))
        for n in ('roteiro.txt','Publicacao.txt','Fontes_e_licencas.txt'):
            (self.entrada/n).write_text(self.texto,encoding='utf8')
        (self.entrada/'pecas.svg').write_text(
            '<svg xmlns="http://www.w3.org/2000/svg"><defs><g id="circulo">'
            '<circle r="30" fill="#33abde"/></g></defs></svg>',encoding='utf8')
        self.salvar()

    def salvar(self):
        for nome,dados in [('plano',self.plano),('edicao',self.cfg)]:
            (self.entrada/(nome+'.json')).write_text(json.dumps(dados),encoding='utf8')

    def test_comando_sem_arquivos_prontos(self):
        sp.run([sys.executable,'-I','-B',str(RAIZ/'produzir.py'),str(self.entrada),
                '--saida',str(self.saida),'--processos','2'],check=True,cwd=self.base)
        pasta=self.saida/'Teste'
        with ZipFile(pasta/'Teste.zip') as pacote:
            self.assertEqual(set(pacote.namelist()),{'Teste.mp4','Teste_sem_som.mp4','Capa.png',
                                                      'Legendas.srt','Publicacao.txt','Fontes_e_licencas.txt'})
            self.assertIsNone(pacote.testzip())
            self.assertEqual(pacote.read('Legendas.srt').decode(),
                             '1\n00:00:00,000 --> 00:00:02,000\nOlhe aqui!\n')

    def test_efeitos_curtos_e_silencio(self):
        from types import SimpleNamespace
        from modelo.efeitos import sonorizar, conferir_audio
        plano=SimpleNamespace(total=90,sons=[(0,'pulo',.091),(25,'gota',.14),(56,'apito',.13)])
        fonte=self.base/'silencio.mp4'
        destino=self.base/'efeitos.mp4'
        sp.run(['ffmpeg','-nostdin','-v','error','-f','lavfi','-i','color=s=64x64:r=30:d=3',
                '-an','-c:v','libx264',str(fonte)],check=True)
        sonorizar(plano,fonte,destino)
        dados=sp.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(destino)])
        faixa=json.loads(dados)['streams'][1]
        conferir_audio(destino,faixa,plano)
        plano.sons=plano.sons[1:]
        with self.assertRaisesRegex(ValueError,'difere'):conferir_audio(destino,faixa,plano)

    def test_falha_se_roteiro_divergir(self):
        (self.entrada/'roteiro.txt').write_text('Outra frase!',encoding='utf8')
        with self.assertRaisesRegex(ValueError,'diverge'):preparar(self.entrada)

    def test_preserva_arquivos_anteriores(self):
        from modelo.pacote import salvar_edicao
        antiga=self.saida/'Teste'
        antiga.mkdir(parents=True)
        (antiga/'original').touch()
        destino=salvar_edicao(self.entrada,self.saida,'Teste')
        self.assertTrue((antiga/'original').exists())
        self.assertTrue((destino/'plano.json').exists())
        self.assertEqual(destino.name,'Teste-02')

    def test_recusa_nome_e_capa_invalidos(self):
        self.cfg['arquivo']='../subir'
        self.salvar()
        with self.assertRaises(ValueError):preparar(self.entrada)
        self.cfg.update(arquivo='Teste')
        self.cfg['capa']['quadro']=60
        self.salvar()
        l,config,_=preparar(self.entrada)
        with self.assertRaises(ValueError):preparar_capa(l,config['capa'])

    def test_cabeca_maior_e_palco_original(self):
        self.assertAlmostEqual(APRESENTADOR[2]/.68,1.25)
        self.assertEqual(PALCO,(120,60,768,864,1))
        l=Leitor(self.entrada/'plano.json')
        self.assertTrue(seguro(*redes.limites(l.plano)))
        with patch.object(redes,'APRESENTADOR',(202,1142,.85)):
            with self.assertRaises(ValueError):redes.limites(l.plano)
        with patch.object(redes,'APRESENTADOR',(290,1142,.85)):
            with self.assertRaises(ValueError):redes.limites(l.plano)

    def test_edicao_chuva(self):
        l,cfg,_=preparar(localizar(RAIZ,'chuva'))
        self.assertEqual((l.plano.total,len(l.plano.falas)),(2670,17))
        self.assertEqual(tempo_srt(l.plano.total),'00:01:29,000')
        self.assertEqual(legendas(l.plano).count(' --> '),32)
        self.assertEqual(l.plano.falas[-1],'Mostre com as mãos!')
        self.assertTrue(cfg['capa']['texto'].endswith('?'))

    def test_otimizacao_preserva_pixels(self):
        l,_,_=preparar(localizar(RAIZ,'chuva'))
        desenhar=l.desenhar
        for n in [34,1007,1433,1553,2221,2624]:
            rapido=quadro(l.plano,l,n)
            with patch.object(l,'desenhar',side_effect=lambda inst:desenhar(inst,completo=True)):
                self.assertEqual(rapido==quadro(l.plano,l,n),True,n)

if __name__=='__main__':
    main(verbosity=2)
