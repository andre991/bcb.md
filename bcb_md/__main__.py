"""Linha de comando: python -m bcb_md <coletar|sondar|historico|normalizar> ..."""
import argparse
import csv
import datetime as dt
import json
import sys
import time
from pathlib import Path

from . import bcb
from .comum import ler_frontmatter
from .converter import converter_norma, padronizar
from .markdown import frontmatter


def _converter_um(it, saida, pausa):
    """Baixa e grava uma norma. Devolve None se deu certo, ou a mensagem de erro."""
    try:
        rota, bruto = bcb.detalhe(it["tipo"], it["numero"])
        if not bruto:
            raise RuntimeError("sem conteúdo")
        caminho, md = converter_norma(bruto, it["tipo"], it["numero"], rota)
        destino = saida / caminho
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(md, encoding="utf-8")
        return None
    except Exception as e:  # segue para a próxima norma e registra o erro
        return f"ERRO {it['tipo']} {it['numero']}: {e}"
    finally:
        time.sleep(pausa)


def coletar_periodo(de, ate, saida, pausa=0.5, limite=0, paralelo=4):
    """Baixa e converte as normas do período, com algumas consultas em paralelo.
    Devolve (encontradas, convertidas, erros)."""
    from concurrent.futures import ThreadPoolExecutor
    saida = Path(saida)
    itens = bcb.buscar(de, ate)
    print(f"{len(itens)} normas entre {de} e {ate}", flush=True)
    ok = erros = 0
    with ThreadPoolExecutor(max_workers=max(1, paralelo)) as ex:
        for erro in ex.map(lambda it: _converter_um(it, saida, pausa), itens[: limite or None]):
            if erro:
                erros += 1
                print(erro, file=sys.stderr, flush=True)
            else:
                ok += 1
    print(f"convertidas: {ok}, erros: {erros}", flush=True)
    return len(itens), ok, erros


def coletar(args):
    de, ate = args.de, args.ate
    if args.dias:
        hoje = dt.date.today()
        de, ate = (hoje - dt.timedelta(days=args.dias)).isoformat(), hoje.isoformat()
    if not de or not ate:
        sys.exit("informe --de e --ate, ou --dias")
    total, ok, erros = coletar_periodo(de, ate, args.saida, args.pausa, args.limite)
    return 1 if total and ok == 0 else 0


CAMPOS_HISTORICO = ["ano", "normas", "convertidas", "erros", "processado_em"]


def historico(args):
    """Carga do histórico, um ano por vez, do ano atual para trás. O estado fica num CSV."""
    estado = Path(args.estado)
    linhas = list(csv.DictReader(estado.open(encoding="utf-8"))) if estado.exists() else []
    feitos = {int(l["ano"]): l for l in linhas}
    for _ in range(args.anos):
        mais_antigos = sorted(feitos)[:args.parar_apos]
        if len(mais_antigos) == args.parar_apos and all(int(feitos[a]["normas"]) == 0 for a in mais_antigos):
            print(f"{args.parar_apos} anos seguidos sem normas: histórico completo.")
            break
        ano = (min(feitos) - 1) if feitos else dt.date.today().year
        if ano < args.ano_minimo:
            print("chegou ao ano mínimo: histórico completo.")
            break
        total, ok, erros = coletar_periodo(f"{ano}-01-01", f"{ano}-12-31", args.saida, args.pausa)
        feitos[ano] = {"ano": ano, "normas": total, "convertidas": ok, "erros": erros,
                       "processado_em": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")}
        estado.parent.mkdir(parents=True, exist_ok=True)
        with estado.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=CAMPOS_HISTORICO)
            w.writeheader()
            for a in sorted(feitos, reverse=True):
                w.writerow(feitos[a])
    return 0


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


def normalizar(args):
    """Reescreve o frontmatter dos arquivos já gravados no formato comum, sem baixar nada."""
    mudados = total = 0
    for arq in sorted(Path(args.saida).rglob("*.md")):
        texto = arq.read_text(encoding="utf-8")
        meta, corpo = ler_frontmatter(texto)
        if not meta:
            continue
        total += 1
        novo = frontmatter(padronizar(meta)) + corpo
        if novo != texto:
            arq.write_text(novo, encoding="utf-8")
            mudados += 1
    print(f"{total} arquivos, {mudados} atualizados")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(prog="bcb_md")
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("coletar", help="baixa e converte as normas de um período")
    c.add_argument("--de"); c.add_argument("--ate")
    c.add_argument("--dias", type=int, default=0, help="atalho: dos últimos N dias até hoje")
    c.add_argument("--saida", default="dados"); c.add_argument("--limite", type=int, default=0)
    c.add_argument("--pausa", type=float, default=0.5)
    s = sub.add_parser("sondar", help="guarda respostas brutas da API")
    s.add_argument("--de", default="2026-11-01"); s.add_argument("--ate", default="2026-11-30")
    s.add_argument("--saida", default="sonda")
    h = sub.add_parser("historico", help="carga do histórico, ano a ano (do ano atual para trás)")
    h.add_argument("--anos", type=int, default=1, help="quantos anos processar nesta execução")
    h.add_argument("--estado", default="estado/historico.csv"); h.add_argument("--saida", default="dados")
    h.add_argument("--pausa", type=float, default=0.3); h.add_argument("--ano-minimo", type=int, default=1960)
    h.add_argument("--parar-apos", type=int, default=3, help="para depois de N anos seguidos sem normas")
    n = sub.add_parser("normalizar", help="leva o frontmatter dos arquivos existentes ao formato comum")
    n.add_argument("--saida", default="dados")
    a = p.parse_args(argv)
    return {"coletar": coletar, "sondar": sondar, "historico": historico, "normalizar": normalizar}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
