import duckdb
import pandas as pd
import pytest
from conftest import dia

import banco


def test_mw_medio_vira_mwh(montar):
    con = montar(dia("A", cortes={20: (4, 10, "ENE")}))
    assert con.execute("select corte_mwh, geracao_mwh from corte where corte_mwh > 0").fetchall() == [(3.0, 2.0)]


def test_diferenca_sem_ordem_do_ons_nao_e_corte(montar):
    con = montar(dia("A", cortes={5: (4, 10, None), 6: (4, 10, "CNF")}))
    r = con.execute("select sum(corte_mwh), sum(diferenca_sem_ordem_mwh) from corte").fetchone()
    assert r == (3.0, 3.0)


def test_cmo_em_texto_e_lido_como_numero(montar):
    horas = pd.date_range("2026-05-01", periods=48, freq="30min")
    con = montar(dia("A"), cmo=pd.DataFrame({"id_subsistema": "NE", "din_instante": horas, "val_cmo": "12.5"}))
    assert con.execute("select distinct cmo from cmo").fetchall() == [(12.5,)]


def test_cmo_que_nao_e_numero_para_a_carga(montar):
    horas = pd.date_range("2026-05-01", periods=48, freq="30min")
    with pytest.raises(duckdb.ConversionException):
        montar(dia("A"), cmo=pd.DataFrame({"id_subsistema": "NE", "din_instante": horas, "val_cmo": "n/d"}))


@pytest.mark.parametrize(
    ("estragar", "checagem"),
    [
        (lambda d: d + [d[0]], "q01_duplicada"),
        (lambda d: [{**d[0], "cod_razaorestricao": "ENE", "val_geracaonaorealizadaapurada": 9.0}, *d[1:]], "q02_apuracao_nao_fecha"),
        (lambda d: d[:-1], "q03_dia_incompleto"),
        (lambda d: [{**d[0], "val_geracao": None}, *d[1:]], "q04_valor_ausente"),
    ],
)
def test_erro_plantado_para_a_carga(montar, estragar, checagem):
    with pytest.raises(banco.DadoInvalido, match=checagem):
        banco.checar(montar(estragar(dia("A"))))


def test_dado_limpo_passa(montar):
    assert not any(banco.checar(montar(dia("A"))).values())


def test_dia_sem_cmo_nao_some_com_o_corte(montar):
    con = montar(dia("A", data="2026-05-02", cortes={20: (4, 10, "ENE")}))
    assert con.execute("select corte_mwh, valor_rs from corte_valorado where corte_mwh > 0").fetchone() == (3.0, None)
