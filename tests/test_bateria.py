import numpy as np
import pytest

import bateria as b


@pytest.fixture
def dia_tipico():
    sobra, preco = np.zeros(48), np.full(48, 100.0)
    sobra[16:28] = 1000  # das 8h às 14h
    preco[36:42] = 300  # das 18h às 21h
    return sobra, preco


def test_regra_fixa_conferida_a_mao(dia_tipico):
    carga, descarga = b.regra_fixa(dia_tipico[0][None], 1.0)
    # 6 h de sobra a 1 MW enchem a bateria: 4 MWh entregues exigem 4 / 0,85 de carga
    assert carga.sum() == pytest.approx(4 / 0.85)
    assert descarga.sum() == pytest.approx(4)
    assert descarga[0, 36:44] == pytest.approx(np.full(8, 0.5))


def test_pouca_sobra_enche_so_uma_parte():
    sobra = np.zeros((1, 48))
    sobra[0, 20] = 0.3
    assert b.regra_fixa(sobra, 1.0)[1].sum() == pytest.approx(0.3 * 0.85)


def test_nunca_carrega_mais_do_que_a_sobra_nem_do_que_a_potencia():
    sobra = np.random.default_rng(0).exponential(0.4, (50, 48))
    carga, descarga = b.regra_fixa(sobra, 1.0)
    assert (carga <= np.minimum(sobra, 0.5) + 1e-9).all()
    assert (descarga <= 0.5 + 1e-9).all()
    assert (np.cumsum(b.EFICIENCIA * carga - descarga, axis=1) >= -1e-9).all()


def test_otimo_respeita_a_fisica_e_ganha_da_regra(dia_tipico):
    sobra, preco = dia_tipico
    carga, descarga = b.otimo_do_dia(sobra, preco, 1.0)
    energia = np.cumsum(b.EFICIENCIA * carga - descarga)
    assert energia.min() > -1e-6 and energia.max() < b.HORAS + 1e-6
    assert (carga + descarga).max() <= 0.5 + 1e-6
    regra = (b.regra_fixa(sobra[None], 1.0)[1][0] * preco).sum()
    # 3 h a R$ 300 e o resto da bateria a R$ 100, mais o que carrega e vende cedo
    assert (descarga * preco).sum() >= regra


def test_otimo_nunca_perde_na_amostra(amostra):
    r = b.receita_por_ano(amostra)
    assert (r["receita_otima_rs_mil_por_mw"] >= r["receita_regra_rs_mil_por_mw"]).all()


def test_mais_bateria_aproveita_mais_e_cicla_menos(amostra):
    r = b.saturacao(amostra)
    assert r["sobra_aproveitada_pct"].is_monotonic_increasing
    assert r["ciclos_por_ano"].is_monotonic_decreasing


def test_investimento_maximo_zera_o_valor_presente():
    por_kwh = b.investimento_maximo_por_kwh(300_000)
    investimento = por_kwh * b.HORAS * 1000
    sobra_no_ano = 300_000 - b.OPERACAO * investimento
    assert sum(sobra_no_ano / (1 + b.JUROS) ** ano for ano in range(1, b.VIDA_ANOS + 1)) == pytest.approx(investimento)


def test_desgaste_reduz_a_receita_ano_a_ano():
    por_kwh = b.investimento_maximo_por_kwh(300_000, operacao=0, desgaste=0.02)
    valor_presente = sum(300_000 * 0.98 ** (ano - 1) / 1.1**ano for ano in range(1, 16))
    assert por_kwh * b.HORAS * 1000 == pytest.approx(valor_presente)


def test_custo_maior_sempre_baixa_o_que_da_para_pagar(amostra):
    c = b.custos(amostra).set_index("hipotese")["investimento_maximo_rs_por_kwh"]
    assert c["sem operação nem desgaste"] > c["operação de 2,5% ao ano"] > c["operação de 4% ao ano (usada)"]
    assert c["operação de 4% ao ano (usada)"] > c["operação de 4% e desgaste de 2% ao ano"]
    # o caso usado é o mesmo da tabela de cenários
    assert c["operação de 4% ao ano (usada)"] == b.cenarios(amostra).set_index("cenario").loc["média de 2024 a 2026", "rs_por_kwh_juros_10"]


def test_cenarios_usam_a_media_dos_anos_escolhidos(amostra):
    c = b.cenarios(amostra).set_index("cenario")
    anos = b.receita_por_ano(amostra).set_index("ano")["receita_regra_rs_mil_por_mw"]
    assert c.loc["média de 2024 a 2026", "receita_rs_mil_por_mw"] == pytest.approx(anos.mean(), abs=1)
    assert c.loc["todo ano como 2026", "receita_rs_mil_por_mw"] == anos[2026]
    # juros maiores sempre baixam o que dá para pagar
    assert (c["rs_por_kwh_juros_8"] > c["rs_por_kwh_juros_10"]).all()
    assert (c["rs_por_kwh_juros_10"] > c["rs_por_kwh_juros_12"]).all()


def test_vender_antes_da_sobra_acabar_perde_carga():
    """Sobra só às 17h30 (passo 35): quem começa a vender às 17h não carrega nada."""
    sobra = np.zeros((1, 48))
    sobra[0, 35] = 0.4
    assert b.regra_fixa(sobra, 1.0, 34)[1].sum() == 0
    assert b.regra_fixa(sobra, 1.0, 36)[1].sum() == pytest.approx(0.4 * 0.85)
