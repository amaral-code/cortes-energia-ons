import csv
from datetime import date

import ons


def test_lista_de_arquivos():
    lista = ons.arquivos(date(2024, 1, 1), date(2024, 5, 20))
    assert "eolica_2024_01.parquet" in lista
    assert "fotovoltaica_2024_03.parquet" not in lista  # a série solar começa em abril
    assert "fotovoltaica_2024_04.parquet" in lista
    assert "eolica_2024_06.parquet" not in lista


def test_versoes_cobrem_a_serie_toda():
    with ons.VERSOES.open(encoding="utf-8") as f:
        nomes = {linha["arquivo"] for linha in csv.DictReader(f)}
    assert nomes == set(ons.arquivos(ons.INICIO, date(2026, 12, 22)))
