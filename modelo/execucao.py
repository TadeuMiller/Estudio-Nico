"""Controle local da produção. Nenhum log contém perguntas, credenciais ou saídas da IA."""
from contextlib import contextmanager
import fcntl
import hashlib
import json
import os
from pathlib import Path
import signal
from time import monotonic, time
import unicodedata

from .cota import Interrupcao
from .leitura import exigir
from .pacote import ler_json, TEXTOS


def gravar(arquivo, dados):
    tmp = arquivo.with_suffix(arquivo.suffix+'.novo')
    tmp.write_text(json.dumps(dados,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    tmp.replace(arquivo)


def resumo(valor):
    return hashlib.sha256(valor.encode('utf8')).hexdigest()


def chave(pergunta):
    return resumo(' '.join(unicodedata.normalize('NFC',pergunta).casefold().split()))[:24]


def soma(arq):
    with arq.open('rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()


def proteger(raiz):
    fontes = [raiz/n for n in ('AGENTS.md','nico','catalogo.json','requirements.txt')]
    fontes.extend(raiz.glob('*.py'))
    for pasta in ('modelo','testes','temas','exemplos','biblioteca'):
        fontes.extend(p for p in (raiz/pasta).rglob('*') if p.is_file() and '__pycache__' not in p.parts)
    return resumo(json.dumps([(str(p.relative_to(raiz)),soma(p)) for p in sorted(fontes)]))


def materiais(pasta):
    plano=ler_json(pasta/'plano.json')
    arte=plano['arte']
    exigir(isinstance(arte,str) and Path(arte).name==arte and arte.endswith('.svg'),'Arte inválida')
    nomes=('plano.json','edicao.json','roteiro.txt',arte,*TEXTOS)
    exigir(all(not (pasta/n).is_symlink() for n in nomes),'Material com link externo')
    return resumo(''.join(soma(pasta/n) for n in nomes))


@contextmanager
def bloquear(base):
    base.mkdir(mode=0o700,parents=True,exist_ok=True)
    with (base/'producao.lock').open('a') as f:
        try:
            fcntl.flock(f,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            raise Interrupcao('Já existe uma produção em andamento. Tente quando terminar.') from None
        yield


class Trabalho:
    def __init__(self,raiz,base,pergunta):
        self.raiz,self.base=raiz,base
        self.id=chave(pergunta)
        self.local=base/self.id
        self.local.mkdir(mode=0o700,exist_ok=True)
        self.versao=proteger(raiz)
        self.registro=self.local/'estado.json'
        self.estado=ler_json(self.registro) if self.registro.exists() else {}
        self.tempos={}
        self.fase='início'
        self.iniciou=False

    def salvar(self,**dados):
        self.estado.update(dados)
        gravar(self.registro,self.estado)

    def evento(self,evento,**dados):
        with (self.local/'fases.jsonl').open('a',encoding='utf8') as f:
            f.write(json.dumps(dict(instante=int(time()),fase=self.fase,evento=evento,**dados))+'\n')

    def conferir_motor(self):
        exigir(proteger(self.raiz)==self.versao,
               'O motor mudou durante a produção. Entrega bloqueada. Confira os arquivos e retome.')

    @contextmanager
    def etapa(self,nome,segundos=480):
        self.fase=nome
        self.evento('início')
        print('Nico · '+nome+'...',flush=True)
        def interromper(*_):
            raise Interrupcao('Tempo máximo em '+nome+'. Progresso salvo para retomada.')
        anterior=signal.signal(signal.SIGALRM,interromper)
        signal.alarm(segundos)
        inicio=monotonic()
        erro=None
        try:
            yield
        except BaseException as exc:
            erro=type(exc).__name__
            raise
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM,anterior)
            tempo=round(monotonic()-inicio,3)
            self.tempos[nome]=round(self.tempos.get(nome,0)+tempo,3)
            self.evento('erro' if erro else 'fim',segundos=tempo,tipo=erro)

    def imprimir(self):
        if self.tempos:
            print('Tempos · '+' | '.join(f'{k} {v:.1f}s' for k,v in self.tempos.items()),flush=True)
        cota=self.estado.get('cota')
        if self.iniciou and cota:
            print(f"Cota informada · semana {cota['semanal']:g}% | 5 h {cota['curta']:g}%")

    def reaproveitar(self,pasta,saida):
        ed=self.estado.get('edicao',{})
        if not ed or ed.get('motor')!=self.versao:return None
        try:
            if materiais(pasta)!=ed['materiais']:return None
            destino=saida/ed['pasta']
            if destino.resolve().parent!=saida.resolve() or destino.is_symlink():return None
            if len(ed['arquivos'])!=7:return None
            for nome,hash_ in ed['arquivos'].items():
                arq=destino/nome
                if Path(nome).name!=nome or arq.is_symlink() or soma(arq)!=hash_:return None
            return destino
        except (OSError,ValueError,TypeError,KeyError):
            return None

    def registrar(self,pasta,destino,duracao,*,aprovacao=None,**origem):
        assinaturas={arq.name:soma(arq) for arq in destino.iterdir() if arq.is_file()}
        exigir(len(assinaturas)==7,'Pacote incompleto.')
        self.salvar(edicao=dict(motor=self.versao,materiais=materiais(pasta),
                    pasta=destino.name,arquivos=assinaturas,duracao=duracao,aprovacao=aprovacao,**origem))

    def avaliar(self,pasta,saida,nota,comentario,aprovar):
        exigir(self.reaproveitar(pasta,saida),'Confira ou produza esta edição antes de avaliá-la.')
        registro=self.local/'avaliacao.json'
        anterior=ler_json(registro) if registro.is_file() else {}
        mesma=anterior.get('edicao')==self.estado['edicao']
        dados=dict(nota=nota,comentario=comentario[:1500],edicao=self.estado['edicao'],
                   aprovado=bool(aprovar or (mesma and anterior.get('aprovado'))))
        if dados['aprovado']:
            from shutil import copyfile
            arquivo=self.local/'aprovados'
            arquivo.mkdir(exist_ok=True)
            plano=ler_json(pasta/'plano.json')
            for nome in ('plano.json',plano['arte'],'Fontes_e_licencas.txt'):
                copyfile(pasta/nome,arquivo/nome)
            catalogar(arquivo,plano)
        gravar(registro,dados)
        print('Avaliação local salva.'+(' Peças aprovadas catalogadas.' if aprovar else ''))


def catalogar(pasta,plano):
    from xml.etree import ElementTree as ET
    svg=ET.parse(pasta/plano['arte']).getroot()[0]
    itens=[{'nome':g.get('id'),'descricao':g.get('id').replace('-',' '),
            'origem':plano['titulo'],'licenca':'Uso interno. Conferir Fontes_e_licencas.txt desta edição.'}
           for g in svg if g.tag.endswith('}g')]
    gravar(pasta/'catalogo.json',dict(pecas=itens,movimentos=list(plano['trilhas'])))
