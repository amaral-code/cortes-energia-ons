"""Monta o DuckDB a partir dos arquivos do ONS e roda as checagens.

Uso: python banco.py              (dados/bruto, série completa)
     python banco.py --amostra    (dados/amostra, a que está no repositório)
"""

import sys
from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parent
DEVEM_SER_ZERO = ("q01_duplicada", "q02_apuracao_nao_fecha", "q03_dia_incompleto", "q04_valor_ausente")


class DadoInvalido(Exception):
    """Uma checagem que deve ser zero achou linhas."""


def montar(con: duckdb.DuckDBPyConnection, pasta: Path) -> None:
    for arquivo in sorted((RAIZ / "camadas").glob("*.sql")) + sorted((RAIZ / "qualidade").glob("*.sql")):
        con.execute(arquivo.read_text(encoding="utf-8").replace("{pasta}", pasta.as_posix()))


def checar(con: duckdb.DuckDBPyConnection) -> dict[str, int]:
    nomes = [n for (n,) in con.execute(
        "select view_name from duckdb_views() where view_name like 'q0%' order by 1").fetchall()]  # fmt: skip
    contagem = {n: con.execute(f"select count(*) from {n}").fetchone()[0] for n in nomes}
    erros = {n: q for n, q in contagem.items() if n in DEVEM_SER_ZERO and q}
    if erros:
        raise DadoInvalido(f"Checagens que deviam ser zero: {erros}")
    return contagem


def abrir(amostra: bool = False) -> duckdb.DuckDBPyConnection:
    con = duckdb.connect()
    montar(con, RAIZ / "dados" / ("amostra" if amostra else "bruto"))
    checar(con)
    return con


if __name__ == "__main__":
    con = abrir(amostra="--amostra" in sys.argv)
    linhas, usinas, inicio, fim = con.execute(
        "select count(*), count(distinct usina), min(inicio), max(inicio) from corte").fetchone()  # fmt: skip
    print(f"{linhas:,} linhas, {usinas} usinas e conjuntos, de {inicio} a {fim}")
    for nome, quantas in checar(con).items():
        print(f"{nome:32} {quantas:>8,}")
