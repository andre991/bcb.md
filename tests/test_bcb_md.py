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
    assert md.startswith('---\nid: "bcb:resolucao-cmn:5200"\nfonte: "bcb"\ncategoria: "norma"')
    assert 'data: "2026-11-27"' in md
    assert 'situacao: "vigente"' in md
    assert 'resumo: "Dispõe sobre crédito rural."' in md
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


def test_historico_avanca_e_para(tmp_path, monkeypatch):
    import csv
    from bcb_md import __main__ as cli
    chamadas = []
    def falso(de, ate, saida, pausa=0.5, limite=0):
        ano = int(de[:4]); chamadas.append(ano)
        return (5, 5, 0) if ano >= 2024 else (0, 0, 0)
    monkeypatch.setattr(cli, "coletar_periodo", falso)
    estado = tmp_path / "h.csv"
    args = ["historico", "--anos", "10", "--estado", str(estado), "--saida", str(tmp_path)]
    cli.main(args)
    ano_passado = __import__("datetime").date.today().year
    assert chamadas == list(range(ano_passado, 2020, -1))
    anos = [int(l["ano"]) for l in csv.DictReader(estado.open())]
    assert anos == chamadas
    cli.main(args)  # histórico completo: não processa mais nada
    assert chamadas == list(range(ano_passado, 2020, -1))


def test_coletar_periodo_paralelo(tmp_path, monkeypatch):
    from bcb_md import __main__ as cli, bcb
    itens = [{"tipo": "Resolução CMN", "numero": str(n), "data": "2026-01-02", "titulo": "", "assunto": ""} for n in range(1, 9)]
    monkeypatch.setattr(bcb, "buscar", lambda de, ate: itens)
    def detalhe(tipo, numero):
        if numero == "3":
            return None, None
        return "exibenormativo", dict(BRUTO, Data="2026-01-02T00:00:00")
    monkeypatch.setattr(bcb, "detalhe", detalhe)
    total, ok, erros = cli.coletar_periodo("2026-01-01", "2026-01-31", tmp_path, pausa=0)
    assert (total, ok, erros) == (8, 7, 1)
    assert len(list(tmp_path.rglob("*.md"))) == 7


def test_normalizar_formato_antigo(tmp_path):
    from bcb_md.__main__ import main
    antigo = (
        '---\nid: "ato-de-diretor-114"\ntipo: "Ato de Diretor"\nnumero: "114"\ntitulo: "ATO N. 114"\n'
        'data_publicacao: "1999-01-12"\norgao: "Banco Central do Brasil"\nementa: "nomear \\"comissão\\""\n'
        'revogada: true\ncancelada: false\nurl: "https://x"\nfonte: "Banco Central do Brasil - Busca de Normas"\n---\n# ATO\n\ntexto\n'
    )
    arq = tmp_path / "ato-de-diretor" / "1999" / "ato-de-diretor-00114.md"
    arq.parent.mkdir(parents=True)
    arq.write_text(antigo, encoding="utf-8")
    assert main(["normalizar", "--saida", str(tmp_path)]) == 0
    novo = arq.read_text(encoding="utf-8")
    assert novo.startswith('---\nid: "bcb:ato-de-diretor:114"\nfonte: "bcb"\ncategoria: "norma"\ntipo: "Ato de Diretor"')
    assert 'situacao: "revogada"' in novo and 'resumo: "nomear \\"comissão\\""' in novo
    assert novo.endswith("---\n# ATO\n\ntexto\n")
    main(["normalizar", "--saida", str(tmp_path)])
    assert arq.read_text(encoding="utf-8") == novo  # idempotente
