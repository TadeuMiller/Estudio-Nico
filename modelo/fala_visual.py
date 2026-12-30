"""Gera poses de boca pelo texto em português. Não sintetiza nem lê áudio."""
import re
import unicodedata
from bisect import bisect_right
from dataclasses import dataclass
from math import cos, pi
from .rosto import SORRISO, misturar
from .tempo import FPS

# Meia largura, abertura, dentes, língua, elevação dos cantos do sorriso.
VOGAIS = {
    'a': (24, 29, .92, .92, 5),
    'e': (25, 18, 1, .45, 6),
    'i': (26, 12, 1, .21, 6),
    'o': (15, 25, .20, .54, 1),
    'u': (11, 17, 0, .19, 0),
}
JUNTOS = (18, 0, 0, 0, 3)
DENTES = (20, 8, 1, 0, 4)
ENTREABERTA = (19, 7, .26, .1, 4)
PAUSA_MINIMA = round(.60 * FPS)
DIGITOS = ('zero','um','dois','três','quatro','cinco','seis','sete','oito','nove')
NUCLEO = re.compile(r'ão|ãe|õe|[aeoáéóêô][iu]|[iu]u|ui|[aeiouáéíóúâêôãõüà]')
BASE = str.maketrans('áéíóúâêôãõüà', 'aeiouaeoaoua')


def _silabas(palavra):
    """Aproxima núcleos vocálicos, tonicidade e articulações visíveis no começo."""
    palavra = re.sub(r'([qg])u(?=[eiéêí])',r'\1',palavra)
    nucleos = list(NUCLEO.finditer(palavra))
    if not nucleos:
        # Siglas sem vogais e outros alfabetos ainda recebem uma pose curta.
        yield ENTREABERTA, VOGAIS['e'], .22
        return
    tonica = max(0,len(nucleos) - (2 if palavra.endswith(('a','e','o','as','es','os','am','em')) else 1))
    for i, m in enumerate(nucleos):
        if m[0][0] in 'áéíóúâêôãõ':
            tonica = i
    fim = 0
    for i, m in enumerate(nucleos):
        ataque = palavra[fim:m.start()]
        fim = m.end()
        # O m em final de sílaba nasaliza a vogal anterior, como em "tempo".
        if ataque.startswith('m') and len(ataque) > 1:
            ataque = ataque[1:]
        letra = ataque[:1]
        if letra in ('p','b','m'):
            inicio = JUNTOS
        elif letra in ('f','v','s','z','x','j','c'):
            inicio = DENTES
        else:
            inicio = ENTREABERTA
        vogal = m[0][0].translate(BASE)
        if fim == len(palavra) and i != tonica:
            vogal = {'o':'u','e':'i'}.get(vogal,vogal)
        forte = i == tonica
        pose = VOGAIS[vogal]
        if not forte:
            pose = misturar(ENTREABERTA,pose,.79)
        duracao = .172 + .022*min(2,len(ataque)) + .040*forte + .034*(len(m[0])>1)
        yield inicio, pose, duracao


def _eventos(texto):
    texto = unicodedata.normalize('NFC',texto.casefold().replace('|',' '))
    pausa = 0
    falou = False
    for i, bloco in enumerate(texto.split()):
        bloco = re.sub('[0-9]',lambda m:' '+DIGITOS[int(m[0])]+' ',bloco)
        for token in re.findall(r'[^\W_]+|[,;:.!?…—]+',bloco):
            if not token[0].isalnum():
                pausa = .20 if any(c in token for c in '.!?…') else .13
                continue
            if pausa and falou:
                yield SORRISO, SORRISO, pausa, None
            pausa = 0
            for inicio,pose,duracao in _silabas(token):
                yield inicio,pose,duracao,i
            falou = True


@dataclass(frozen=True)
class Articulacao:
    quadros: tuple
    poses: tuple
    palavras: tuple = ()  # (índice impresso, primeiro quadro, fim exclusivo)

    @property
    def fim(self):
        """Primeiro quadro da pausa final, relativo ao início do cartão."""
        return self.quadros[-1]

    def boca(self, n):
        if n <= 0 or n >= self.fim:
            return SORRISO
        j = bisect_right(self.quadros,n)
        a,b = self.quadros[j-1:j+1]
        q = (n-a)/(b-a)
        return misturar(self.poses[j-1],self.poses[j],.5-.5*cos(pi*q))


def articular(texto, total):
    eventos = list(_eventos(texto))
    if not eventos:
        return Articulacao((0,), (SORRISO,))
    # Uma fala curta termina cedo, mesmo se o cartão durar muitos segundos.
    # Só comprimimos o ritmo quando a leitura e a pausa disputam o mesmo tempo.
    pausa = max(PAUSA_MINIMA, min(FPS,round(.23*total)))
    tempo = sum(e[2] for e in eventos)
    duracao = min(round(tempo*FPS),total-pausa-2)
    chaves = {0:SORRISO}
    t = 0
    intervalos = {}
    for inicio, pose, dur, i in eventos:
        a = 2+round(t/tempo*duracao)
        t += dur
        b = 2+round(t/tempo*duracao)
        if inicio == SORRISO:
            chaves[a] = chaves[b-1] = SORRISO
        else:
            intervalos.setdefault(i,[a,b])[1] = b
            chaves[a] = inicio
            chaves[round((a+b)/2)] = pose
    chaves[duracao+2] = SORRISO
    tempos = tuple(sorted(chaves))
    return Articulacao(tempos,tuple(chaves[n] for n in tempos),
                       tuple((i,a,b) for i,(a,b) in intervalos.items()))
