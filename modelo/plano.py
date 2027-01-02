"""Leitor v1 e v2 de planos locais. O mesmo estado alimenta a vista geral e os detalhes."""
import json
from xml.etree import ElementTree as ET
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
    p=Plano(falas, grupos, d['alvos'], d['familia'], limite_cps=10 if ritmo=='referencia' else 9, versao=d['versao'])
    p.realce_pausa=d.get('realce_pausa',False)
    exigir(type(p.realce_pausa) is bool,'Realce de pausa inválido')
    return p


class Leitor:
    def __init__(self, arquivo):
        arquivo = Path(arquivo).resolve()
        d = json.loads(arquivo.read_text('utf-8-sig'), object_pairs_hook=sem_repetidos)
        campos(d, 'versao titulo familia arte cenas alvos trilhas relacoes grupos vista conferencias',
               'ritmo nota '+('paisagem sons realce_pausa enquadrar' if d.get('versao')==2 else 'janela'))
        exigir(type(d['versao']) is int and d['versao'] in (1,2), 'Versão do plano incompatível')
        self.plano = leitura(d)
        if self.plano.versao==2:
            from .efeitos import programar
            self.plano.sons = programar(self.plano,d.get('sons',[]))
        self.cenas = range(1, len(self.plano.falas)+1)
        self.ids, self.svg = ler_arte(arquivo.parent, d['arte'])
        # Índice de desenhos para medir somente os elementos usados no quadro.
        self.fragmentos = {}
        self.originais = {}
        if self.plano.versao==2:
            for no in ET.fromstring('<defs>'+self.svg+'</defs>'):
                nome=no.attrib['id'][5:]
                self.originais[nome]=ET.tostring(no,encoding='unicode')
                if no.tag=='text':continue
                for pai in no.iter():
                    for texto in pai.findall('text'):pai.remove(texto)
                self.fragmentos[nome]=ET.tostring(no,encoding='unicode')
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
        self.projecoes={}
        for grupo in d['grupos']:
            campos(grupo, 'id camadas')
            nome = grupo['id']
            exigir(re.fullmatch(ID,nome) and nome not in self.grupos and grupo['camadas'],
                   f'Grupo inválido, repetido ou vazio {nome}')
            for item in grupo['camadas']:
                self._preparar(item)
            if self.plano.versao==2:
                from .optica import vinculos
                self.projecoes.update(vinculos(grupo['camadas']))
            self.grupos[nome] = grupo['camadas']
        self.vista, self.janela = d['vista'], d.get('janela')
        exigir(self.vista in self.grupos, 'Vista principal inexistente')
        self.paisagem = d.get('paisagem')
        if self.paisagem is not None:
            exigir(self.paisagem in self.grupos,'Paisagem inexistente')
        if self.janela is not None:
            campos(self.janela,'a b mistura','escala')
            exigir(all(self.janela[k] in self.grupos for k in ('a','b')), 'Detalhe inexistente')
            exigir(0 < numero(self.janela.get('escala',1)) <= 1.2, 'Escala da janela inválida')

        # O compilador anterior já usava um grupo numerado por cartão.
        principal=self.grupos[self.vista]
        legado=(self.plano.versao==2 and self.plano.realce_pausa and
                [c.get('grupo') for c in principal]==['quadro'+str(i+1) for i in range(len(self.plano.cartoes))])
        auto=d.get('enquadrar',legado)
        exigir(type(auto) is bool,'Enquadramento inválido')
        if auto:
            from .enquadramento import ajustar
            ajustar(self)

    def _preparar(self, item):
        if 'projecao' in item:
            from .optica import mapear
            exigir(self.plano.versao==2,'Projeção requer o leitor v2')
            campos(item,'projecao')
            mapear(item['projecao'],lambda v:v)
            return
        tipos = set(item) & {'arte','grupo','rotulo'}
        exigir(len(tipos) == 1, 'Indique uma arte, grupo ou rótulo por camada')
        tipo = tipos.pop()
        extras = {'arte':'percurso', 'grupo':'', 'rotulo':'tamanho cor ligacao'}[tipo]
        if self.plano.versao==2:
            extras+=' papel'
            if tipo=='arte':extras+=' ancora'
            exigir(item.get('papel','assunto') in ('assunto','instrumento','apoio','rotulo'),
                   'Papel visual inválido')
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
        if 'projecao' in item:
            from .optica import desenhar
            desenhar(item['projecao'],estado)
            return
        def ler(k, default=0):
            return valor(item.get(k,default),estado)

        x,y,g,z,a = ler('x'),ler('y'),ler('giro'),ler('escala',1),ler('alfa',1)
        if 'ancora' in item:
            from .optica import posicao
            u,v=posicao(self.projecoes[id(item)],item['ancora'],estado)
            x,y=x+u,y+v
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

    def mascara(self,inst,papeis):
        """Renderiza só o assunto e/ou o instrumento, com os recortes do plano."""
        from .layout import PALCO
        from .producao import rasterizar
        from .tempo import W,HEIGHT
        import numpy as np
        estado=self.estado(inst.quadro)
        usados,grupos=set(),{}
        def visitar(nome):
            if nome in grupos:return
            itens=[]
            for item in self.grupos[nome]:
                if valor(item.get('alfa',1),estado)<=0:continue
                if 'rotulo' in item or item.get('papel','assunto') not in papeis:continue
                if 'grupo' in item:visitar(item['grupo'])
                if 'arte' in item:usados.add(item['arte'])
                if 'recorte' in item:usados.add(item['recorte'])
                itens.append(item)
            grupos[nome]=itens
        visitar(self.vista)
        _,_,w,h,_=PALCO
        p.parts.clear()
        p.put(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" stroke-linejoin="round" stroke-linecap="round"><defs>')
        for nome,trecho in self.fragmentos.items():
            if nome in usados or self.ids[nome]=='linearGradient':
                p.put(trecho)
        for nome,itens in grupos.items():
            p.group('grupo-'+nome)
            for item in itens:self._camada(item,estado)
            p.end()
        p.put('</defs>')
        self._usar(self.vista)
        p.put('</svg>')
        pixels=rasterizar(''.join(p.parts).encode('utf8'))
        p.parts.clear()
        return np.frombuffer(pixels,np.uint8).reshape(HEIGHT,W,4)[:h,:w,3].copy()

    def conferir_tamanho(self):
        from .tamanho import conferir_cenas
        return conferir_cenas(self)

    def _visiveis(self,estado):
        """Só envia ao rasterizador os grupos e vetores visíveis neste quadro."""
        grupos={}
        artes=set()
        def incluir(nome):
            if nome in grupos:return
            visiveis=[]
            for item in self.grupos[nome]:
                if valor(item.get('alfa',1),estado)==0:continue
                if 'grupo' in item:incluir(item['grupo'])
                if 'arte' in item:artes.add(item['arte'])
                if 'recorte' in item:artes.add(item['recorte'])
                visiveis.append(item)
            grupos[nome]=visiveis
        if self.paisagem:incluir(self.paisagem)
        incluir(self.vista)
        return grupos,''.join(t for nome,t in self.originais.items()
                              if nome in artes or self.ids[nome]=='linearGradient')

    def desenhar(self, inst, *, completo=False):
        estado = self.estado(inst.quadro)
        grupos,svg=self.grupos,self.svg
        if self.plano.versao==2 and not completo:
            grupos,svg=self._visiveis(estado)
        p.put('<defs>')
        p.put(svg)
        for nome, camadas in grupos.items():
            p.group('grupo-'+nome)
            for item in camadas:
                self._camada(item,estado)
            p.end()
        p.put('</defs>')
        if self.plano.versao==2:
            from .layout import PALCO
            if self.paisagem:
                self._usar(self.paisagem)
            x,y,w,h,z=PALCO
            p.put(f'<defs><clipPath id="principal"><rect width="{w}" height="{h}"/></clipPath></defs>')
            with p.camada(f'translate({x} {y}) scale({z})',extra='clip-path="url(#principal)"'):
                self._usar(self.vista)
            return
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
            self.desenhar(inst,completo=True)
        p.parts.clear()
        if self.plano.versao==2:
            from .redes import limites
            limites(self.plano)
            resumo['cartoes_medidos']=len(self.conferir_tamanho())
        return resumo
