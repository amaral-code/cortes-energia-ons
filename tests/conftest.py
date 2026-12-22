"""Arquivos do ONS escritos à mão: poucos números, conferíveis de cabeça."""

import duckdb
import pandas as pd
import pytest

import banco


def linha(inicio, usina, geracao, referencia, motivo=None, **outros):
    corte = max(referencia - geracao, 0) if motivo else None
    return {
        "id_subsistema": "NE", "nom_usina": usina, "id_ons": usina, "id_estado": "RN",
        "din_instante": pd.Timestamp(inicio), "val_geracao": float(geracao),
        "val_geracaoreferencia": float(referencia), "val_geracaoreferenciafinal": None,
        "val_geracaonaorealizadaapurada": corte, "cod_razaorestricao": motivo, "cod_origemrestricao": None,
        "id_pontoconexao": "P1", "nom_pontoconexao": "Ponto 1", "nom_agenteoperador": "Operador A", **outros,
    }  # fmt: skip


def dia(usina, geracao=10, referencia=10, cortes=None, data="2026-05-01"):
    """48 meias horas iguais, com exceções {posição: (geração, referência, motivo)}."""
    cortes = cortes or {}
    horas = pd.date_range(data, periods=48, freq="30min")
    return [linha(h, usina, *cortes.get(i, (geracao, referencia, None))) for i, h in enumerate(horas)]


def gravar(pasta, eolica, solar=None, cmo=None):
    tipos = {"val_geracaoreferenciafinal": float, "val_geracaonaorealizadaapurada": float,
             "cod_razaorestricao": "string", "cod_origemrestricao": "string"}  # fmt: skip
    con = duckdb.connect()
    if cmo is None:
        cmo = pd.DataFrame({"id_subsistema": "NE", "din_instante": pd.date_range("2026-05-01", periods=48, freq="30min"), "val_cmo": 100.0})
    quadros = {"eolica_2026_05": pd.DataFrame(eolica).astype(tipos),
               "fotovoltaica_2026_05": pd.DataFrame(solar or dia("SOL", 0, 0)).astype(tipos), "cmo_2026": cmo}  # fmt: skip
    for nome, quadro in quadros.items():
        con.register("quadro", quadro)
        con.execute(f"copy quadro to '{(pasta / nome).as_posix()}.parquet' (format parquet)")
        con.unregister("quadro")
    return pasta


@pytest.fixture
def montar(tmp_path):
    def _montar(eolica, solar=None, cmo=None):
        con = duckdb.connect()
        banco.montar(con, gravar(tmp_path, eolica, solar, cmo))
        return con

    return _montar


@pytest.fixture(scope="session")
def amostra():
    return banco.abrir(amostra=True)
