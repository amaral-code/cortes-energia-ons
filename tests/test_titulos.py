import pytest

import banco
from titulos import titulo


def test_titulo_ja_escrito_nao_muda():
    assert titulo("semanas depois") == "semanas depois"
    assert titulo("valor_pct") == "valor (%)"


@pytest.mark.parametrize("arquivo", ["RESPOSTAS.md", "RESPOSTAS_AMOSTRA.md"])
def test_nenhuma_tabela_mostra_nome_de_codigo(arquivo):
    linhas = (banco.RAIZ / arquivo).read_text(encoding="utf-8").splitlines()
    cabecalhos = [a for a, b in zip(linhas, linhas[1:], strict=False) if b.startswith("|---")]
    assert cabecalhos and not [c for c in cabecalhos if "_" in c]
