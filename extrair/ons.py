"""Baixa do portal de dados abertos do ONS os cortes de geração e o CMO.

Uso: python extrair/ons.py                 (de janeiro de 2024 até o mês atual)
     python extrair/ons.py 2026-10         (só a partir de um mês)

O ONS regrava os meses recentes. Cada arquivo só é baixado de novo quando o ETag
do servidor muda, e dados/versoes.csv registra a versão usada em cada análise.
"""

import csv
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

import requests

RAIZ = Path(__file__).resolve().parents[1]
BRUTO = RAIZ / "dados" / "bruto"
VERSOES = RAIZ / "dados" / "versoes.csv"
SERVIDOR = "https://ons-aws-prod-opendata.s3.amazonaws.com/dataset"
INICIO = date(2024, 1, 1)
# a série de cortes em usinas solares começa em abril de 2024
INICIO_SOLAR = date(2024, 4, 1)


def arquivos(inicio: date, fim: date) -> dict[str, str]:
    """Nome local de cada arquivo e o caminho dele no servidor."""
    lista = {}
    for ano in range(inicio.year, fim.year + 1):
        lista[f"cmo_{ano}.parquet"] = f"cmo_tm/CMO_SEMIHORARIO_{ano}.parquet"
        for mes in range(1, 13):
            dia = date(ano, mes, 1)
            if not inicio.replace(day=1) <= dia <= fim:
                continue
            for fonte in ("eolica", "fotovoltaica"):
                if fonte == "fotovoltaica" and dia < INICIO_SOLAR:
                    continue
                lista[f"{fonte}_{ano}_{mes:02d}.parquet"] = (
                    f"restricao_coff_{fonte}_tm/RESTRICAO_COFF_{fonte.upper()}_{ano}_{mes:02d}.parquet"
                )
    return lista


def ler_versoes() -> dict[str, dict]:
    if not VERSOES.exists():
        return {}
    with VERSOES.open(encoding="utf-8", newline="") as f:
        return {linha["arquivo"]: linha for linha in csv.DictReader(f)}


def mes_corrente(nome: str, hoje: date) -> bool:
    return nome.endswith((f"_{hoje:%Y_%m}.parquet", f"cmo_{hoje:%Y}.parquet"))


def baixar(nome: str, caminho: str, conhecida: dict | None, hoje: date) -> dict | None:
    url = f"{SERVIDOR}/{caminho}"
    destino = BRUTO / nome
    cabeca = requests.head(url, timeout=60)
    # no começo do mês (ou do ano) o ONS ainda não publicou o arquivo novo
    if cabeca.status_code in (403, 404) and mes_corrente(nome, hoje):
        print(f"ainda não publicado: {nome}")
        return None
    cabeca.raise_for_status()
    etag = cabeca.headers["ETag"].strip('"')
    if not (destino.exists() and conhecida and conhecida["etag"] == etag):
        resposta = requests.get(url, timeout=600)
        resposta.raise_for_status()
        # grava ao lado e troca no fim: uma queda no meio não deixa arquivo pela metade
        parcial = destino.with_suffix(".parcial")
        parcial.write_bytes(resposta.content)
        parcial.replace(destino)
        print(f"baixado  {nome}")
    return {
        "arquivo": nome,
        "publicado_em": cabeca.headers["Last-Modified"],
        "bytes": cabeca.headers["Content-Length"],
        "etag": etag,
    }


def main() -> None:
    inicio = date.fromisoformat(sys.argv[1] + "-01") if len(sys.argv) > 1 else INICIO
    BRUTO.mkdir(parents=True, exist_ok=True)
    versoes = ler_versoes()
    hoje = date.today()
    lista = arquivos(inicio, hoje)
    with ThreadPoolExecutor(4) as fila:
        novas = fila.map(lambda item: baixar(*item, versoes.get(item[0]), hoje), lista.items())
        versoes.update({v["arquivo"]: v for v in novas if v})
    with VERSOES.open("w", encoding="utf-8", newline="") as f:
        saida = csv.DictWriter(f, ["arquivo", "publicado_em", "bytes", "etag"], lineterminator="\n")
        saida.writeheader()
        saida.writerows(versoes[nome] for nome in sorted(versoes))
    print(f"{len(lista)} arquivos conferidos")


if __name__ == "__main__":
    main()
