"""Nico na edição de leitura. Mesmo boneco, com braços articulados e boca guiada pelo cartão."""
from . import desenho as d
from .desenho import at, rect, oval, arc, ink, skin, cream, teal, dark, white, hair, gold, bolt, line
from math import sin, cos

def apresentar(x,y,z,estado,t,olhar,bracos):
    c=d.c
    tecido,faixa,bone=d.ROUPAS["casual"]
    at(x, y + 3 * sin(5 * t) * z, z)
    for side in [-1, 1]:
        at(side * 41, 226, 1, side * 6)
        rect(-24, 0, 48, 121, "3d4677", 16)
        rect(-29, 92, 60, 19, cream, 4)
        rect(-32 if side < 0 else -21, 106, 63, 38, teal, 18)
        oval(24 * side, 129, 28, 19, cream)
        rect(-53 if side < 0 else -34, 136, 87, 12, white, 5)
        c.restore()
    rect(-83, 85, 166, 183, tecido, 49)
    rect(-78, 231, 156, 31, faixa, 12)
    for side in [-1, 1]:
        at(side * 67, 127)
        angle, dobra, dedo = bracos[side>0]
        # A mão continua visível durante a pergunta e o aceno.
        c.scale(.88 if side < 0 else .82,1)
        if side < 0:
            c.scale(-1, 1)
        c.rotate(angle)
        line(0, 0, 64, 0, ink, 57)
        line(0, 0, 64, 0, skin, 46)
        rect(-18, -34, 71, 68, tecido, 26)
        c.translate(64, 0)
        c.rotate(dobra)
        line(0, 0, 57, 0, ink, 48)
        line(0, 0, 57, 0, skin, 37)
        if dedo > 0.01:
            line(67, -6, 76+35*dedo, -7, ink, 29)
            line(67, -6, 76+35*dedo, -7, skin, 19)
        oval(66, 0, 28, 28, skin)
        arc(52, -18, 77, -36, 79, -9, 4)
        arc(82, 3, 69, 4, 72, 14, 3)
        c.restore()
    line(-54, 96, 64, 242, ink, 29)
    line(-54, 96, 64, 242, "654066", 18)
    rect(14, 190, 77, 67, dark, 15)
    rect(14, 190, 77, 32, teal, 10)
    bolt(52, 218, 0.65)
    cabeca(estado,t,olhar)
    c.restore()


def cabeca(estado,t,olhar):
    """Mesma geometria na animação e na conferência de pixels do rosto e do boné."""
    c=d.c
    _,faixa,bone=d.ROUPAS["casual"]
    tilt=estado.face[5]
    acento=estado.gesto
    at(0,acento,1,tilt+1.5*sin(3*t)+acento*.45)
    oval(0, -4, 118, 111, hair)
    for side in [-1, 1]:
        oval(102 * side, 20, 21, 28, skin)
        oval(105 * side, 23, 9, 12, "9f4739", 0)
    rect(-99, -83, 198, 183, skin, 78)
    for i in range(7):
        oval(-90 + i * 29, -64 + 11 * cos(i), 25, 24, hair, 4)
    at(0,-82,1,-7)
    rect(-101,-66,202,89,bone,43)
    arc(-33,-63,-65,-33,-60,5,4,faixa)
    oval(4,-66,16,7,gold,4)
    oval(49,10,88,14,faixa,5)
    bolt(15,-27,1)
    c.restore()
    from .rosto import desenhar
    desenhar(estado,t,olhar)
    c.restore()
