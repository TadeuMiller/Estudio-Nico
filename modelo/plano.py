"""Leitor v1 de planos locais. O mesmo estado alimenta a vista geral e os detalhes."""
import json
import re
from pathlib import Path
from . import palco as p
from .tempo import FPS
from .leitura import Plano, conferir, exigir
from .movimento import Percurso, Trilha, numero, valor, vincular
from .pecas import ID, ler_arte


def sem_repetidos(pares):
    dados = dict(pares)
    exigir(len(dados) == len(pares), 'Chave JSON repetida')
    return dados


def campos(dic, obrigatorios, opcionais=''):
    req, opt = set(obrigatorios.split()), set(opcionais.split())
    exigir(isinstance(dic, dict), 'Esperado objeto JSON')
    exigir(req <= dic.keys(), f'Faltam campos {req - dic.keys()}')
    exigir(dic.keys() <= req | opt, f'Campos desconhecidos {dic.keys() - req - opt}')


def id_unico(nome, usados):
    exigir(re.fullmatch(ID,nome) and nome not in usados, f'Identificador inválido ou repetido {nome}')
    usados.add(nome)


def leitura(d):
    falas, grupos, ids = [], [], set()
    for cena in d['cenas']:
        campos(cena, 'id objetivo texto cartoes')
        id_unico(cena['id'], ids)
        exigir(cena['objetivo'].strip(), 'Cena sem objetivo')
        falas.append(cena['texto'])
        grupo = []
        for c in cena['cartoes']:
            campos(c, 'texto quadros destaque rosto alvo')
            exigir(type(c['quadros']) is int and c['quadros'] > 0, 'Duração em quadros inteiros')
            grupo.append((c['texto'], c['quadros']/FPS, c['destaque'], c['rosto'], c['alvo']))
        grupos.append(grupo)
    ritmo = d.get('ritmo','leitura')
    exigir(ritmo in ('leitura','referencia'), 'Ritmo desconhecido')
    return Plano(falas, grupos, d['alvos'], d['familia'], limite_cps=10 if ritmo=='referencia' else 9)


