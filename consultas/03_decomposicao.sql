-- Pergunta: o corte cresceu porque há mais usinas e vento, ou porque cada MWh corre mais risco?
-- Por que importa: o primeiro caso é tamanho do mercado; o segundo é piora do negócio.
-- Técnica: decomposição no ponto médio (os dois efeitos somam exatamente a variação).
with ano_fonte as (
    select fonte, ano, sum(corte_mwh + geracao_mwh) / 1e6 as potencial,
           sum(corte_mwh) / sum(corte_mwh + geracao_mwh)  as taxa
    from abril_a_novembro
    group by 1, 2
),
par as (
    select *, lag(potencial) over w as potencial_0, lag(taxa) over w as taxa_0
    from ano_fonte
    window w as (partition by fonte order by ano)
)
select
    fonte, (ano - 1) || ' para ' || ano                                                as periodo,
    round(potencial * taxa - potencial_0 * taxa_0, 2)                                  as variacao_twh,
    round((potencial - potencial_0) * (taxa + taxa_0) / 2, 2)                          as efeito_volume_twh,
    round((taxa - taxa_0) * (potencial + potencial_0) / 2, 2)                          as efeito_risco_twh
from par
where taxa_0 is not null
order by fonte, periodo;
