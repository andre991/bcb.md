"""Converte uma norma do BCB/CMN (resposta do exibenormativo) em um arquivo Markdown."""
import re
import urllib.parse
from html import unescape
from .bcb import URL_PAGINA, campo
from .comum import ordenar
from .markdown import frontmatter, html_md, slug

FONTE_NOME = "Banco Central do Brasil - Busca de Normas"

# Pasta por tipo de norma. Tipos não listados vão para o slug do próprio tipo.
PASTAS = {
    "Resolução CMN": "resolucao-cmn",
    "Resolução BCB": "resolucao-bcb",
    "Resolução Conjunta": "resolucao-conjunta",
    "Circular": "circular",
    "Carta Circular": "carta-circular",
    "Instrução Normativa BCB": "instrucao-normativa-bcb",
    "Comunicado": "comunicado",
    "Resolução": "resolucao",
    "Ato de Diretor": "ato-de-diretor",
    "Ato do Presidente": "ato-do-presidente",
}


def _bool(v):
    return str(v).strip().lower() in ("true", "1", "sim", "s", "yes")


def _limpo(s):
    return " ".join(unescape(re.sub(r"<[^>]+>", "", str(s or ""))).split())


def pasta_do_tipo(tipo):
    return PASTAS.get(tipo, slug(tipo))


def padronizar(meta):
    """Leva os metadados de uma norma (formato antigo ou novo) para o formato comum."""
    tipo = meta.get("tipo", "")
    numero = str(meta.get("numero", ""))
    revogada, cancelada = bool(meta.get("revogada")), bool(meta.get("cancelada"))
    data = meta.get("data_publicacao") or meta.get("data", "")
    ementa = meta.get("ementa") or meta.get("resumo", "")
    comuns = {
        "id": f"bcb:{pasta_do_tipo(tipo)}:{numero}",
        "fonte": "bcb",
        "categoria": "norma",
        "tipo": tipo,
        "numero": numero,
        "titulo": meta.get("titulo", ""),
        "data": data,
        "orgao": meta.get("orgao", ""),
        "resumo": ementa,
        "situacao": "cancelada" if cancelada else "revogada" if revogada else "vigente",
        "url": meta.get("url", ""),
        "atualizado_em": meta.get("atualizado_em", ""),
        "fonte_nome": FONTE_NOME,
    }
    proprios = {"data_publicacao": data, "ementa": ementa, "revogada": revogada, "cancelada": cancelada}
    return ordenar(comuns, proprios)


def converter_norma(bruto, tipo, numero, rota="exibenormativo"):
    """Devolve (caminho_relativo, texto_md)."""
    data = str(campo(bruto, "Data", "data", "DataTexto"))[:10]
    titulo = _limpo(campo(bruto, "Titulo", "title")) or f"{tipo} nº {numero}"
    assunto = _limpo(campo(bruto, "Assunto", "assunto", "Ementa"))
    texto_html = campo(bruto, "Texto", "texto", "Conteudo")
    meta = {
        "tipo": tipo,
        "numero": str(numero),
        "titulo": titulo,
        "data_publicacao": data,
        "orgao": _limpo(campo(bruto, "Responsavel", "responsavel", "Area")) or ("Conselho Monetário Nacional" if "CMN" in tipo else "Banco Central do Brasil"),
        "ementa": assunto,
        "revogada": _bool(campo(bruto, "Revogado", "revogado", padrao="false")),
        "cancelada": _bool(campo(bruto, "Cancelado", "cancelado", padrao="false")),
        "atualizado_em": str(campo(bruto, "AtualizadoEm", "Modified", "dataAtualizacao"))[:10],
        "url": URL_PAGINA.format(rota=rota, tipo=urllib.parse.quote(tipo), numero=numero),
    }
    corpo = [f"# {titulo}", ""]
    if assunto:
        corpo += [f"> **Ementa:** {assunto}", ""]
    if meta["revogada"] or meta["cancelada"]:
        corpo += ["> **Situação:** " + ("revogada" if meta["revogada"] else "cancelada"), ""]
    corpo.append(html_md(texto_html) or "_Texto não disponível na fonte._")
    ano = data[:4] if data[:4].isdigit() else "sem-data"
    pasta = pasta_do_tipo(tipo)
    caminho = f"{pasta}/{ano}/{pasta}-{int(numero):05d}.md" if str(numero).isdigit() else f"{pasta}/{ano}/{slug(str(numero))}.md"
    return caminho, frontmatter(padronizar(meta)) + "\n".join(corpo).rstrip() + "\n"
