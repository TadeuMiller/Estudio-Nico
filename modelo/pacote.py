"""Publicação local de um plano v2 aprovado. Nenhum serviço de IA ou upload."""
import hashlib
import json
import re
import subprocess as sp
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from .leitura import Plano, exigir
from .plano import Leitor, campos, sem_repetidos
from .producao import exportar, imagem
from .redes import limites
from .tempo import FPS
from .tamanho import medir_quadro

TEXTOS=('Publicacao.txt','Fontes_e_licencas.txt')


def ler_json(caminho):
    return json.loads(caminho.read_text('utf-8-sig'),object_pairs_hook=sem_repetidos)


def localizar(raiz,entrada):
    pasta=Path(entrada).expanduser()
    if pasta.name=='plano.json' and pasta.is_file():
        return pasta.resolve().parent
    if pasta.is_dir() and (pasta/'plano.json').is_file():
        return pasta.resolve()
    catalogo=ler_json(raiz/'catalogo.json')
    exigir(entrada in catalogo,'Indique a pasta do episódio preparado ou um nome do catálogo. '
           'Disponíveis: '+', '.join(sorted(catalogo)))
    return (raiz/catalogo[entrada]).resolve()


def tempo_srt(n):
    segundos,ms=divmod(round(n*1000/FPS),1000)
    horas,resto=divmod(segundos,3600)
    minutos,segundos=divmod(resto,60)
    return f'{horas:02}:{minutos:02}:{segundos:02},{ms:03}'


def legendas(plano):
    blocos=[]
    for i,(a,b) in enumerate(zip(plano.marcos,plano.marcos[1:]+[plano.total])):
        frase=plano.cartoes[i][2].replace('|',' ')
        blocos.append(f'{i+1}\n{tempo_srt(a)} --> {tempo_srt(b)}\n{frase}')
    return '\n\n'.join(blocos)+'\n'


def preparar(pasta):
    leitor=Leitor(pasta/'plano.json')
    p=leitor.plano
    exigir(p.versao==2,'O comando oficial exige um plano v2. Para v1 use ler.py.')
    texto=(pasta/'roteiro.txt').read_text('utf-8-sig').splitlines()
    exigir(tuple(texto)==p.falas,'O plano diverge do roteiro aprovado.')
    config=ler_json(pasta/'edicao.json')
    campos(config,'arquivo capa')
    exigir(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,79}',config['arquivo']),'Nome de arquivo inválido')
    campos(config['capa'],'quadro texto palavra rosto alvo')
    originais={k:(pasta/k).read_text('utf-8-sig') for k in TEXTOS}
    exigir(all(t.strip() for t in originais.values()),'Faltam créditos ou texto de publicação')
    return leitor,config,originais


