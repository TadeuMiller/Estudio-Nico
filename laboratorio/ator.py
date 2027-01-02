"""Ensaio com os pivôs do Nico original, o rosto do v2 e objetos presos à mão."""
from math import sin, cos, radians
from modelo import desenho as d
from modelo.gestos import cabeca
from modelo.rosto import Estado, ROSTOS, misturar
from modelo.tempo import step


def expressao(t, boca, antes, depois, virada, piscadas=(), acento=0):
    troca = step(virada-.16, virada+.12, t)
    face = misturar(ROSTOS[antes], ROSTOS[depois], troca)
    piscar = max((1-step(.018, .10, abs(t-instante)) for instante in piscadas), default=0)
    return Estado(face, piscar, acento, antes if troca < .5 else depois, boca)


def perna(lado, passo, fase):
    # No apoio o sapato recua em relação ao corpo. No retorno ele se levanta.
    curso = 42*lado*passo*sin(fase)
    altura = 22*passo*max(0, lado*cos(fase))
    x = lado*41
    joelho = x + curso*.55 - altura*.6
    tornozelo = x + lado*12 + curso
    y = 343-altura
    for cor, largura in [(d.ink, 52), ('3d4677', 42)]:
        d.line(x, 240, joelho, 288-altura*.3, cor, largura)
        d.line(joelho, 288-altura*.3, tornozelo, y, cor, largura)
    d.at(tornozelo, y, 1, lado*passo*10*sin(fase))
    d.rect(-29, -23, 60, 20, d.cream, 5)
    d.rect(-32 if lado < 0 else -21, -10, 63, 38, d.teal, 18)
    d.oval(24*lado, 13, 28, 19, d.cream)
    d.rect(-53 if lado < 0 else -34, 20, 87, 12, d.white, 5)
    d.c.restore()


def braco(lado, pose):
    angulo, dobra, dedo = pose
    d.at(lado*67, 127)
    d.c.scale(lado, 1)
    d.c.rotate(angulo)
    d.line(0, 0, 74, 0, d.ink, 57)
    d.line(0, 0, 74, 0, d.skin, 46)
    d.rect(-18, -34, 71, 68, d.ROUPAS['casual'][0], 26)
    d.c.translate(74, 0)
    d.c.rotate(dobra)
    d.line(0, 0, 64, 0, d.ink, 48)
    d.line(0, 0, 64, 0, d.skin, 37)
    if dedo > 0:
        d.line(67, -6, 76+35*dedo, -7, d.ink, 29)
        d.line(67, -6, 76+35*dedo, -7, d.skin, 19)
    d.oval(66, 0, 28, 28, d.skin)
    d.arc(52, -18, 77, -36, 79, -9, 4)
    d.arc(82, 3, 69, 4, 72, 14, 3)
    d.c.restore()


def mao(lado, pose):
    a, b, _ = pose
    u, v = radians(a), radians(a+b)
    return lado*(67 + 74*cos(u) + 66*cos(v)), 127 + 74*sin(u) + 66*sin(v)


def segurar(x, y):
    d.rect(x-23, y-22, 48, 47, d.skin, 17, 5)
    for dx in (-8, 6):
        d.arc(x+dx, y+18, x+dx+3, y+13, x+dx+2, y+8, 3)
    d.oval(x+17, y-12, 11, 14, d.skin, 4)


def nico(x, y, z, estado, tempo, olhar, bracos, *, giro=0, passo=0, fase=0,
         acessorio=None, atras=None):
    """Os objetos recebem a posição da mão antes da escala e da rotação do ator."""
    tecido, faixa, _ = d.ROUPAS['casual']
    y += z*(3*sin(tempo*5) - 6*passo*abs(sin(fase)))
    d.at(x, y, z, giro)
    maos = {lado: mao(lado, pose) for lado, pose in zip((-1, 1), bracos)}
    if atras:
        atras(maos)
    for lado in (-1, 1):
        perna(lado, passo, fase)
    d.rect(-83, 85, 166, 183, tecido, 49)
    d.rect(-78, 231, 156, 31, faixa, 12)
    for lado, pose in zip((-1, 1), bracos):
        braco(lado, pose)
    d.line(-54, 96, 64, 242, d.ink, 29)
    d.line(-54, 96, 64, 242, '654066', 18)
    d.rect(14, 190, 77, 67, d.dark, 15)
    d.rect(14, 190, 77, 32, d.teal, 10)
    d.bolt(52, 218, .65)
    cabeca(estado, tempo, olhar)
    if acessorio:
        acessorio(maos)
    d.c.restore()
