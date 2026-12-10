"""Linha de comando: python -m bcb_md <coletar|sondar> ..."""
import argparse
import json
import sys
import time
from pathlib import Path

from . import bcb
from .converter import converter_norma


def coletar(args):
    saida = Path(args.saida)
    itens = bcb.buscar(args.de, args.ate)
    print(f"{len(itens)} normas entre {args.de} e {args.ate}")
    ok = erros = 0
    for it in itens[: args.limite or None]:
        try:
            rota, bruto = bcb.detalhe(it["tipo"], it["numero"])
            if not bruto:
                raise RuntimeError("sem conteúdo")
            caminho, md = converter_norma(bruto, it["tipo"], it["numero"], rota)
            destino = saida / caminho
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_text(md, encoding="utf-8")
            ok += 1
        except Exception as e:  # segue para a próxima norma e registra o erro
            erros += 1
            print(f"ERRO {it['tipo']} {it['numero']}: {e}", file=sys.stderr)
        time.sleep(args.pausa)
    print(f"convertidas: {ok}, erros: {erros}")
    return 1 if ok == 0 and itens else 0


def sondar(args):
    """Guarda respostas brutas da busca e de algumas normas, para conferir os campos."""
    d = Path(args.saida); d.mkdir(parents=True, exist_ok=True)
    busca = bcb.get_json(bcb.url_busca(args.de, args.ate, 0, 10))
    (d / "busca.json").write_text(json.dumps(busca, ensure_ascii=False, indent=1), encoding="utf-8")
    linhas = bcb.campo(busca or {}, "Rows", "rows", padrao=[])
    print("chaves da busca:", list((busca or {}).keys())[:20], "| total:", bcb.campo(busca or {}, "TotalRows", "totalRows"))
    if linhas:
        print("chaves de uma linha:", sorted(linhas[0].keys()))
        print("linha bruta:", json.dumps(linhas[0], ensure_ascii=False)[:1500])
    for it in [bcb.item_busca(r) for r in linhas[:3]]:
        print("item:", it)
        rota, bruto = bcb.detalhe(it["tipo"], it["numero"])
        print("rota:", rota)
        (d / f"detalhe-{it['numero']}.json").write_text(json.dumps(bruto, ensure_ascii=False, indent=1), encoding="utf-8")
        t = json.dumps(bruto, ensure_ascii=False)
        print("detalhe bruto:", t[:2500], "..." if len(t) > 2500 else "")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="bcb_md")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("coletar", help="baixa e converte as normas de um período")
    c.add_argument("--de", required=True); c.add_argument("--ate", required=True)
    c.add_argument("--saida", default="dados"); c.add_argument("--limite", type=int, default=0)
    c.add_argument("--pausa", type=float, default=0.5)
    s = sub.add_parser("sondar", help="guarda respostas brutas da API")
    s.add_argument("--de", default="2026-11-01"); s.add_argument("--ate", default="2026-11-30")
    s.add_argument("--saida", default="sonda")
    a = p.parse_args(argv)
    return {"coletar": coletar, "sondar": sondar}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
