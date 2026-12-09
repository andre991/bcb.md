"""Acesso às normas do Banco Central (Busca de Normas, https://www.bcb.gov.br/estabilidadefinanceira/buscanormas).

A página de busca usa duas rotas JSON públicas, sem login e sem documentação oficial:

- busca:   /api/search/app/normativos/buscanormativos  (lista as normas de um período)
- detalhe: /api/conteudo/app/normativos/exibenormativo?p1=<tipo>&p2=<número>  (texto em HTML)

Como não são documentadas, os campos são lidos de forma tolerante (vários nomes possíveis) e a
sonda da CI guarda as respostas brutas para conferência.
"""
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://www.bcb.gov.br"
URL_BUSCA = BASE + "/api/search/app/normativos/buscanormativos"
# Normas (resoluções, circulares...) ficam em "exibenormativo"; comunicados e atos, em "exibeoutrasnormas".
ROTAS = ("exibenormativo", "exibeoutrasnormas")
URL_DETALHE = BASE + "/api/conteudo/app/normativos/{rota}"
URL_PAGINA = BASE + "/estabilidadefinanceira/{rota}?tipo={tipo}&numero={numero}"
CABECALHOS = {"User-Agent": "bcb.md/0.1", "Accept": "application/json"}
POR_PAGINA = 100


def get_json(url, tentativas=4, timeout=60):
    erro = None
    for i in range(tentativas):
        try:
            req = urllib.request.Request(url, headers=CABECALHOS)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return json.loads(r.read().decode("utf-8-sig"))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            erro = e
        except (urllib.error.URLError, TimeoutError, ConnectionError, json.JSONDecodeError) as e:
            erro = e
        time.sleep(2 ** i * 2)
    raise RuntimeError(f"falha ao acessar {url}: {erro}")


def campo(d, *nomes, padrao=""):
    """Lê o primeiro campo existente, sem diferenciar maiúsculas."""
    if not isinstance(d, dict):
        return padrao
    baixo = {k.lower(): v for k, v in d.items()}
    for n in nomes:
        v = baixo.get(n.lower())
        if v not in (None, ""):
            return v
    return padrao


def url_busca(data_inicio, data_fim, inicio=0, linhas=POR_PAGINA):
    q = {
        "querytext": "ContentType:normativo AND contentSource:normativos",
        "rowlimit": linhas,
        "startrow": inicio,
        "sortlist": "Data1OWSDATE:ascending",
        "refinementfilters": f"Data:range(datetime({data_inicio}),datetime({data_fim}T23:59:59))",
    }
    return URL_BUSCA + "?" + urllib.parse.urlencode(q, quote_via=urllib.parse.quote)


def url_detalhe(tipo, numero, rota=ROTAS[0]):
    return URL_DETALHE.format(rota=rota) + "?" + urllib.parse.urlencode({"p1": tipo, "p2": numero}, quote_via=urllib.parse.quote)


def numero_limpo(v):
    """'46214.0000000000' -> '46214'; '5.123' -> '5123'; 'A-12' fica como está."""
    s = str(v).strip()
    if re.fullmatch(r"\d+[.,]0+", s):
        return re.split(r"[.,]", s)[0]
    return s.replace(".", "") if re.fullmatch(r"\d{1,3}(\.\d{3})+", s) else s


def item_busca(row):
    """Normaliza uma linha da busca em {tipo, numero, data, titulo, assunto}."""
    return {
        "tipo": campo(row, "TipodoNormativoOWSCHCS", "tipoNormativo", "Tipo"),
        "numero": numero_limpo(campo(row, "NumeroOWSNMBR", "numero", "Numero")),
        "data": str(campo(row, "data", "Data1OWSDATE", "Data", "RefinableDate00"))[:10],
        "titulo": campo(row, "title", "Titulo"),
        "assunto": campo(row, "AssuntoNormativoOWSMTXT", "assunto", "Assunto"),
    }


def buscar(data_inicio, data_fim, pausa=0.5):
    """Lista todas as normas publicadas entre as datas (AAAA-MM-DD)."""
    itens, inicio, total = [], 0, None
    while total is None or inicio < total:
        d = get_json(url_busca(data_inicio, data_fim, inicio)) or {}
        linhas = campo(d, "Rows", "rows", "Resultados", padrao=[])
        total = int(campo(d, "TotalRows", "totalRows", "Total", padrao=0) or 0)
        if not linhas:
            break
        itens += [item_busca(r) for r in linhas]
        inicio += len(linhas)
        time.sleep(pausa)
    return itens


def detalhe(tipo, numero):
    """Devolve (rota, dicionário bruto da norma com o HTML do texto) ou (None, None)."""
    for rota in ROTAS:
        d = get_json(url_detalhe(tipo, numero, rota))
        lista = campo(d or {}, "conteudo", "Conteudo", "conteudos", padrao=None)
        if isinstance(lista, list) and lista:
            return rota, lista[0]
    return None, None