def preparar_capa(leitor,c):
    """Usa o desenho escolhido e o balão comum com a palavra de capa em destaque."""
    q=c['quadro']
    exigir(type(q) is int and 0<=q<leitor.plano.total,'Quadro de capa fora do episódio')
    exigir(medir_quadro(leitor,q)['ok'],'O desenho de capa ficou pequeno')
    texto=c['texto']
    cartao=(texto,6,'',c['rosto'],c['alvo'])
    p=Plano([texto],[[cartao]],leitor.plano.alvos,leitor.plano.familia,versao=2)
    limites(p)
    fala=p.articulacoes[0]
    exigir(type(c['palavra']) is int,'Indique o número da palavra da capa')
    trecho=[(a,b) for i,a,b in fala.palavras if i+1==c['palavra']]
    exigir(trecho,'Palavra de capa inexistente')
    a,b=trecho[0]
    n=max(range(a+2,b-2),key=lambda j:fala.boca(j)[1],default=(a+b)//2)
    return p,n,leitor.plano.instante(q)


def capa(leitor,c,destino):
    p,n,inst=preparar_capa(leitor,c)
    class ArteDaCapa:
        def conferir(self,_):leitor.conferir(inst)
        def desenhar(self,_):leitor.desenhar(inst)
    imagem(p,ArteDaCapa(),n,destino)


def faixa_video(arq):
    return sp.check_output(['ffmpeg','-nostdin','-v','error','-i',str(arq),'-map','0:v:0',
                            '-c','copy','-f','hash','pipe:1']).decode().strip()


def compactar(pasta,nomes,arquivo):
    with ZipFile(arquivo,'x') as pacote:
        for nome in nomes:pacote.write(pasta/nome,nome)
    with ZipFile(arquivo) as pacote:
        exigir(pacote.namelist()==nomes and pacote.testzip() is None,'Falha no ZIP')
        for nome in nomes:
            soma=hashlib.sha256((pasta/nome).read_bytes()).digest()
            exigir(hashlib.sha256(pacote.read(nome)).digest()==soma,'Arquivo diferente no ZIP')


def salvar_edicao(origem,raiz,nome,*,reservas=None):
    # Reserva o diretório de entrega sem escrever por cima de uma edição anterior.
    for indice in range(1,10001):
        local=raiz/(nome if indice==1 else f'{nome}-{indice:02}')
        if reservas and (reservas/local.name).exists():continue
        try:local.mkdir()
        except FileExistsError:continue
        for arq in origem.iterdir():arq.rename(local/arq.name)
        return local
    raise ValueError('Pasta de saídas cheia')


def rascunho(t,saida,processos,motivo,*,manual=None):
    """Exportação separada. Não cria pacote, nem registra edição ou aprovação."""
    from .execucao import materiais
    from .rascunhos import guardar
    origem=None
    alteracoes=()
    if manual is None:
        recusa=t.estado['reprovado']
        pasta=t.local/'ultima-recusa'
    else:
        pasta,origem,alteracoes=manual
        exigir(origem and alteracoes,'Registre a origem e as correções manuais.')
        recusa=dict(motor=t.versao,materiais=materiais(pasta),falhas={})
    def conferir_copia():
        t.conferir_motor()
        exigir(recusa['motor']==t.versao and materiais(pasta)==recusa['materiais'],
               'O material recusado mudou. Rascunho bloqueado.')
    conferir_copia()
    leitor,config,_=preparar(pasta)
    leitor.em_revisao=True
    linhas=['RASCUNHO EM REVISÃO — NÃO PUBLICAR',str(motivo).split(' Progresso em ')[0],'']
    if alteracoes:
        linhas.extend(['Correções manuais desde '+origem,*alteracoes,'','Aguardando avaliação humana.'])
    for chave,problema in recusa['falhas'].items():
        rotulo={'capa':'Capa','revisao':'Revisão'}.get(chave,'Cartão '+chave)
        linhas.extend(f'{rotulo} — {m}' for m in problema['motivos'])
    raiz=saida/'rascunhos'
    raiz.mkdir(parents=True,exist_ok=True)
    with TemporaryDirectory(dir=raiz,prefix='.revisao-') as tmp:
        local=Path(tmp)
        exportar(leitor.plano,leitor,local/'RASCUNHO_EM_REVISAO.mp4',
                 processos=processos,progresso=True)
        (local/'Problemas.txt').write_text('\n'.join(linhas)+'\n',encoding='utf8')
        conferir_copia()
        destino=salvar_edicao(local,raiz,config['arquivo']+'_RASCUNHO',reservas=t.local/'rascunhos-locais')
        guardar(t,pasta,destino,recusa['materiais'],origem=origem,alteracoes=alteracoes)
        return destino


def produzir(pasta,saida,processos,*,antes_de_entregar=None):
    leitor,config,textos=preparar(pasta)
    p=leitor.plano
    nome=config['arquivo']
    videos=[nome+'.mp4',nome+'_sem_som.mp4']
    arquivos=videos+['Capa.png','Legendas.srt',*TEXTOS]
    saida.mkdir(parents=True,exist_ok=True)
    print(f'{p.total/FPS:g} s, {len(p.falas)} cenas. Conferindo capa, leitura, desenho e margens...',flush=True)
    with TemporaryDirectory(dir=saida,prefix='.nico-') as tmp:
        trabalho=Path(tmp)
        capa(leitor,config['capa'],trabalho/'Capa.png')
        (trabalho/'Legendas.srt').write_text(legendas(p),encoding='utf-8')
        for k,v in textos.items():(trabalho/k).write_text(v,encoding='utf-8')
        com,sem=(trabalho/k for k in videos)
        exportar(p,leitor,com,sem_som=sem,processos=processos,progresso=True)
        exigir(faixa_video(com)==faixa_video(sem),'As cópias não têm a mesma imagem')
        compactar(trabalho,arquivos,trabalho/(nome+'.zip'))
        if antes_de_entregar:antes_de_entregar()
        return salvar_edicao(trabalho,saida,nome)
