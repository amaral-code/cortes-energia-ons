"""Gera dados/amostra: todas as usinas, só no dia 15 de cada mês.

Dias inteiros mantêm a curva horária e a simulação da bateria funcionando; uma
amostra de linhas soltas quebraria as duas. É o que o CI carrega.
"""

from pathlib import Path

import duckdb

RAIZ = Path(__file__).resolve().parents[1]
BRUTO, AMOSTRA = RAIZ / "dados" / "bruto", RAIZ / "dados" / "amostra"


def main() -> None:
    con = duckdb.connect()
    for fonte in ("eolica", "fotovoltaica", "cmo"):
        colunas = "* replace (val_cmo::double as val_cmo)" if fonte == "cmo" else "*"
        con.execute(f"""
            copy (
                select {colunas}
                from read_parquet('{BRUTO.as_posix()}/{fonte}_*.parquet', union_by_name = true)
                where day(din_instante) = 15
                order by din_instante, id_subsistema {'' if fonte == 'cmo' else ', id_ons'}
            ) to '{AMOSTRA.as_posix()}/{fonte}_amostra.parquet' (format parquet, compression zstd)
        """)


if __name__ == "__main__":
    main()
