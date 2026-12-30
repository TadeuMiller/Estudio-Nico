"""Coordenadas únicas para a prévia, o vídeo e os testes do modelo vertical."""
from .tempo import W, HEIGHT, FIM_DA_CENA

# Preserva o sistema lógico de 1080 x 1460 dos desenhos existentes.
ESCALA_CENA = .81
ORIGEM_X = (W-W*ESCALA_CENA)/2
ORIGEM_Y = 16
BASE_CENA = ORIGEM_Y+FIM_DA_CENA*ESCALA_CENA
NICO_X, NICO_Y, NICO_Z = 183, 1419, 1.105
OMBRO_X, OMBRO_Y = NICO_X+67*NICO_Z, NICO_Y+127*NICO_Z
CAIXA = (436, 1398, 624, 386)
LARGURA_TEXTO = CAIXA[2]-42
RECORTE = (CAIXA[0]+12, CAIXA[1]+18, CAIXA[2]-24, CAIXA[3]-38)
def mundo(x,y):
    return ORIGEM_X+x*ESCALA_CENA, ORIGEM_Y+y*ESCALA_CENA
