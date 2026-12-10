import urllib.parse
from bcb_md.bcb import item_busca, url_busca, url_detalhe
from bcb_md.converter import converter_norma
from bcb_md.markdown import html_md

BRUTO = {
    "Titulo": "Resolução CMN nº 5.200",
    "Data": "2026-11-27T00:00:00",
    "Assunto": "Dispõe sobre <b>crédito rural</b>.",
    "Responsavel": "Departamento de Regulação do Sistema Financeiro",
    "Revogado": False,
    "Texto": "<p>O <b>Conselho Monetário Nacional</b> resolve:</p><p>Art. 1º Fica...</p>"
             "<table><tr><td>Faixa</td><td>Taxa</td></tr><tr><td>A</td><td>5%</td></tr></table>",
}


def test_converter_norma():
    caminho, md = converter_norma(BRUTO, "Resolução CMN", "5200")
    assert caminho == "resolucao-cmn/2026/resolucao-cmn-05200.md"
    assert md.startswith("---\nid: \"resolucao-cmn-5200\"")
    assert 'data_publicacao: "2026-11-27"' in md
    assert "revogada: false" in md
    assert "# Resolução CMN nº 5.200" in md
    assert "> **Ementa:** Dispõe sobre crédito rural." in md
    assert "O **Conselho Monetário Nacional** resolve:" in md
    assert "| Faixa | Taxa |" in md


def test_html_md_links_e_listas():
    md = html_md('<ul><li>um <a href="http://x">link</a></li><li>dois</li></ul><h2>Título</h2>')
    assert "- um [link](http://x)" in md
    assert "- dois" in md
    assert "### Título" in md


def test_item_busca_tolerante():
    it = item_busca({"TipodoNormativoOWSCHCS": "Circular", "NumeroOWSNMBR": "4.123", "data": "2026-01-02T00:00:00Z", "title": "Circular 4.123"})
    assert it == {"tipo": "Circular", "numero": "4123", "data": "2026-01-02", "titulo": "Circular 4.123", "assunto": ""}


def test_urls():
    assert "datetime(2026-01-01)" in urllib.parse.unquote(url_busca("2026-01-01", "2026-01-31"))
    assert url_detalhe("Resolução CMN", "5200").endswith("p1=Resolu%C3%A7%C3%A3o%20CMN&p2=5200")


def test_numero_limpo():
    from bcb_md.bcb import numero_limpo
    assert numero_limpo("46214.0000000000") == "46214"
    assert numero_limpo("5.123") == "5123"
    assert numero_limpo("707") == "707"
