"""Vincula uma prévia local aos materiais usados para produzi-la."""
from datetime import datetime,timezone
import re
from shutil import copyfile
from .execucao import gravar,materiais,soma
from .leitura import exigir
from .pacote import ler_json,TEXTOS


def agora():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')


def pasta_privada(t,nome):
    exigir(isinstance(nome,str) and re.fullmatch(
        'Nico_'+t.id[:12]+r'_RASCUNHO(?:-[0-9]{2,5})?',nome),
        'Informe o nome exato da pasta do rascunho desta pergunta.')
    raiz=t.local/'rascunhos-locais'
    pasta=raiz/nome
    exigir(not any(p.is_symlink() for p in (raiz,pasta,pasta/'materiais',pasta/'historico.json')),
           'Cópia privada com link externo.')
    return pasta


def assinaturas(pasta):
    arquivos={}
    exigir(not pasta.is_symlink() and not pasta.parent.is_symlink(),'Rascunho com link externo.')
    for nome in ('RASCUNHO_EM_REVISAO.mp4','Problemas.txt'):
        arq=pasta/nome
        exigir(not arq.is_symlink() and arq.is_file(),'Arquivo ausente ou com link externo no rascunho.')
        arquivos[nome]=soma(arq)
    return arquivos


def guardar(t,pasta,destino,assinatura,*,origem=None,alteracoes=()):
    privado=pasta_privada(t,destino.name)
    copia=privado/'materiais'
    copia.mkdir(mode=0o700,parents=True,exist_ok=False)
    exigir(materiais(pasta)==assinatura,'Os materiais mudaram após a exportação.')
    for nome in ('plano.json','edicao.json','roteiro.txt',ler_json(pasta/'plano.json')['arte'],*TEXTOS):
        copyfile(pasta/nome,copia/nome)
    exigir(materiais(copia)==assinatura,'Cópia incompleta do rascunho.')
    gravar(privado/'historico.json',dict(episodio=t.id,rascunho=destino.name,
           criado=agora(),motor=t.versao,materiais=assinatura,arquivos=assinaturas(destino),
           status='em_revisao',origem=origem,correcoes_manuais=bool(alteracoes),
           alteracoes=list(alteracoes),aprovacoes=[]))


def conferir(t,saida,nome):
    privado=pasta_privada(t,nome)
    arq=privado/'historico.json'
    exigir(arq.is_file(),'Rascunho sem cópia privada verificável. Confira o nome e a pergunta.')
    registro=ler_json(arq)
    exigir(registro['episodio']==t.id and registro['rascunho']==nome and registro['motor']==t.versao,
           'O rascunho pertence a outra edição ou versão do motor. Confira uma nova prévia.')
    exigir(registro['arquivos']==assinaturas(saida/'rascunhos'/nome) and
           registro['materiais']==materiais(privado/'materiais'),
           'O rascunho ou os materiais mudaram. Aprovação bloqueada.')
    return registro


def aprovar(t,registro,destino,duracao):
    nome=registro['rascunho']
    pasta=pasta_privada(t,nome)
    aprovacao=dict(tipo='humana',instante=agora(),pacote=destino.name,consultas=0)
    registro['aprovacoes'].append(aprovacao)
    registro['status']='aprovado_por_pessoa'
    gravar(pasta/'historico.json',registro)
    t.registrar(pasta/'materiais',destino,duracao,aprovacao='humana',rascunho=nome,
                correcoes_manuais=registro['correcoes_manuais'],aprovado_em=aprovacao['instante'])
    t.evento('aprovacao_humana',rascunho=nome,consultas=0)
