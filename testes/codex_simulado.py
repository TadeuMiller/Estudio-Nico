"""Duplo de teste injetado pelo teste. O comando normal não seleciona este provedor."""
from copy import deepcopy
from modelo.cota import avaliar, Interrupcao


def saldo(semanal=76,curta=65):
    return dict(planType='plus',credits=dict(balance='0',hasCredits=False,unlimited=False),
                primary=dict(usedPercent=100-curta,windowDurationMins=300,resetsAt=2000000000),
                secondary=dict(usedPercent=100-semanal,windowDurationMins=10080,resetsAt=2000090000))


class Simulado:
    def __init__(self, respostas, falhas=None, semana=76):
        self.respostas = respostas
        self.falhas = {k:list(v) for k,v in (falhas or {}).items()}
        self.semana = semana
        self.chamadas = []
        self.imagens = []

    def cota(self, inicio=True):
        return avaliar(saldo(self.semana),inicio=inicio)

    def pedir(self, fase, instrucao, imagens=(), **opcoes):
        self.chamadas.append(fase)
        self.imagens.append(tuple(imagens))
        falhas = self.falhas.get(fase)
        if falhas:
            modo = falhas.pop(0)
            if modo == 'limite':
                self.semana = 14
                self.cota(False)
            if modo == 'tempo':
                raise Interrupcao('Tempo máximo da fase atingido.')
            if modo == 'incompleto':
                return {}
            if modo == 'errado':
                return {'cenas':'erro','resultado':'pronto'}
            if isinstance(modo,dict):
                return deepcopy(modo)
        r = self.respostas[fase]
        return r(instrucao) if callable(r) else deepcopy(r)