class Leitor:
    def __init__(self, arquivo):
        arquivo = Path(arquivo).resolve()
        d = json.loads(arquivo.read_text('utf-8-sig'), object_pairs_hook=sem_repetidos)
        campos(d, 'versao titulo familia arte cenas alvos trilhas relacoes grupos vista conferencias',
               'ritmo janela nota')
        exigir(d['versao'] == 1, 'Versão do plano incompatível')
        self.plano = leitura(d)
        self.cenas = range(1, len(self.plano.falas)+1)
        self.ids, self.svg = ler_arte(arquivo.parent, d['arte'])
        self.trilhas = {}
        nomes = {'tempo'}
        for nome, dados in d['trilhas'].items():
            id_unico(nome, nomes)
            trilha = Trilha(dados)
            exigir(trilha.tempos[-1] <= self.plano.total/FPS, f'Trilha além do final {nome}')
            self.trilhas[nome] = trilha
        self.relacoes = d['relacoes']
        for rel in self.relacoes:
            id_unico(rel['id'], nomes)
        self.regras = d['conferencias']
        for regra in self.regras:
            campos(regra,'nome soma limites','quadros')
            a,b = regra.get('quadros',(0,self.plano.total))
            exigir(type(a) is type(b) is int and 0 <= a < b <= self.plano.total,
                   'Intervalo de conferência inválido')
            lo,hi = regra['limites']
            exigir(regra['soma'] and numero(lo) <= numero(hi),'Limites inválidos')
        self.grupos, self.caminhos = {}, {}
        for grupo in d['grupos']:
            campos(grupo, 'id camadas')
            nome = grupo['id']
            exigir(re.fullmatch(ID,nome) and nome not in self.grupos and grupo['camadas'],
                   f'Grupo inválido, repetido ou vazio {nome}')
            for item in grupo['camadas']:
                self._preparar(item)
            self.grupos[nome] = grupo['camadas']
        self.vista, self.janela = d['vista'], d.get('janela')
        exigir(self.vista in self.grupos, 'Vista principal inexistente')
        if self.janela is not None:
            campos(self.janela,'a b mistura','escala')
            exigir(all(self.janela[k] in self.grupos for k in ('a','b')), 'Detalhe inexistente')
            exigir(0 < numero(self.janela.get('escala',1)) <= 1.2, 'Escala da janela inválida')

    def _preparar(self, item):
        tipos = set(item) & {'arte','grupo','rotulo'}
        exigir(len(tipos) == 1, 'Indique uma arte, grupo ou rótulo por camada')
        tipo = tipos.pop()
        extras = {'arte':'percurso', 'grupo':'', 'rotulo':'tamanho cor ligacao'}[tipo]
        campos(item, tipo, 'x y giro escala alfa recorte '+extras)
        if tipo == 'arte':
            exigir(self.ids.get(item[tipo]) == 'g', f"Peça ausente {item[tipo]}")
        if tipo == 'grupo':
            exigir(item[tipo] in self.grupos, f"Grupo ausente ou fora de ordem {item[tipo]}")
        if tipo == 'rotulo':
            exigir(isinstance(item[tipo],str) and item[tipo].strip(), 'Rótulo vazio')
            exigir(re.fullmatch('#[a-fA-F0-9]{6}',item.get('cor',p.N)),'Cor de rótulo inválida')
            exigir(1 <= numero(item.get('tamanho',48)) <= 180, 'Tamanho de rótulo inválido')
        if 'recorte' in item:
            exigir(self.ids.get(item['recorte']) == 'clipPath', 'Recorte inexistente')
        if 'percurso' in item:
            mov = item['percurso']
            campos(mov,'pontos fase passo','orientar crescer tamanho')
            self.caminhos[id(item)] = Percurso(mov['pontos'])

    def estado(self, n):
        t = n/FPS
        estado = {'tempo':t}
        for nome, trilha in self.trilhas.items():
            estado[nome] = numero(trilha.ler(t))
        for rel in self.relacoes:
            vincular(estado, rel)
        return estado

    def conferir(self, inst):
        estado = self.estado(inst.quadro)
        for r in self.regras:
            a,b = r.get('quadros',(0,self.plano.total))
            if a <= inst.quadro < b:
                v = sum(valor(c,estado) for c in r['soma'])
                lo,hi = r['limites']
                exigir(lo-1e-8 <= v <= hi+1e-8, f"Quadro {inst.quadro}, {r['nome']} ({v:g})")

    @staticmethod
    def _usar(nome):
        p.put(f'<use xlink:href="#grupo-{nome}"/>')

    def _camada(self, item, estado):
        def ler(k, default=0):
            return valor(item.get(k,default),estado)

        x,y,g,z,a = ler('x'),ler('y'),ler('giro'),ler('escala',1),ler('alfa',1)
        exigir(0 <= a <= 1 and z > 0, 'Opacidade ou escala inválida')
        tr = f'translate({p.num(x)} {p.num(y)}) rotate({p.num(g)}) scale({p.num(z)})'
        if 'recorte' in item:
            p.group(extra=f'clip-path="url(#arte-{item["recorte"]})"')
        with p.camada(tr,a):
            if 'grupo' in item:
                self._usar(item['grupo'])
            elif 'rotulo' in item:
                if 'ligacao' in item:
                    pontos = [(valor(u,estado), valor(v,estado)) for u,v in item['ligacao']]
                    exigir(len(pontos) >= 2, 'Ligação incompleta')
                    p.leader('M'+' L'.join(f'{u} {v}' for u,v in pontos), *pontos[0])
                p.txt(0,0,item['rotulo'],item.get('tamanho',48),item.get('cor',p.N))
            else:
                uso = f'<use xlink:href="#arte-{item["arte"]}"/>'
                if 'percurso' not in item:
                    p.put(uso)
                else:
                    mov = item['percurso']
                    passo = numero(mov['passo'])
                    fase = valor(mov['fase'],estado)
                    for u,v,ang,op,q in self.caminhos[id(item)].amostras(fase,passo):
                        rot = ang if mov.get('orientar',True) else 0
                        tam = numero(mov.get('tamanho',1)) * (1+q*numero(mov.get('crescer',0)))
                        exigir(tam > 0, 'Escala do percurso inválida')
                        with p.camada(f'translate({u} {v}) rotate({rot}) scale({tam})',op):
                            p.put(uso)
        if 'recorte' in item:
            p.end()

    def desenhar(self, inst):
        estado = self.estado(inst.quadro)
        p.put('<defs>')
        p.put(self.svg)
        for nome, camadas in self.grupos.items():
            p.group('grupo-'+nome)
            for item in camadas:
                self._camada(item,estado)
            p.end()
        p.put('</defs>')
        self._usar(self.vista)
        if self.janela:
            j = self.janela
            k = valor(j['mistura'],estado)
            exigir(0 <= k <= 1, 'Transição fora da faixa')
            z = j.get('escala',1)
            with p.camada(f'translate(540 0) scale({z}) translate(-540 0)'):
                p.painel(lambda: p.transicao(lambda:self._usar(j['a']), lambda:self._usar(j['b']), k))

    def validar(self):
        resumo = conferir(self.plano)
        for n in range(self.plano.total):
            inst = self.plano.instante(n)
            self.conferir(inst)
            p.parts.clear()
            self.desenhar(inst)
        p.parts.clear()
        return resumo
