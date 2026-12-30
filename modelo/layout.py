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

# V2. Margens da simulação documentadas em Redes_v2.md.
ESQUERDA, TOPO, DIREITA, DEGRAU, BOTOES, BASE = 120, 288, 888, 840, 780, 1248
# A prancheta inclui a continuação superior dos contornos. Ação e
# informação devem permanecer no núcleo protegido (abaixo de TOPO).
PALCO = (ESQUERDA, 60, DIREITA-ESQUERDA, round(.45*HEIGHT), 1)
APRESENTADOR = (232, 1142, .85)
CENTRO_BALAO = (574, 1084)
RAIOS_BALAO = (193, 135)
RECORTE_BALAO = (402, 972, 340, 228)
LARGURA_MIN = .85
ALTURA_MIN = .40

def seguro(x,y,x2,y2):
    return (ESQUERDA <= x <= x2 <= (DIREITA if y2<=DEGRAU else BOTOES)
            and TOPO <= y <= y2 <= BASE)
