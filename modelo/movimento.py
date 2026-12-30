"""Relógio e vínculos geométricos. Unidades da prancheta, graus e segundos."""
from bisect import bisect_right
from math import atan2, cos, degrees, hypot, isfinite, radians, sin, sqrt
from .leitura import exigir
from .tempo import mix, step


def numero(v):
    exigir(type(v) in (float, int) and isfinite(v) and abs(v) <= 1e8,
           f'Número fora do intervalo permitido {v!r}')
    return v


def valor(v, estado):
    """Constante, canal ou transformação linear [canal, multiplicador, deslocamento]."""
    if isinstance(v, list):
        nome, fator, delta = v
        exigir(isinstance(nome, str), 'Canal inválido')
        return numero(valor(nome, estado) * numero(fator) + numero(delta))
    if isinstance(v, str):
        exigir(v in estado, f'Canal desconhecido ou fora de ordem {v}')
        return estado[v]
    return numero(v)


class Trilha:
    def __init__(self, dados):
        self.modo = dados.get('curva', 'suave')
        exigir(self.modo in ('suave', 'linear', 'degrau', 'tangentes') and
               dados.keys() <= {'curva', 'chaves'}, 'Trilha inválida')
        self.chaves = dados['chaves']
        self.tempos = []
        for k in self.chaves:
            exigir(len(k) == (3 if self.modo == 'tangentes' else 2), 'Chave incompleta')
            for v in k:
                numero(v)
            exigir(not self.tempos or k[0] > self.tempos[-1], 'Tempos repetidos ou invertidos')
            self.tempos.append(k[0])
        exigir(self.tempos and self.tempos[0] == 0, 'Falta a chave inicial no instante zero')

    def ler(self, t):
        i = bisect_right(self.tempos, t) - 1
        a = self.chaves[i]
        if i == len(self.chaves) - 1 or self.modo == 'degrau':
            return a[1]
        b = self.chaves[i+1]
        dt = b[0] - a[0]
        u = (t - a[0]) / dt
        if self.modo == 'tangentes':
            # Hermite cúbica, com velocidades em unidades por segundo.
            return (mix(a[1], b[1], u*u*(3-2*u)) +
                    dt*u*(1-u)*((1-u)*a[2] - u*b[2]))
        return mix(a[1], b[1], step(0, 1, u) if self.modo == 'suave' else u)


def vincular(estado, rel):
    nome = rel['id']
    if rel['tipo'] == 'orbita':
        exigir(set(rel) == {'tipo','id','centro','raio','angulo'}, 'Campos da órbita')
        x, y = (valor(v, estado) for v in rel['centro'])
        a = radians(valor(rel['angulo'], estado))
        r = numero(rel['raio'])
        exigir(r > 0, 'Raio inválido')
        x, y = x + r*cos(a), y + r*sin(a)
    elif rel['tipo'] == 'guia':
        exigir(set(rel) == {'tipo','id','ponto','y','distancia','lado'}, 'Campos da guia')
        px, py = (valor(rel['ponto']+s, estado) for s in ('.x','.y'))
        y, d, lado = numero(rel['y']), numero(rel['distancia']), numero(rel['lado'])
        exigir(d > 0 and abs(py-y) <= d and lado in (-1, 1), f'Guia inalcançável {nome}')
        x = px + lado * sqrt(d*d - (py-y)**2)
        ang = atan2(py-y, px-x)
        exigir(hypot(x + d*cos(ang) - px, y + d*sin(ang) - py) < 1e-6,
               f'Extremidades desconectadas {nome}')
        estado[nome+'.angulo'] = degrees(ang)
    else:
        raise ValueError(f"Relação desconhecida {rel['tipo']}")
    estado[nome+'.x'], estado[nome+'.y'] = numero(x), numero(y)


class Percurso:
    """Percorre linhas, curvas quadráticas e cúbicas por distância acumulada."""
    def __init__(self, comandos):
        self.pontos = [tuple(map(numero, comandos[0]))]
        self.distancias = [0.]
        exigir(len(self.pontos[0]) == 2, 'Início do percurso inválido')
        for c in comandos[1:]:
            exigir(len(c) in (2,4,6), 'Segmento de percurso inválido')
            pontos = [self.pontos[-1]] + list(zip(map(numero,c[::2]), map(numero,c[1::2])))
            n = 1 if len(c) == 2 else 24
            for i in range(1, n+1):
                pontos_aux = pontos
                while len(pontos_aux) > 1:
                    pontos_aux = [(mix(x,X,i/n),mix(y,Y,i/n))
                                  for (x,y),(X,Y) in zip(pontos_aux,pontos_aux[1:])]
                x,y = pontos_aux[0]
                a,b = self.pontos[-1]
                d = hypot(x-a, y-b)
                if d:
                    self.distancias.append(self.distancias[-1]+d)
                    self.pontos.append((x,y))
        exigir(self.distancias[-1] > 0, 'Percurso vazio')

    def amostras(self, fase, passo):
        total = self.distancias[-1]
        exigir(passo > 0 and total / passo < 256, 'Espaçamento inválido')
        f = fase % passo
        while f < total:
            j = bisect_right(self.distancias, f)
            a,b = self.distancias[j-1:j+1]
            (x,y),(X,Y) = self.pontos[j-1:j+1]
            q = (f-a)/(b-a)
            yield (mix(x,X,q), mix(y,Y,q), degrees(atan2(Y-y,X-x)),
                   step(0,17,min(f,total-f)), f/total)
            f += passo
