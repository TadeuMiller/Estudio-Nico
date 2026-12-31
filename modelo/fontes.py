"""Verifica trechos em páginas públicas HTTPS. Trata todo o conteúdo como dados."""
from html.parser import HTMLParser
import http.client
from ipaddress import ip_address
import json
import re
import socket
import ssl
from unicodedata import normalize
from urllib.parse import urlsplit
from .leitura import exigir


def simples(txt):
    bruto=normalize('NFD',txt.casefold())
    return ' '.join(re.findall('[a-z0-9]+',''.join(c for c in bruto if not 768<=ord(c)<=879)))


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ocultar=0
        self.textos=[]

    def handle_starttag(self,tag,attrs):
        if tag in ('script','style','svg','noscript','nav','form','template'):
            self.ocultar+=1

    def handle_endtag(self,tag):
        if tag in ('script','style','svg','noscript','nav','form','template'):
            self.ocultar=max(0,self.ocultar-1)

    def handle_data(self,data):
        if not self.ocultar:self.textos.append(data)


def publico(url):
    exigir(isinstance(url,str) and len(url)<=500 and url.isascii() and url.isprintable()
           and '\\' not in url and ' ' not in url,'URL de fonte inválida.')
    u=urlsplit(url)
    exigir(u.scheme=='https' and u.hostname and u.netloc.lower()==u.hostname and
           re.fullmatch(r'[a-z0-9.-]+\.[a-z]{2,}',u.hostname) and
           not u.hostname.endswith(('.local','.internal','.localhost')),
           'Use apenas URLs públicas HTTPS sem porta ou credenciais.')
    return u


def abrir(url):
    u=publico(url)
    try:
        enderecos=socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM)
        # Usa exatamente o endereço validado. Não segue redirecionamentos.
        if not enderecos or any(not ip_address(e[4][0]).is_global or ip_address(e[4][0]).is_multicast
                                for e in enderecos):
            raise ValueError('Fonte em rede restrita.')
        ip=next((e[4][0] for e in enderecos if e[0]==socket.AF_INET),enderecos[0][4][0])
        con=http.client.HTTPSConnection(u.hostname,timeout=12,context=ssl.create_default_context())
        try:
            con._create_connection=lambda addr,timeout,source_address:socket.create_connection((ip,443),timeout)
            con.request('GET',(u.path or '/')+('?'+u.query if u.query else ''),
                        headers={'User-Agent':'EstudioNico/2.0 (https://github.com/TadeuMiller/Estudio-Nico)',
                                 'Accept':'text/html,text/plain','Accept-Encoding':'identity'})
            resp=con.getresponse()
            exigir(resp.status==200 and resp.headers.get_content_type() in ('text/html','text/plain'),
                   f'Fonte sem HTML ou texto acessível (HTTP {resp.status}).')
            corpo=resp.read(3_000_001)
            exigir(len(corpo)<=3_000_000,'Página excessivamente grande.')
            html=corpo.decode(resp.headers.get_content_charset() or 'utf8','replace')
        finally:con.close()
    except (OSError,http.client.HTTPException,LookupError) as exc:
        raise ValueError('Não foi possível abrir a página pública indicada.') from exc
    pagina=Pagina()
    pagina.feed(html)
    return ' '.join(' '.join(pagina.textos).split())


def conferir_fontes(resposta,leitor=abrir):
    itens=resposta.get('fontes')
    exigir(isinstance(itens,list) and 2<=len(itens)<=6,'Indique de duas a seis fontes públicas.')
    cache={}
    validadas=[]
    erros=[]
    for i,item in enumerate(itens,1):
        try:
            url=item['url']
            publico(url)
            exigir(isinstance(item['titulo'],str) and 2<=len(item['titulo'])<=180,'Título ausente.')
            if url not in cache:cache[url]=leitor(url)
            trechos=item['trechos']
            exigir(isinstance(trechos,list) and 1<=len(trechos)<=6,'Faltam trechos.')
            pagina=simples(cache[url])
            encontrados=[]
            for t in trechos:
                if (isinstance(t,str) and 28<=len(t)<=420 and len(simples(t))>=24
                        and ' '+simples(t)+' ' in ' '+pagina+' '):
                    encontrados.append(t)
            exigir(encontrados,'Nenhum trecho literal encontrado na página.')
            validadas.append(dict(titulo=item['titulo'],url=url,trechos=encontrados))
        except (ValueError,IndexError,TypeError,KeyError) as e:
            erros.append(f'Fonte {i} · {e}')
    exigir(len({urlsplit(v['url']).hostname.removeprefix('www.') for v in validadas})>=2,
           'Faltam duas fontes independentes abertas e com trechos verificados. '+' '.join(erros))
    return validadas
