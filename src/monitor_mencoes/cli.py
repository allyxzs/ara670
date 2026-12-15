"""CLI do ARA 670 · Monitor de Menções."""
import json
import sys
from pathlib import Path

from . import core
from .server import servir

AJUDA = """ARA 670 · Monitor de Menções — sua marca vigiada em redes, notícias e fóruns.

Uso: ara670 <comando> [opções]

Comandos:
  demo                    marca fictícia, offline e determinística
  analisar ARQ.json       analisa menções importadas por você
  grafico [ARQUIVO]       SVG da TV (stdout ou arquivo)
  serve                   TV antiga em http://127.0.0.1:6700 (só local)
  --version / --help

Nenhuma rede é consultada e nenhuma credencial é pedida:
quem traz os dados é você, em JSON.
"""


def imprimir(r):
    s = r["sentimento"]
    print(f"Monitor de Menções — {r['marca']} "
          f"({r['periodo']['de']} a {r['periodo']['ate']})")
    print(f"{r['total']} menções · {s['positivo']} positivas · "
          f"{s['neutro']} neutras · {s['negativo']} negativas")
    print(f"Alcance: positivo {r['alcance_por_sentimento']['positivo']} · "
          f"negativo {r['alcance_por_sentimento']['negativo']}\n")
    print("Volume por fonte (canais):")
    for f in r["por_fonte"]:
        print(f"  {f['fonte']:<14} {f['total']} menções "
              f"(+{f['positivo']} ={f['neutro']} -{f['negativo']}) · alcance {f['alcance']}")
    print(f"\nSérie diária (média {r['media_diaria']}/dia):")
    picos = {p["data"] for p in r["picos"]}
    for d in r["serie_diaria"]:
        marca = "  ← PICO" if d["data"] in picos else ""
        print(f"  {d['data']}  {'█' * d['total']} {d['total']}{marca}")
    if r["termos_associados"]:
        print("\nTermos associados: " + " · ".join(
            f"{t['termo']} ({t['mencoes']})" for t in r["termos_associados"]))
    print(f"\nAlertas: {len(r['alertas'])}")
    for a in r["alertas"]:
        onde = a.get("data", "")
        print(f"  ⚠ [{a['tipo']}] {onde} {a['detalhe']}")
    print("\nSentimento por léxico é termômetro, não verdade: "
          "ironia e contexto escapam.")


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "versao", "-v"):
        print(f"ara670 {core.VERSAO}")
        return 0
    comando, resto = argv[0], argv[1:]
    try:
        if comando == "demo":
            imprimir(core.demo())
        elif comando == "analisar":
            if not resto:
                raise core.ErroMonitor("uso: ara670 analisar <mencoes.json>")
            entrada = json.loads(Path(resto[0]).read_text(encoding="utf-8"))
            imprimir(core.analisar(entrada))
        elif comando == "grafico":
            svg = core.grafico_svg()
            if resto:
                Path(resto[0]).write_text(svg, encoding="utf-8")
                print("gráfico escrito em", resto[0])
            else:
                sys.stdout.write(svg)
        elif comando == "serve":
            servir()
        else:
            raise core.ErroMonitor(f"comando desconhecido: {comando} (tente help)")
    except (core.ErroMonitor, ValueError, OSError) as e:
        print("erro:", e, file=sys.stderr)
        return 1
    return 0
