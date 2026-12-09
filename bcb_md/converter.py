"""Converte uma norma do BCB/CMN (resposta do exibenormativo) em um arquivo Markdown."""
import re
import urllib.parse
from html import unescape
from .bcb import URL_PAGINA, campo
from .markdown import frontmatter, html_md, slug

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


def converter_norma(bruto, tipo, numero, rota="exibenormativo"):
    """Devolve (caminho_relativo, texto_md)."""
    data = str(campo(bruto, "Data", "data", "DataTexto"))[:10]
    titulo = _limpo(campo(bruto, "Titulo", "title")) or f"{tipo} nº {numero}"
    assunto = _limpo(campo(bruto, "Assunto", "assunto", "Ementa"))
    texto_html = campo(bruto, "Texto", "texto", "Conteudo")
    meta = {
        "id": f"{slug(tipo)}-{numero}",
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
        "fonte": "Banco Central do Brasil - Busca de Normas",
    }
    corpo = [f"# {titulo}", ""]
    if assunto:
        corpo += [f"> **Ementa:** {assunto}", ""]
    if meta["revogada"] or meta["cancelada"]:
        corpo += ["> **Situação:** " + ("revogada" if meta["revogada"] else "cancelada"), ""]
    corpo.append(html_md(texto_html) or "_Texto não disponível na fonte._")
    ano = data[:4] if data[:4].isdigit() else "sem-data"
    pasta = PASTAS.get(tipo, slug(tipo))
    caminho = f"{pasta}/{ano}/{pasta}-{int(numero):05d}.md" if str(numero).isdigit() else f"{pasta}/{ano}/{slug(str(numero))}.md"
    return caminho, frontmatter(meta) + "\n".join(corpo).rstrip() + "\n"
