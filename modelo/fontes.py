"""Verifica trechos em páginas públicas HTTPS. Trata todo o conteúdo como dados."""
from html.parser import HTMLParser
import http.client
from ipaddress import ip_address
import ctypes
from functools import lru_cache
import re
import socket
import ssl
from unicodedata import normalize
from urllib.parse import urlsplit, urljoin, urldefrag
from .leitura import exigir


def simples(txt):
    bruto=normalize('NFD',txt.casefold())
    return ' '.join(re.findall('[a-z0-9]+',''.join(c for c in bruto if not 768<=ord(c)<=879)))


class Pagina(HTMLParser):
    def __init__(self):
        super().__init__()
        self.ocultar=0
        self.textos=[]
        self.instituicao=""

    def handle_starttag(self,tag,attrs):
        if tag=='meta':
            meta=dict(attrs)
            if meta.get('property')=='og:site_name':
                self.instituicao=(meta.get('content') or '')[:120]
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


class TextoAberto(str):
    """Mantém o endereço e o nome do site que realmente entregou o texto."""
    def __new__(cls,texto,url,instituicao):
        obj=super().__new__(cls,texto)
        obj.url=url
        obj.instituicao=instituicao
        return obj


def abrir(url):
    vistos=set()
    for _ in range(6):
        publico(url)
        url=urldefrag(url).url
        exigir(url not in vistos,'Redirecionamento circular.')
        vistos.add(url)
        resposta=_abrir_uma(url)
        if isinstance(resposta,TextoAberto):return resposta
        exigir(resposta and resposta.isprintable() and '\\' not in resposta,'Destino inválido.')
        url=urljoin(url,resposta)
    raise ValueError('Mais de cinco redirecionamentos.')


def _abrir_uma(url):
    u=publico(url)
    try:
        enderecos=socket.getaddrinfo(u.hostname,443,type=socket.SOCK_STREAM)
        # Usa exatamente o endereço validado. Repete a verificação a cada salto.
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
            if resp.status in (301,302,303,307,308):return resp.getheader('Location')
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
    return TextoAberto(' '.join(' '.join(pagina.textos).split()),url,pagina.instituicao)


@lru_cache(maxsize=256)
def dominio(host):
    # Usa a lista pública de sufixos do Ubuntu, inclusive edu.br e co.uk.
    try:lib=ctypes.CDLL('libpsl.so.5')
    except OSError:raise ValueError('Instale libpsl5 ou libpsl5t64 para verificar instituições.') from None
    lib.psl_builtin.restype=ctypes.c_void_p
    lib.psl_registrable_domain.argtypes=[ctypes.c_void_p,ctypes.c_char_p]
    lib.psl_registrable_domain.restype=ctypes.c_char_p
    ctx=lib.psl_builtin()
    exigir(ctx,'Lista de sufixos indisponível.')
    base=lib.psl_registrable_domain(ctx,host.encode('ascii'))
    exigir(base,'Domínio institucional inválido.')
    return base.decode('ascii')


def identidade(url,item,pagina):
    chaves={'dominio '+dominio(publico(url).hostname)}
    for nome in (item.get('instituicao'),getattr(pagina,'instituicao','')):
        if isinstance(nome,str) and simples(nome):
            chaves.add('nome '+simples(nome).replace(' ',''))
    return chaves


def independentes(chaves):
    grupos=[]
    for chave in chaves:
        unidos=[g for g in grupos if g & chave]
        grupos=[g for g in grupos if not g & chave]+[chave.union(*unidos)]
    exigir(len(grupos)>=2,'Faltam duas instituições distintas com texto verificado.')


COMUNS=set('os as suas seus se meu nos mais menos tem usa usam faz faze fazem existe existem produz produzem fica ficam a o as os de do da dos das para que por como um uma uns umas e em na no nas nos ao aos se com sem ou qual quais quando onde porque sera sao faz fazem funciona funcionam acontece podemos consegue conseguem tanto tao'.split())

# Verbos que introduzem o assunto da pergunta. Não descartá-los no meio de um nome.
ABERTURA=set('forma formam formar formado formada formados formadas surge surgem aparece aparecem vem vai vao '
             'volta voltam serve servem acontece acontecem ocorre ocorrem pode podem faz fazer '
             'feito feita feitos feitas significa tipo maneira'.split())


@lru_cache(maxsize=64)
def assunto_da_pergunta(tema):
    palavras=[p for p in simples(tema).split() if p not in COMUNS and len(p)>1 and not p.isdigit()]
    while len(palavras)>1 and palavras[0] in ABERTURA:
        palavras.pop(0)
    return tuple(palavras)


