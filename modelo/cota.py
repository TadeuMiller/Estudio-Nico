"""Consulta de saldo pelo protocolo local do Codex. Não inicia threads nem compra créditos."""
import json
import os
import signal
from shlex import quote
import subprocess as sp
from datetime import datetime, timezone, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

PISO_SEMANA = 15
INICIO_REAL = 20


class Interrupcao(ValueError):
    """Diagnóstico que preserva a etapa atual para retomada."""


def ambiente():
    # Lista de permissão. Nunca herdar chaves, proxies, identidade de serviço ou CODEX_HOME.
    return dict(HOME=str(Path.home()), LANG="C.UTF-8", PATH="/usr/local/bin:/usr/bin:/bin")


def executavel():
    for raiz in (Path.home()/'.local/bin', Path('/usr/local/bin'), Path('/usr/bin')):
        arq = raiz/'codex'
        if arq.is_file() and os.access(arq, os.X_OK):
            auxiliar = arq.with_name('codex-code-mode-host')
            if not auxiliar.is_file() or not os.access(auxiliar, os.X_OK):
                raise Interrupcao(
                    f'Falta o codex-code-mode-host executável ao lado de {arq}. '
                    'Extraia o auxiliar oficial da mesma versão e arquitetura do Codex. '
                    'Na pasta extraída, rode '
                    f'install -m 0755 -T ./codex-code-mode-host {quote(str(auxiliar))}. '
                    'Confira o guia de instalação no README. Nenhuma consulta iniciada.')
            return str(arq)
    raise Interrupcao('Codex CLI ausente no Ubuntu. Instale o CLI oficial e entre pelo ChatGPT.')


def finalizar(p):
    if p.poll() is None:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    p.wait()


def avaliar(dados, *, inicio=True):
    if not isinstance(dados, dict) or dados.get('planType') != 'plus':
        raise Interrupcao('Não consegui confirmar o ChatGPT Plus. Nenhuma chamada autorizada.')
    creditos = dados.get('credits') or {}
    if (not isinstance(creditos,dict) or creditos.get('unlimited') is not False
            or creditos.get('hasCredits') is not False
            or str(creditos.get('balance')) not in ('0','0.0','0.00')):
        raise Interrupcao('Créditos adicionais presentes ou saldo desconhecido. Execução bloqueada.')
    janelas = {}
    for nome in ('primary', 'secondary'):
        j = dados.get(nome)
        if not isinstance(j,dict):
            raise Interrupcao('Não foi possível verificar as duas cotas do plano.')
        uso, reset = j.get('usedPercent'), j.get('resetsAt')
        if (type(uso) not in (int,float) or not 0 <= uso <= 100 or
                type(reset) is not int or not 0 < reset < 253402300799):
            raise Interrupcao('Leitura de cota incompleta ou inválida.')
        janelas[j.get('windowDurationMins')] = (100-uso,reset)
    if set(janelas) != {300,10080}:
        raise Interrupcao('Janelas de uso desconhecidas. Confira o plano do ChatGPT.')
    curto, r1 = janelas[300]
    semana, r2 = janelas[10080]
    piso = INICIO_REAL if inicio else PISO_SEMANA
    paradas = []
    if semana < piso:
        paradas.append((r2, f'{semana:g}% disponíveis na semana, mínimo de {piso}%'))
    if curto <= 0:
        paradas.append((r1, 'cota de 5 horas esgotada'))
    if paradas:
        quando = datetime.fromtimestamp(max(t for t,_ in paradas),timezone(timedelta(hours=-3)))
        raise Interrupcao('. '.join(msg for _,msg in paradas) +
                          quando.strftime('. Retome após %d/%m/%Y às %H:%M:%S (Brasília).'))
    if dados.get('rateLimitReachedType') or dados.get('spendControlReached'):
        raise Interrupcao('O plano informou um limite ativo. Confira a renovação no ChatGPT.')
    return dict(semanal=semana, curta=curto, renova_semana=r2, renova_curta=r1)


def consultar(*, inicio=True):
    """O único tráfego desta verificação é o do cliente oficial de conta."""
    import selectors
    from time import monotonic
    cli = executavel()
    with TemporaryDirectory(prefix='nico-cota-') as pasta:
        p = sp.Popen([cli,'-c','forced_login_method="chatgpt"','app-server'],
                      env=ambiente(), cwd=pasta, stdin=sp.PIPE, stdout=sp.PIPE,
                      stderr=sp.DEVNULL, start_new_session=True, bufsize=0)
        fim = monotonic()+30
        espera = selectors.DefaultSelector()
        espera.register(p.stdout, selectors.EVENT_READ)
        bruto = bytearray()

        def rpc(metodo, numero=None, params=None):
            item = dict(method=metodo)
            if numero is not None:
                item['id'] = numero
            if params is not None:
                item['params'] = params
            p.stdin.write(json.dumps(item).encode()+b'\n')
            if numero is None:
                return
            while monotonic() < fim:
                if b'\n' not in bruto:
                    if not espera.select(max(0,fim-monotonic())):
                        break
                    bloco = os.read(p.stdout.fileno(),65536)
                    if not bloco or len(bruto)>2_000_000:
                        break
                    bruto.extend(bloco)
                    continue
                linha,_,resto = bruto.partition(b'\n')
                bruto[:] = resto
                resp = json.loads(linha)
                if resp.get('id') == numero and 'method' not in resp:
                    return resp.get('result') or {}
            raise Interrupcao('Consulta de cota sem resposta. Tente novamente mais tarde.')

        try:
            rpc('initialize',1,{'clientInfo':{'name':'estudio_nico','title':'Estúdio Nico','version':'2'}})
            rpc('initialized')
            conta = rpc('account/read',2,{'refreshToken':False}).get('account') or {}
            if conta.get('type')!='chatgpt' or conta.get('planType')!='plus':
                raise Interrupcao('O Nico exige login pelo ChatGPT Plus no Ubuntu. Confira codex login status.')
            saldo = rpc('account/rateLimits/read',3,{})
            limites = (saldo.get('rateLimitsByLimitId') or {}).get('codex') or saldo.get('rateLimits')
            return avaliar(limites,inicio=inicio)
        except (OSError, AttributeError, TypeError, json.JSONDecodeError) as exc:
            raise Interrupcao('Consulta ao Codex indisponível. Nenhuma geração iniciada.') from exc
        finally:
            espera.close()
            p.stdin.close()
            finalizar(p)
            p.stdout.close()
