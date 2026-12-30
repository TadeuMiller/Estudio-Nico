"""Biblioteca SVG estática. Nenhum import, URL externa ou comando do plano é executado."""
import re
from xml.etree import ElementTree as ET
from .leitura import exigir

ID = r'[A-Za-z][A-Za-z0-9_-]*'
TAGS = {'g','path','rect','circle','ellipse','polygon','text','clipPath','linearGradient','stop'}
ATRIBUTOS = set(('id d transform x y x1 x2 y1 y2 width height r rx ry cx cy points '
                  'stroke-linecap stroke-linejoin stroke-dasharray stroke-width opacity '
                  'offset stop-color stop-opacity fill stroke fill-opacity stroke-opacity '
                  'font-size font-family font-weight text-anchor').split())


def ler_arte(pasta, nome):
    arq = (pasta / nome).resolve()
    exigir(arq.parent == pasta and arq.suffix == '.svg' and arq.stat().st_size <= 2_000_000,
           'Esperado um SVG local de até 2 MB na pasta do plano')
    bruto = arq.read_text('utf8')
    exigir('<!' not in bruto and '<?' not in bruto, 'Declaração externa ou instrução no SVG')
    raiz = ET.fromstring(bruto)
    prefixo = '{http://www.w3.org/2000/svg}'
    exigir(raiz.tag == prefixo+'svg' and not raiz.attrib and
           len(raiz) == 1 and raiz[0].tag == prefixo+'defs' and not raiz[0].attrib,
           'Esperado svg com uma biblioteca defs')
    ids, refs = {}, set()
    for item in raiz[0]:
        ident = item.get('id','')
        exigir(re.fullmatch(ID, ident) and ident not in ids, f'ID de arte inválido ou repetido {ident}')
        ids[ident] = item.tag[len(prefixo):]
        item.set('id','arte-'+ident)
        for no in item.iter():
            exigir(no.tag.startswith(prefixo) and no.tag[len(prefixo):] in TAGS,
                   f'Elemento SVG não aceito {no.tag}')
            no.tag = no.tag[len(prefixo):]
            exigir(no.attrib.keys() <= ATRIBUTOS and (no is item or 'id' not in no.attrib),
                   f'Atributos SVG inválidos em {ident}')
            for k in ('fill','stroke','stop-color'):
                if k not in no.attrib:
                    continue
                cor = no.get(k)
                ref = re.fullmatch(r'url\(#('+ID+r')\)',cor)
                if ref:
                    refs.add(ref[1])
                    no.set(k, 'url(#arte-'+ref[1]+')')
                else:
                    exigir(re.fullmatch(r'none|#[a-fA-F0-9]{6}',cor),f'Cor inválida {cor}')
    exigir(all(ids.get(r) == 'linearGradient' for r in refs),'Gradiente ausente')
    return ids, ''.join(ET.tostring(item,encoding='unicode') for item in raiz[0])
