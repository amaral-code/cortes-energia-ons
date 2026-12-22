"""As consultas recalculadas em pandas, direto dos parquets da amostra."""

import duckdb
import pandas as pd
import pytest

import banco

AMOSTRA = banco.RAIZ / "dados" / "amostra"


@pytest.fixture(scope="module")
def bruto():
    partes = []
    for arquivo, fonte in (("eolica", "eólica"), ("fotovoltaica", "solar")):
        partes.append(duckdb.read_parquet(str(AMOSTRA / f"{arquivo}_amostra.parquet")).df().assign(fonte=fonte))
    df = pd.concat(partes)
    df["corte"] = df["val_geracaonaorealizadaapurada"].fillna(0) / 2
    df["potencial"] = df["corte"] + df["val_geracao"] / 2
    df["ano"] = df["din_instante"].dt.year
    return df


def rodar(con, nome):
    return con.execute((banco.RAIZ / "consultas" / nome).read_text(encoding="utf-8")).df()


def test_ano_a_ano(amostra, bruto):
    b = bruto[bruto["din_instante"].dt.month.between(4, 11)]
    g = b.groupby(["fonte", "ano"])[["corte", "potencial"]].sum()
    esperado = (100 * g["corte"] / g["potencial"]).round(1)
    r = rodar(amostra, "02_ano_a_ano.sql").set_index(["fonte", "ano"])["corte_pct"]
    assert r.to_dict() == pytest.approx(esperado.to_dict(), abs=0.051)


def test_decomposicao_soma_a_variacao(amostra):
    r = rodar(amostra, "03_decomposicao.sql")
    soma = (r["efeito_volume_twh"] + r["efeito_risco_twh"]).tolist()
    assert soma == pytest.approx(r["variacao_twh"].tolist(), abs=0.011)


def test_estados(amostra, bruto):
    b = bruto[bruto["ano"] == 2026].groupby(["id_estado", "fonte"])["corte"].sum() / 1000
    r = rodar(amostra, "05_por_estado.sql").set_index(["uf", "fonte"])["corte_gwh"]
    for chave, valor in r.items():
        assert valor == pytest.approx(b[chave], abs=0.51)


def test_excesso_dos_operadores_se_anula(amostra):
    """O esperado redistribui o corte entre vizinhos; no total não pode sobrar nem faltar."""
    diferenca = amostra.execute("""
        with b as (select corte_mwh, corte_mwh + geracao_mwh as p,
                          sum(corte_mwh) over w / nullif(sum(corte_mwh + geracao_mwh) over w, 0) as t
                   from corte where year(inicio) = 2026
                   window w as (partition by inicio, fonte, uf))
        select sum(corte_mwh) - sum(p * t) from b where t is not null""").fetchone()[0]
    assert diferenca == pytest.approx(0, abs=1e-3)


@pytest.mark.parametrize("arquivo", sorted(p.name for p in (banco.RAIZ / "consultas").glob("*.sql")))
def test_toda_consulta_responde(amostra, arquivo):
    assert len(rodar(amostra, arquivo)) > 0


@pytest.mark.skipif(not (banco.RAIZ / "dados/bruto/cmo_2025.parquet").exists(), reason="sem os dados completos")
def test_2025_bate_com_os_numeros_publicados():
    """S&P Global (maio de 2026), citando o ONS: 20,7% e 4,25 GW médios cortados em 2025."""
    con = banco.abrir()
    pct, gw_medio = con.execute("""
        select 100 * sum(corte_mwh) / sum(corte_mwh + geracao_mwh), sum(corte_mwh) / 8760 / 1000
        from corte where year(inicio) = 2025""").fetchone()
    assert pct == pytest.approx(20.7, abs=0.05)
    assert gw_medio == pytest.approx(4.25, abs=0.005)
