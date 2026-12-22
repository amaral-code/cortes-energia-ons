import csv
from datetime import date

import pytest
import requests

import ons


class Resposta:
    def __init__(self, status):
        self.status_code = status

    def raise_for_status(self):
        raise requests.HTTPError(self.status_code)


def test_mes_corrente_ainda_nao_publicado_nao_derruba(monkeypatch):
    monkeypatch.setattr(ons.requests, "head", lambda *a, **k: Resposta(404))
    assert ons.baixar("eolica_2027_01.parquet", "x", None, date(2027, 1, 1)) is None


def test_mes_antigo_que_sumiu_derruba(monkeypatch):
    monkeypatch.setattr(ons.requests, "head", lambda *a, **k: Resposta(404))
    with pytest.raises(requests.HTTPError):
        ons.baixar("eolica_2026_01.parquet", "x", None, date(2027, 1, 1))


def test_lista_de_arquivos():
    lista = ons.arquivos(date(2024, 1, 1), date(2024, 5, 20))
    assert "eolica_2024_01.parquet" in lista
    assert "fotovoltaica_2024_03.parquet" not in lista  # a série solar começa em abril
    assert "fotovoltaica_2024_04.parquet" in lista
    assert "eolica_2024_06.parquet" not in lista


def test_versoes_cobrem_a_serie_toda():
    with ons.VERSOES.open(encoding="utf-8") as f:
        nomes = {linha["arquivo"] for linha in csv.DictReader(f)}
    ano, mes = max(n[-15:-8] for n in nomes if n.startswith("eolica")).split("_")
    assert nomes == set(ons.arquivos(ons.INICIO, date(int(ano), int(mes), 1)))
