"""Transforma o nome de coluna do SQL em título de tabela: `corte_pct` vira `corte (%)`."""

import re

UNIDADES = {
    "rs_mil_por_mw": "R$ mil por MW", "rs_por_kwh": "R$ por kWh", "rs_tri": "R$ tri", "rs_bi": "R$ bi", "rs_mi": "R$ mi",
    "pct": "%", "pp": "p.p.", "twh": "TWh", "gwh": "GWh", "gw": "GW", "min": "min",
}  # fmt: skip
ACENTOS = {
    "apos": "após",
    "ate": "até",
    "cenario": "cenário",
    "cmo": "CMO",
    "diferenca": "diferença",
    "eolica": "eólica",
    "hipotese": "hipótese",
    "inadimplencia": "inadimplência",
    "indisponivel": "indisponível",
    "maximo": "máximo",
    "mes": "mês",
    "mw": "MW",
    "operacao": "operação",
    "otima": "ótima",
    "participacao": "participação",
    "periodo": "período",
    "posicao": "posição",
    "potencia": "potência",
    "preco": "preço",
    "rel": "REL",
    "rs": "R$",
    "uf": "UF",
    "variacao": "variação",
}
INTEIROS = {
    "cmo_na_hora_do_corte": "CMO na hora do corte (R$/MWh)",
    "cmo_nordeste": "CMO do Nordeste (R$/MWh)",
    "dos_10_pct_melhores_dias_pct": "receita dos 10% melhores dias (%)",
    "preco_de_venda": "preço de venda (R$/MWh)",
    "rel_apos_regras_gwh": "REL após as regras (GWh)",
    "rs_mil_por_mw_2024": "2024 (R$ mil por MW)",
    "rs_mil_por_mw_2025": "2025 (R$ mil por MW)",
    "rs_mil_por_mw_2026": "2026 (R$ mil por MW)",
    "rs_por_kwh_juros_10": "com juros de 10%",
    "rs_por_kwh_juros_12": "com juros de 12%",
    "rs_por_kwh_juros_8": "com juros de 8%",
    "rs_por_kwh_sem_operacao": "sem operação, juros de 10%",
}


def titulo(coluna: str) -> str:
    """Só mexe em nome de coluna: um título já escrito para leitura passa direto."""
    if coluna in INTEIROS:
        return INTEIROS[coluna]
    if not re.fullmatch(r"[a-z0-9_]+", coluna):
        return coluna
    unidade = next((u for u in UNIDADES if coluna.endswith("_" + u)), None)
    nome = coluna.removesuffix("_" + unidade) if unidade else coluna
    texto = " ".join(ACENTOS.get(p, p) for p in nome.split("_"))
    return f"{texto} ({UNIDADES[unidade]})" if unidade else texto