def singular(p):
    if p.endswith('oes') and len(p)>4:return p[:-3]+'ao'
    if p.endswith('ens') and len(p)>4:return p[:-3]+'em'
    if p.endswith(('zes','res')) and len(p)>4:return p[:-2]
    return p[:-1] if len(p)>3 and p.endswith(('as','es','os')) else p


def pares_da_pergunta(tema,pares):
    """Só aceita palavras da pergunta. Uma sugestão sozinha não valida evidência."""
    if not isinstance(pares,list):return set()
    assunto=set(assunto_da_pergunta(tema))
    ignorar=COMUNS | set('the and for that which are from with when how why what las los una this these into more have'.split())
    validos=set()
    for par in pares[:16]:
        if not isinstance(par,list) or len(par)!=2 or not all(isinstance(s,str) and len(s)<=80 for s in par):
            continue
        origem,traducao=map(simples,par)
        if (origem in assunto and origem.isalpha() and len(origem)>1 and origem!=traducao
                and 1<=len(traducao.split())<=4 and any(w.isalpha() and len(w)>1 and w not in ignorar
                                                       for w in traducao.split())):
            validos.add((origem,traducao))
    return validos


def pertinente(tema,trecho,pares=()):
    """Identifica menção direta. O contexto das outras frases depende da página lida."""
    if not tema:return True
    assunto=assunto_da_pergunta(tema)
    if not assunto:return False
    normal=simples(trecho)
    if not pares:
        presentes={singular(p) for p in normal.split()}
        if singular(assunto[0]) not in presentes:return False
        # Nomes hifenizados não se reduzem à primeira metade.
        if len(assunto)>1 and assunto[0]+'-'+assunto[1] in simples_com_hifen(tema):
            return singular(assunto[1]) in presentes
        return True
    texto=' '+normal+' '
    achados=[(a,b) for a,b in pares if ' '+b+' ' in texto]
    for a,b in achados:
        if a!=assunto[0]:continue
        if len(set(assunto))==1:return True
        if any(c!=a and not set(b.split()) & set(d.split()) for c,d in achados):return True
    return False


@lru_cache(maxsize=64)
def simples_com_hifen(tema):
    return '-'.join(simples(p) for p in tema.split('-'))


LIGACAO=re.compile(r'\b(?:isso|isto|esse|essa|esses|essas|este|esta ultima|ele|ela|eles|elas|'
                   r'this|these|it|they|esto|eso|esa|ese)\b')
FUNCIONAIS=COMUNS | ABERTURA | set('pela pelo pelas pelos sua seu das desse dessa assim tambem sobre muito toda todo ser foi esta estao pode podem the for and with that from los las una'.split())


def relacionadas(a,b,*,seguinte):
    """Só expande uma frase para a vizinha com vocabulário comum ou retomada explícita."""
    def palavras(t):
        return {singular(p) for p in t.split() if len(p)>=3 and p not in FUNCIONAIS and p.isalpha()}
    return bool(palavras(a) & palavras(b) or (seguinte and LIGACAO.search(b))
                or re.match(r'(por isso|como resultado|portanto|therefore|as a result|por eso)\b',b))


CAUSA=re.compile(r'\b(?:quando|porque|pois|por isso|por causa|devido|assim|portanto|entao|resulta|'
                 r'faz com que|permite|impede|provoca|causa|gera|como resultado|consequencia|'
                 r'when|because|causes|therefore|as a result|so that|cuando|por eso|por lo tanto)\b')


