"""Quanto uma bateria no Nordeste ganharia guardando a energia que hoje é cortada?

Carrega só com corte por sobra de energia (ENE) do Nordeste e vende no mesmo dia
pelo CMO do Nordeste. Duas estratégias:
- regra fixa: enche quando há corte e descarrega a partir das 18h. Não prevê nada.
- ótimo: conhece os preços do dia (programação linear). É o teto, não uma promessa.

A receita por MW instalado é o máximo que se pode pagar por ano pela bateria.
"""

import duckdb
import numpy as np
import pandas as pd
from scipy.optimize import linprog
from scipy.sparse import bmat, diags, eye

HORAS = 4  # duração: 1 MW entrega 4 MWh
EFICIENCIA = 0.85  # premissa: perde 15% entre carregar e descarregar
INICIO_DESCARGA = 36  # meia hora 36 = 18h
PASSO = 48  # meias horas por dia
JUROS, VIDA_ANOS = 0.10, 15  # premissas para levar a receita anual a investimento
# parte do investimento gasta por ano com operação e reposição de capacidade (NREL, ATB 2025)
OPERACAO = 0.04


def dias(con: duckdb.DuckDBPyConnection) -> tuple[pd.DatetimeIndex, np.ndarray, np.ndarray]:
    """Sobra cortada (MWh por meia hora) e CMO, uma linha por dia com preço completo."""
    df = con.execute("""
        with sobra as (
            select inicio, sum(corte_mwh) filter (motivo = 'ENE') as mwh
            from corte where subsistema = 'NE' group by 1
        )
        select s.inicio, coalesce(s.mwh, 0) as mwh, m.cmo
        from sobra s join cmo m on m.inicio = s.inicio and m.subsistema = 'NE'
        order by 1
    """).df()
    df["dia"] = df["inicio"].dt.normalize()
    completos = df.groupby("dia")["inicio"].transform("size") == PASSO
    df = df[completos]
    indice = pd.DatetimeIndex(df["dia"].unique())
    return indice, df["mwh"].to_numpy().reshape(-1, PASSO), df["cmo"].to_numpy().reshape(-1, PASSO)


def regra_fixa(
    sobra: np.ndarray, potencia: float, inicio_descarga: int = INICIO_DESCARGA
) -> tuple[np.ndarray, np.ndarray]:
    """Carga e descarga (MWh por meia hora) de cada dia. A bateria começa e termina vazia."""
    limite, capacidade = potencia / 2, potencia * HORAS
    carga, descarga = np.zeros_like(sobra), np.zeros_like(sobra)
    energia = np.zeros(len(sobra))
    for t in range(PASSO):
        if t < inicio_descarga:
            espaco = (capacidade - energia) / EFICIENCIA
            carga[:, t] = np.minimum(np.minimum(sobra[:, t], limite), espaco)
            energia += EFICIENCIA * carga[:, t]
        else:
            descarga[:, t] = np.minimum(energia, limite)
            energia -= descarga[:, t]
    return carga, descarga


def otimo_do_dia(sobra: np.ndarray, preco: np.ndarray, potencia: float) -> tuple[np.ndarray, np.ndarray]:
    """Maior receita possível no dia. Variáveis: carga, descarga e energia no fim de cada passo."""
    n, limite = len(sobra), potencia / 2
    identidade = eye(n)
    balanco = bmat([[-EFICIENCIA * identidade, identidade, identidade - diags([1.0], [-1], shape=(n, n), dtype=float)]])
    # um inversor só: carregar e descarregar dividem a mesma potência
    inversor = bmat([[identidade, identidade, None], [None, None, 0 * identidade]])
    limites = [(0, min(limite, s)) for s in sobra] + [(0, limite)] * n + [(0, potencia * HORAS)] * n
    r = linprog(
        np.r_[np.zeros(n), -preco, np.zeros(n)],
        A_ub=inversor, b_ub=np.r_[np.full(n, limite), np.zeros(n)],
        A_eq=balanco, b_eq=np.zeros(n), bounds=limites, method="highs",
    )  # fmt: skip
    if r.status != 0:
        raise RuntimeError(r.message)
    return r.x[:n], r.x[n : 2 * n]


def investimento_maximo_por_kwh(
    receita_anual_por_mw: float, juros: float = JUROS, operacao: float = OPERACAO, desgaste: float = 0.0
) -> float:
    """R$ por kWh que a receita paga ao longo da vida, já descontada a operação.

    A operação é uma parte do próprio investimento, por isso divide em vez de subtrair:
    investimento x (1 + operação x fator) = valor presente da receita.
    """
    desconto = (1 + juros) ** -np.arange(1.0, VIDA_ANOS + 1)
    capacidade = (1 - desgaste) ** np.arange(VIDA_ANOS)
    return receita_anual_por_mw * (capacidade * desconto).sum() / (1 + operacao * desconto.sum()) / (HORAS * 1000)


