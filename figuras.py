"""Gráficos do README. Uso: python figuras.py (precisa dos dados completos)."""

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

import banco

AZUL, LARANJA, VERDE, AMARELO = "#257de0", "#f47230", "#00b894", "#f2a600"
CINZA, TEXTO, TEXTO_2 = "#d4d4d4", "#191919", "#666666"
PASTA = banco.RAIZ / "figuras"

plt.rcParams.update({
    "savefig.dpi": 200, "font.size": 10, "text.color": TEXTO,
    "axes.edgecolor": CINZA, "axes.labelcolor": TEXTO_2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "axes.grid.axis": "y", "axes.axisbelow": True,
    "grid.color": "#ececec", "xtick.color": TEXTO_2, "ytick.color": TEXTO_2, "legend.frameon": False,
})  # fmt: skip


def titulo(ax, principal, detalhe):
    ax.set_title(principal, loc="left", fontsize=12, fontweight="bold", pad=26)
    ax.text(0, 1.04, detalhe, transform=ax.transAxes, fontsize=9, color=TEXTO_2)


def salvar(fig, nome):
    fig.savefig(PASTA / nome, bbox_inches="tight")
    plt.close(fig)


def consulta(con, nome):
    return con.execute((banco.RAIZ / "consultas" / nome).read_text(encoding="utf-8")).df()


def motivos(con):
    df = consulta(con, "02_ano_a_ano.sql")
    fig, eixos = plt.subplots(1, 2, figsize=(9, 4.2), sharey=True)
    partes = [("sobra_de_energia_pct", "Sobra de energia", AZUL),
              ("confiabilidade_pct", "Confiabilidade da rede", LARANJA),
              ("rede_indisponivel_pct", "Rede indisponível", VERDE)]  # fmt: skip
    for ax, fonte in zip(eixos, ("eólica", "solar")):
        d = df[df["fonte"] == fonte]
        base = 0
        for coluna, nome, cor in partes:
            altura = (d["corte_pct"] * d[coluna] / 100).to_numpy()
            ax.bar(d["ano"].astype(str), altura, bottom=base, color=cor, width=0.6, label=nome, edgecolor="white", linewidth=1.5)
            base = base + altura
        for x, total in enumerate(d["corte_pct"]):
            ax.text(x, total + 0.6, f"{total:.0f}%", ha="center", fontweight="bold")
        ax.set_xlabel(fonte.capitalize())
        ax.grid(axis="x", visible=False)
    eixos[0].set_ylabel("Energia cortada, % do que seria gerado")
    fig.legend(*eixos[0].get_legend_handles_labels(), loc="lower center", ncols=3, bbox_to_anchor=(0.5, -0.08))
    titulo(eixos[0], "O corte dobrou e mudou de motivo: agora é sobra de energia", "Abril a novembro de cada ano")
    salvar(fig, "1-motivos.png")


def horas(con):
    df = consulta(con, "04_por_hora.sql")
    fig, (a, b) = plt.subplots(2, 1, figsize=(9, 5.6), sharex=True, height_ratios=[1.4, 1])
    a.bar(df["hora"], df["eolica_gwh"], color=AZUL, width=0.75, label="Eólica", edgecolor="white")
    a.bar(df["hora"], df["solar_gwh"], bottom=df["eolica_gwh"], color=AMARELO, width=0.75, label="Solar", edgecolor="white")
    a.set_ylabel("Corte, GWh")
    a.legend(loc="upper right")
    titulo(a, "A energia é jogada fora de manhã e faz falta às 18h", "Soma de 2026 por hora do dia; embaixo, custo marginal médio do Nordeste")
    b.plot(df["hora"], df["cmo_nordeste"], color=LARANJA, linewidth=2)
    pico = df.loc[df["cmo_nordeste"].idxmax()]
    vale = df.loc[df["cmo_nordeste"].idxmin()]
    for p, dy in ((pico, 12), (vale, 14)):
        b.text(p["hora"], p["cmo_nordeste"] + dy, f"R$ {p['cmo_nordeste']:.0f}", ha="center")
    b.set_ylim(0, 380)
    b.set_ylabel("R$ por MWh")
    b.set_xticks(range(0, 24, 2), [f"{h}h" for h in range(0, 24, 2)])
    salvar(fig, "2-por-hora.png")


def bateria_saturacao(con):
    import bateria

    df = bateria.saturacao(con)
    fig, ax = plt.subplots(figsize=(7.5, 4))
    x = [0, *df["potencia_gw"]]
    y = [0, *df["sobra_aproveitada_pct"]]
    ax.plot(x, y, color=AZUL, linewidth=2, marker="o", markersize=7)
    for gw, pct in list(zip(x, y))[3:]:
        ax.text(gw + 0.3, pct - 5, f"{pct:.0f}%")
    ax.set_xlabel("Baterias de 4 horas instaladas, GW")
    ax.set_ylabel("Sobra do Nordeste aproveitada, %")
    ax.set_ylim(0, 100)
    ax.set_xlim(0, 21.5)
    titulo(ax, "10 GW de baterias aproveitariam pouco mais da metade da sobra", "Energia cortada por sobra no Nordeste, 2026, regra fixa de operação")
    salvar(fig, "3-saturacao.png")


if __name__ == "__main__":
    con = banco.abrir()
    motivos(con)
    horas(con)
    bateria_saturacao(con)
