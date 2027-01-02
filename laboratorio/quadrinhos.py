"""Elementos de tela cheia para ensaios locais. Coordenadas lógicas de 720 × 1280.

Adapta as rotinas burst, sign e subtitles do primeiro Nico e a curva volta
do Estúdio. O leitor oficial não importa este módulo.
"""
from functools import lru_cache
from math import cos, pi, sin
import skia as sk

from modelo import desenho as d
from modelo.fala_visual import articular
from modelo.tempo import u


def pulo(p, excesso=1.9):
    q = u(p) - 1
    return 1 + (excesso + 1) * q**3 + excesso * q**2


def raios(t, azul=False):
    c = d.c
    c.clear(0xFF63D8ED if azul else 0xFFFFBF33)
    d.at(360, 560, 1, t * 7)
    for k in range(21):
        c.rotate(360 / 21)
        d.path([(0, 0), (1100, 0), (1100, 155)], '89e6f1' if azul else 'ffda58', 0)
        d.path([(380 + 80 * sin(10 * t + k), -6), (1100, -32), (1100, 6)],
               '2da4be' if azul else 'ef8c2c', 0)
    c.restore()
    cor = 0x55134a6a if azul else 0x55241934
    luz = sk.GradientShader.MakeRadial((360, 560), 760, [0x00000000, cor])
    c.drawPaint(sk.Paint(Shader=luz))


def brilho(x, y, tamanho, cor=d.cream):
    d.path([(x + cos(i*pi/4) * tamanho * (.27 if i % 2 else 1),
             y + sin(i*pi/4) * tamanho * (.27 if i % 2 else 1))
            for i in range(8)], cor, max(1, tamanho * .11))


@lru_cache(maxsize=60)
def fonte(tamanho):
    f = sk.Font(d.face, tamanho)
    f.setEmbolden(True)
    f.setSubpixel(True)
    return f


def placa(x, y, texto, idade, tamanho=42, angulo=-4, cor=d.gold):
    if idade <= 0:
        return
    f = fonte(tamanho)
    largura = f.measureText(texto)
    w, h = largura + 54, tamanho * 1.6
    d.at(x, y, pulo(idade/.30, 1.3), angulo + 1.7*sin(idade*4))
    d.rect(5-w/2, 7-h/2, w, h, d.ink, 13, 4)
    d.rect(-w/2, -h/2, w, h, cor, 13, 5)
    d.line(-w/2+13, -h/2+7, w/2-13, -h/2+7, 'fff5bd', 3)
    d.c.drawString(texto, -largura/2, tamanho*.35, f, d.paint(d.ink))
    d.c.restore()


def simbolo(x, y, texto, idade, tamanho=102, angulo=8):
    if idade <= 0:
        return
    f = fonte(tamanho)
    d.at(x, y + 5*sin(5*idade), pulo(idade/.32), angulo + 5*sin(4*idade))
    xx = -f.measureText(texto)/2
    for dx, dy, cor, borda in [(3, 5, d.ink, 10), (0, 0, d.ink, 9), (0, 0, d.gold, 0)]:
        d.c.drawString(texto, xx+dx, tamanho*.34+dy, f, d.paint(cor, borda))
    d.c.restore()


class Fala:
    """Um relógio comum para a boca e os grupos de palavras do ensaio."""
    def __init__(self, texto, destaque, quadros):
        self.duracao = quadros
        self.palavras = texto.upper().split()
        self.acento = self.palavras.index(destaque.upper())
        self.voz = articular(texto, 120)
        self.tempo = min(quadros - 5, round(self.voz.fim * 1.28))
        self.f = fonte(59)
        self.larguras = [self.f.measureText(p) for p in self.palavras]
        self.espaco = self.f.measureText(' ')
        self.total = sum(self.larguras) + self.espaco * (len(self.palavras) - 1)

    def boca(self, n):
        return self.voz.boca(n * self.voz.fim / self.tempo)

    def legenda(self, n, x=300, y=780):
        # A largura inclui o crescimento, a borda e a sombra.
        escala = min(1, 392/self.total) * (.90 + .10*pulo(n/5, 2))
        d.at(x, y, escala)
        esquerda = -self.total/2
        for i, (palavra, largura) in enumerate(zip(self.palavras, self.larguras)):
            cor = d.gold if i == self.acento else d.white
            for dy, tinta, borda in [(6, d.ink, 11), (0, d.ink, 11), (0, cor, 0)]:
                d.c.drawString(palavra, esquerda, 19+dy, self.f, d.paint(tinta, borda))
            esquerda += largura + self.espaco
        d.c.restore()