class Contexto:
    """Calcula a vizinhança no texto obtido pelo leitor, sem usar título ou termos da IA."""
    def __init__(self,tema,pagina,pares):
        self.tema,self.pares=tema,pares
        self.texto=' '.join(pagina.split())
        self.frases=re.split(r'(?<=[.?!])\s+',self.texto)
        self.centrais={i for i,f in enumerate(self.frases) if pertinente(tema,f,pares)}

    def ligada(self,i,j):
        if not 0<=j<len(self.frases):return False
        a,b=self.frases[min(i,j):max(i,j)+1]
        if len(a)+len(b)+1>400:return False
        # Uma lista de itens sobre o mesmo assunto não é uma sequência causal.
        if j in self.centrais and not LIGACAO.search(simples(b)):return False
        return relacionadas(simples(a),simples(b),seguinte=j>i)

    def alcance(self,i,passo):
        if not self.ligada(i,i+passo):return 0
        return 2 if self.ligada(i+passo,i+2*passo) else 1

    def blocos(self):
        """Até três frases contíguas. Cada salto exige um vínculo entre as duas vizinhas."""
        for i in sorted(self.centrais):
            frase=self.frases[i]
            if len(frase)>400:
                inicio=frase[:400].rsplit(' ',1)[0]
                if pertinente(self.tema,inicio,self.pares):yield inicio,1
                continue
            yield frase,1
            antes,depois=self.alcance(i,-1),self.alcance(i,1)
            for a,b in [(1,0),(0,1),(1,1),(2,0),(0,2)]:
                if a>antes or b>depois:continue
                trecho=' '.join(self.frases[i-a:i+b+1])
                if len(trecho)<=400:yield trecho,1+a+b

    def amostra(self,palavras):
        candidatos={}
        for trecho,n in self.blocos():
            if len(trecho)<28 or trecho in candidatos:continue
            normal=simples(trecho)
            if len(normal)<24:continue
            # O vocabulário sugerido desempata. Nunca torna uma página pertinente.
            peso=(min(2,len(set(CAUSA.findall(normal)))),n,len(palavras.intersection(normal.split())))
            candidatos[trecho]=peso
        escolhidos=[]
        for trecho in sorted(candidatos,key=candidatos.get,reverse=True):
            if any(trecho in outro for outro in escolhidos):continue
            escolhidos.append(trecho)
            if len(escolhidos)==12:break
        return escolhidos

    def filtrar(self,trechos):
        # Permite diferenças de espaço, mas preserva acentos, palavras e pontuação.
        literais=[]
        for t in trechos:
            if not isinstance(t,str) or not 28<=len(t)<=420:continue
            t=' '.join(t.split())
            if len(simples(t))>=24 and re.search(r'(?<!\w)'+re.escape(t)+r'(?!\w)',self.texto):
                literais.append(t)
        exigir(literais,'Nenhum trecho literal encontrado na página.')
        apoio={self.frases[j] for i in self.centrais for j in (i-1,i+1)
               if j not in self.centrais and self.ligada(i,j)}
        relevantes=[t for t in literais if self.centrais and
                    (pertinente(self.tema,t,self.pares) or t in apoio)]
        exigir(relevantes,'Nenhum trecho pertinente ao tema.')
        return relevantes


def conferir_fontes(resposta,leitor=None,*,tema='',coleta=None,confirmadas=None):
    leitor=leitor or abrir
    itens=resposta.get('fontes')
    exigir(isinstance(itens,list) and 2<=len(itens)<=6,'Indique de duas a seis fontes públicas.')
    cache=coleta.cache if coleta else {}
    validadas=list(coleta.diretas.values()) if coleta else []
    chaves=[coleta.chaves[f['url']] for f in validadas]
    erros=[]
    for i,item in enumerate(itens,1):
        try:
            url=item['url']
            publico(url)
            exigir(isinstance(item['titulo'],str) and 2<=len(item['titulo'])<=180,'Título ausente.')
            if url not in cache:
                if coleta:
                    exigir(coleta.status.get(url)!='inacessivel','Página já inacessível.')
                    coleta.status[url]='inacessivel'
                cache[url]=leitor(url)
                if coleta:coleta.status[url]='sem trecho confirmado'
            trechos=item['trechos']
            exigir(isinstance(trechos,list) and 1<=len(trechos)<=6,'Faltam trechos.')
            bruto=cache[url]
            destino=getattr(bruto,'url',url)
            pares=(confirmadas or {}).get(url,())
            relevantes=Contexto(tema,bruto,pares).filtrar(trechos)
            if any(f['url']==destino for f in validadas):continue
            chaves.append(identidade(destino,item,bruto))
            fonte=dict(titulo=item['titulo'],url=destino,trechos=relevantes)
            validadas.append(fonte)
            if coleta:
                coleta.diretas[destino]=fonte
                coleta.guardar(url,destino,item,bruto,relevantes)
            if len(validadas)>=6:
                try:independentes(chaves)
                except ValueError:continue
                break
        except (ValueError,IndexError,TypeError,KeyError) as e:
            erros.append(f'Fonte {i} · {e}')
    try:independentes(chaves)
    except ValueError as e:raise ValueError(str(e)+' '+' '.join(erros)) from None
    if len(validadas)>6:
        for i in range(1,len(chaves)):
            if not chaves[0] & chaves[i]:
                validadas.insert(1,validadas.pop(i))
                break
    return validadas[:6]

