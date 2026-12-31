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
                try:
                    p.communicate(instrucao.encode('utf8'),timeout=420)
                except sp.TimeoutExpired:
                    raise Interrupcao('O Codex excedeu o tempo da fase. Progresso salvo.') from None
                finally:
                    finalizar(p)
                arquivo=pasta/'resposta.json'
                if p.returncode or not arquivo.is_file():
                    log.seek(0)
                    msg=log.read(250000).decode('utf8','ignore')
                    if re.search('usage.limit|rate.limit|quota|limit.reached',msg,re.I):
                        raise Interrupcao('Limite de uso informado pelo Codex. Consulte a renovação no ChatGPT.')
                    raise Interrupcao('O Codex não concluiu a fase. Confira a conexão e codex login status no Ubuntu.')
                return interpretar(arquivo.read_text('utf8'))