def receita_por_ano(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Receita de 1 MW, pequena o bastante para não mexer no preço, levada para 365 dias."""
    indice, sobra, preco = dias(con)
    carga, descarga = regra_fixa(sobra, 1.0)
    otimo = np.array([otimo_do_dia(s, p, 1.0)[1] for s, p in zip(sobra, preco)])
    t = pd.DataFrame(
        {
            "ano": indice.year,
            "dias": 1,
            "dias_com_sobra": (sobra.sum(axis=1) > 0).astype(int),
            "regra": (descarga * preco).sum(axis=1),
            "otimo": (otimo * preco).sum(axis=1),
            "entregue": descarga.sum(axis=1),
        }
    )
    g = t.groupby("ano").sum()
    regra = 365 * g["regra"] / g["dias"]
    return pd.DataFrame(
        {
            "dias_avaliados": g["dias"],
            "dias_com_sobra_pct": (100 * g["dias_com_sobra"] / g["dias"]).round(1),
            "ciclos_por_ano": (365 * g["entregue"] / g["dias"] / HORAS).round().astype(int),
            "preco_de_venda": (g["regra"] / g["entregue"]).round().astype(int),
            "receita_regra_rs_mil_por_mw": (regra / 1000).round().astype(int),
            "receita_otima_rs_mil_por_mw": (365 * g["otimo"] / g["dias"] / 1000).round().astype(int),
            "investimento_maximo_rs_por_kwh": investimento_maximo_por_kwh(regra).round().astype(int),
        }
    ).reset_index()


def cenarios(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Investimento máximo conforme os anos que o investidor supõe que vão se repetir."""
    indice, sobra, preco = dias(con)
    por_dia = pd.Series((regra_fixa(sobra, 1.0)[1] * preco).sum(axis=1), index=indice)
    por_ano = 365 * por_dia.groupby(por_dia.index.year).mean()
    linhas = []
    for nome, anos in (("todo ano como 2024", [2024]), ("média de 2024 a 2026", [2024, 2025, 2026]),
                       ("média de 2025 e 2026", [2025, 2026]), ("todo ano como 2026", [2026])):  # fmt: skip
        receita = por_ano[anos].mean()
        kwh = {f"rs_por_kwh_juros_{j:.0%}".rstrip("%"): round(investimento_maximo_por_kwh(receita, j)) for j in (0.08, 0.10, 0.12)}
        bruto = round(investimento_maximo_por_kwh(receita, operacao=0))
        linhas.append({"cenario": nome, "receita_rs_mil_por_mw": round(receita / 1000), **kwh, "rs_por_kwh_sem_operacao": bruto})
    return pd.DataFrame(linhas)


def receita_diaria(con: duckdb.DuckDBPyConnection) -> pd.Series:
    """Receita da regra fixa em cada dia, em R$ por MW."""
    indice, sobra, preco = dias(con)
    return pd.Series((regra_fixa(sobra, 1.0)[1] * preco).sum(axis=1), index=indice)


def custos(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """Quanto o investimento máximo cai com cada hipótese de operação e desgaste. Média dos anos da série."""
    por_dia = receita_diaria(con)
    receita = 365 * por_dia.groupby(por_dia.index.year).mean().mean()
    casos = {
        "sem operação nem desgaste": (0, 0),
        "operação de 2,5% ao ano": (0.025, 0),
        "operação de 4% ao ano (usada)": (OPERACAO, 0),
        "operação de 2% e desgaste de 2% ao ano": (0.02, 0.02),
        "operação de 4% e desgaste de 2% ao ano": (OPERACAO, 0.02),
    }
    return pd.DataFrame(
        [{"hipotese": n, "investimento_maximo_rs_por_kwh": round(investimento_maximo_por_kwh(receita, JUROS, o, d))} for n, (o, d) in casos.items()]
    )


def concentracao(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """A receita do ano vem de muitos dias ou de poucos dias de preço alto?"""
    linhas = []
    for ano, dia in receita_diaria(con).groupby(lambda d: d.year):
        dia = dia.sort_values(ascending=False)
        melhores = dia.head(max(1, len(dia) // 10)).sum()
        linhas.append({"ano": ano, "dias_com_receita": int((dia > 0).sum()), "dos_10_pct_melhores_dias_pct": round(100 * melhores / dia.sum())})
    return pd.DataFrame(linhas)


def horario_de_venda(con: duckdb.DuckDBPyConnection) -> pd.DataFrame:
    """A receita da regra fixa se a venda começasse em outra hora. As 18h foram escolha minha."""
    indice, sobra, preco = dias(con)
    linhas = []
    for passo in (34, 35, 36, 37, 38):
        por_dia = pd.Series((regra_fixa(sobra, 1.0, passo)[1] * preco).sum(axis=1), index=indice)
        por_ano = (365 * por_dia.groupby(por_dia.index.year).mean() / 1000).round().astype(int)
        hora = f"{passo // 2}h" + ("30" if passo % 2 else "")
        linhas.append({"venda_a_partir_de": hora, **{f"rs_mil_por_mw_{ano}": int(v) for ano, v in por_ano.items()}})
    return pd.DataFrame(linhas)


def saturacao(con: duckdb.DuckDBPyConnection, ano: int = 2026) -> pd.DataFrame:
    """Quanto da sobra do Nordeste cada tamanho de frota recupera, só pela física."""
    indice, sobra, _ = dias(con)
    sobra = sobra[indice.year == ano]
    linhas = []
    for gw in (1, 2, 5, 10, 15, 20):
        carga, descarga = regra_fixa(sobra, gw * 1000)
        linhas.append(
            {
                "potencia_gw": gw,
                "sobra_aproveitada_pct": round(100 * carga.sum() / sobra.sum(), 1),
                "entregue_twh": round(descarga.sum() / 1e6, 2),
                "ciclos_por_ano": round(365 * descarga.sum() / len(sobra) / (gw * 1000 * HORAS)),
            }
        )
    return pd.DataFrame(linhas)