class Coleta:
    """Reúne as páginas úteis desta pesquisa sem gravar HTML ou copiar a pergunta no log."""
    def __init__(self):
        self.cache={}
        self.diretas={}
        self.paginas={}
        self.excertos={}
        self.status={}
        self.pistas={}
        self.reabrir=[]
        self.chaves={}

    def guardar(self,origem,url,item,pagina,amostra):
        self.chaves[url]=identidade(url,item,pagina)
        self.paginas[url]=pagina
        self.excertos[url]=dict(url=url,titulo=item['titulo'],trechos=amostra,instituicao=item.get('instituicao',''))
        self.excertos[url]['equivalencias']=item.get('equivalencias',[])
        self.status[origem]='pertinente'
        self.pistas[url]=dict(item,url=url)

    def resumo(self):
        estados=list(self.status.values())
        return dict(propostas=len(estados),inacessiveis=estados.count('inacessivel'),
                    sem_pertinencia=estados.count('fora do tema'),uteis=len(self.excertos))

    def orientacao(self):
        return [dict(endereco=url.split('?')[0],resultado=motivo)
                for url,motivo in self.status.items()]

    def conjunto(self):
        # Se houver mais de seis páginas, priorize as novas e diversifique as origens.
        ordem=list(self.excertos)
        if len(ordem)>6:
            vistos=set()
            unicas,outras=[],[]
            for url in reversed(ordem):
                (outras if vistos & self.chaves[url] else unicas).append(url)
                vistos.update(self.chaves[url])
            ordem=(unicas+outras)[:6]
        try:independentes([self.chaves[url] for url in ordem])
        except ValueError as e:
            raise ValueError(f'{e} Páginas com trechos pertinentes: {len(ordem)}. '
                             f'Inacessíveis: {self.resumo()["inacessiveis"]}.') from None
        return self.paginas,[self.excertos[u] for u in ordem]


def abrir_candidatas(pistas,leitor=abrir,*,tema='',coleta=None):
    """Uma URL sugerida não é evidência. Só entrega texto efetivamente lido."""
    itens=pistas['candidatas']
    exigir(isinstance(itens,list) and 2<=len(itens)<=6,'Esperadas de duas a seis pistas de pesquisa.')
    banco=coleta or Coleta()
    itens=banco.reabrir+itens
    banco.reabrir=[]
    for item in itens:
        try:
            url=item['url']
            publico(url)
            url=urldefrag(url).url
            if url in banco.status:continue
            origem=url
            banco.status[origem]='inacessivel'
            titulo=item['titulo']
            exigir(isinstance(titulo,str) and 2<=len(titulo)<=180,'Falta o título.')
            palavras=set(simples(item.get('termos','')).split()[:10])
            pagina=leitor(url)
            url=getattr(pagina,'url',url)
            if url in banco.paginas:
                banco.status[origem]='redirecionada para página conhecida'
                continue
            banco.status[origem]='sem texto'
            pares=pares_da_pergunta(tema,item.get('equivalencias'))
            if item.get('equivalencias') and not pares:
                banco.status[origem]='fora do tema'
                continue
            contexto=Contexto(tema,pagina,pares)
            if not contexto.centrais:
                banco.status[origem]='fora do tema'
                continue
            if 'trechos' in item:
                literais=item['trechos']
                exigir(isinstance(literais,list) and 1<=len(literais)<=6,'Citações inválidas.')
                amostra=contexto.filtrar(literais)
            else:
                amostra=contexto.amostra(palavras)
            if not amostra:continue
            banco.guardar(origem,url,item,pagina,amostra)
        except (KeyError,ValueError,TypeError,AttributeError,OSError):continue
    return banco.conjunto()


def selecionar(escolha,paginas,excertos,*,tema=''):
    """Limita a IA à seleção de frases por número, sem aceitar autoria ou texto novo."""
    fontes=[]
    confirmadas={}
    itens=escolha.get('escolhas') if isinstance(escolha,dict) else None
    exigir(isinstance(itens,list),'Resposta de seleção malformada. Faltou a lista de escolhas.')
    if not itens:
        faltas=escolha.get('lacunas',[])
        detalhe=' '.join(s[:120] for s in faltas[:3] if isinstance(s,str)) if isinstance(faltas,list) else ''
        raise ValueError('Seleção vazia. Faltam evidências do mecanismo. '+detalhe)
    exigir(len(itens)<=6,'Seleção acima do máximo de seis fontes.')
    for item in itens:
        exigir(isinstance(item,dict) and 'pagina' in item and 'trechos' in item,
               'Resposta de seleção malformada. Faltam página ou trechos.')
        i=item['pagina']
        exigir(type(i) is int and 1<=i<=len(excertos),'Página não aberta.')
        pagina=excertos[i-1]
        itens=item['trechos']
        exigir(isinstance(itens,list) and 1<=len(itens)<=6 and
               all(type(j) is int and 1<=j<=len(pagina['trechos']) for j in itens),
               'Trecho não lido.')
        confirmadas[pagina['url']]=(pares_da_pergunta(tema,pagina.get('equivalencias'))
                                    & pares_da_pergunta(tema,item.get('equivalencias')))
        if pagina.get('equivalencias'):
            exigir(confirmadas[pagina['url']],'Tradução sem confirmação na seleção.')
        fontes.append(dict(pagina,trechos=[pagina['trechos'][j-1] for j in itens]))
    exigir(len(fontes)>=2,'Selecione trechos de pelo menos duas instituições distintas.')
    return conferir_fontes(dict(fontes=fontes),paginas.__getitem__,tema=tema,confirmadas=confirmadas)
