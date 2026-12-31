"""Cliente somente leitura. A IA responde com dados e o Nico decide o que gravar."""
import json
from pathlib import Path
import re
import subprocess as sp
from tempfile import TemporaryDirectory

from .cota import consultar,executavel,ambiente,finalizar,Interrupcao
from .plano import sem_repetidos


def opcoes(cli,pasta,fase,imagens):
    # O diretório temporário é isolado e não é um repositório. O sandbox continua ativo.
    cmd=[cli,'--ask-for-approval','never','--sandbox','read-only',
         '-c','forced_login_method="chatgpt"','-c','features.shell_tool=false',
         '-c','features.multi_agent=false',
         '-c','web_search="'+('live' if fase=='pesquisa' else 'disabled')+'"',
         'exec','--ignore-user-config','--skip-git-repo-check','--ephemeral',
         '--json','--cd',str(pasta),'-o',str(pasta/'resposta.json')]
    for caminho in imagens:cmd.extend(['--image',str(caminho.resolve())])
    return cmd+['-']


def interpretar(txt):
    txt=txt.strip()
    if txt.startswith(chr(96)*3):
        txt=txt.partition('\n')[2].removesuffix(chr(96)*3).strip()
    if len(txt)>1_000_000:raise ValueError('Resposta grande demais.')
    try:
        obj=json.loads(txt,object_pairs_hook=sem_repetidos,
                       parse_constant=lambda _:None)
    except (ValueError,RecursionError):
        raise ValueError('Resposta fora do formato JSON solicitado.') from None
    if not isinstance(obj,dict):raise ValueError('Esperado objeto JSON.')
    return obj


def resumo_eventos(log,retorno,tempo):
    """Somente contagens e categorias fixas. Nunca persistir conteúdo do CLI."""
    from collections import Counter
    tipos,itens,erros=Counter(),Counter(),set()
    conhecidos={'thread.started','turn.started','turn.completed','turn.failed','error',
                'item.started','item.updated','item.completed','web_search_call','web_search'}
    classes={'web_search','web_search_call','agent_message','reasoning','command_execution',
             'file_change','mcp_tool_call','todo_list','error'}
    log.seek(0)
    for linha in log:
        try:obj=json.loads(linha)
        except (ValueError,RecursionError):obj=None
        if not isinstance(obj,dict):
            tipos['sem_json']+=1
        else:
            tipo=obj.get('type')
            tipo=tipo if isinstance(tipo,str) and tipo in conhecidos else 'outro'
            tipos[tipo]+=1
            item=obj.get('item')
            classe=item.get('type') if isinstance(item,dict) else None
            if item:itens[classe if isinstance(classe,str) and classe in classes else 'outro']+=1
            if tipo not in ('turn.failed','error') and classe!='error' and not obj.get('error'):
                continue
        if not retorno and not isinstance(obj,dict):continue
        for padrao,codigo in [(rb'429|rate.limit|usage.limit|quota','cota'),
                              (rb'401|403|unauthorized','acesso'),(rb'\b5\d\d\b','servico'),
                              (rb'timed.out|timeout','tempo'),(rb'web.search','busca'),
                              (rb'network|connection|dns','rede')]:
            if re.search(padrao,linha,re.I):
                erros.add(codigo)
                break
        else:erros.add('outro')
    if tempo:erros.add('tempo')
    if retorno and not erros:erros.add('processo')
    busca=any(tipos[k] or itens[k] for k in ('web_search','web_search_call'))
    return dict(tipos=dict(tipos),itens=dict(itens),erros=sorted(erros),
                busca_observada=busca,retorno=retorno)


class Codex:
    cota=staticmethod(consultar)

    def pedir(self,fase,instrucao,imagens=(),**opcoes_extras):
        with TemporaryDirectory(prefix='nico-leitura-') as tmp:
            pasta=Path(tmp)
            cmd=opcoes(executavel(),pasta,fase,imagens)
            # Nenhum texto da pergunta se torna opção, nome de arquivo ou comando.
            with (pasta/'eventos').open('w+b') as log:
                p=sp.Popen(cmd,cwd=pasta,env=ambiente(),stdin=sp.PIPE,
                           stdout=log,stderr=log,start_new_session=True)
                tempo=False
                try:
                    p.communicate(instrucao.encode('utf8'),timeout=420)
                except sp.TimeoutExpired:
                    tempo=True
                    raise Interrupcao('O Codex excedeu o tempo da fase. Progresso salvo.') from None
                finally:
                    finalizar(p)
                    registrar=opcoes_extras.get('registrar')
                    if registrar:
                        registrar('codex_exec',busca_habilitada=fase=='pesquisa',
                                  **resumo_eventos(log,p.returncode,tempo))
                arquivo=pasta/'resposta.json'
                if p.returncode or not arquivo.is_file():
                    log.seek(0)
                    msg=log.read(250000).decode('utf8','ignore')
                    if re.search('usage.limit|rate.limit|quota|limit.reached',msg,re.I):
                        raise Interrupcao('Limite de uso informado pelo Codex. Consulte a renovação no ChatGPT.')
                    raise Interrupcao('O Codex não concluiu a fase. Confira a conexão e codex login status no Ubuntu.')
                return interpretar(arquivo.read_text('utf8'))
