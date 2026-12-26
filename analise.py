"""Roda as consultas SQL, mostra os resultados e gera a imagem de prévia do painel."""
import re
import sqlite3
from pathlib import Path

PASTA = Path(__file__).parent
AZUL, LARANJA, TEXTO, CINZA = "#257de0", "#f47230", "#191919", "#666666"
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()


def consultas():
    partes = re.split(r"^-- nome: (\w+)\n", (PASTA / "sql/consultas.sql").read_text(encoding="utf-8"), flags=re.M)
    return dict(zip(partes[1::2], partes[2::2]))


def rodar(banco):
    banco.row_factory = sqlite3.Row
    return {nome: [dict(linha) for linha in banco.execute(sql)] for nome, sql in consultas().items()}


def br(valor, casas=1):
    return f"{valor:,.{casas}f}".translate(str.maketrans(",.", ".,"))


def desenhar(r, caminho):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams.update({"font.size": 10, "text.color": TEXTO, "axes.labelcolor": CINZA,
                         "xtick.color": CINZA, "ytick.color": TEXTO, "axes.titlelocation": "left",
                         "axes.titlesize": 11, "axes.titleweight": "bold", "axes.spines.top": False,
                         "axes.spines.right": False, "axes.spines.left": False, "axes.edgecolor": "#cccccc"})
    fig = plt.figure(figsize=(12.8, 7.6))
    grade = fig.add_gridspec(2, 2, top=0.72, bottom=0.07, left=0.152, right=0.97, hspace=0.42, wspace=0.42)
    fig.text(0.03, 0.94, "Painel de Manutenção Industrial", size=18, weight="bold")
    fig.text(0.03, 0.905, "Dados simulados, ano de 2025. Prévia feita em Python e SQL, sem o Power BI.", color=CINZA)

    s = r["resumo"][0]
    cartoes = [("Tempo parado", br(s["horas_paradas"], 0) + " h"), ("Paradas", str(s["paradas"])),
               ("Tempo médio de reparo", br(s["mttr_horas"]) + " h"),
               ("Disponibilidade", br(s["disponibilidade_pct"]) + "%")]
    for i, (rotulo, valor) in enumerate(cartoes):
        fig.text(0.03 + i * 0.245, 0.85, rotulo, color=CINZA)
        fig.text(0.03 + i * 0.245, 0.795, valor, size=20, weight="bold")

    def barras(eixo, linhas, chave, titulo):
        linhas = linhas[::-1]
        b = eixo.barh([x[chave] for x in linhas], [x["horas_paradas"] for x in linhas], color=AZUL, height=0.65)
        eixo.bar_label(b, [br(x["horas_paradas"], 0) for x in linhas], padding=4, color=CINZA)
        eixo.set_title(titulo)
        eixo.set_xticks([])
        eixo.set_ylim(-0.5, len(linhas) - 0.5)
        eixo.spines["bottom"].set_visible(False)
        eixo.tick_params(length=0)

    barras(fig.add_subplot(grade[:, 0]), r["por_maquina"], "nome", "Horas paradas por máquina")
    barras(fig.add_subplot(grade[0, 1]), r["por_causa"], "causa", "Horas paradas por causa da falha")

    eixo = fig.add_subplot(grade[1, 1])
    corretiva, preventiva = ([m[t] for m in r["por_mes"]] for t in ("corretiva", "preventiva"))
    eixo.bar(MESES, corretiva, color=AZUL, width=0.65, label="Corretiva", edgecolor="white")
    eixo.bar(MESES, preventiva, bottom=corretiva, color=LARANJA, width=0.65, label="Preventiva", edgecolor="white")
    eixo.set_title("Horas paradas por mês", pad=24)
    eixo.legend(frameon=False, ncols=2, loc="lower left", bbox_to_anchor=(-0.02, 0.98))
    eixo.grid(axis="y", color="#eeeeee")
    eixo.set_axisbelow(True)
    eixo.tick_params(length=0)
    fig.savefig(caminho, dpi=150, facecolor="white")


if __name__ == "__main__":
    resultado = rodar(sqlite3.connect(PASTA / "dados/manutencao.db"))
    for nome, linhas in resultado.items():
        print(f"\n== {nome}")
        for linha in linhas:
            print("  ", linha)
    (PASTA / "imagens").mkdir(exist_ok=True)
    desenhar(resultado, PASTA / "imagens/previa.png")
