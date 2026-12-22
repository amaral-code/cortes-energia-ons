-- Pergunta: onde o corte pesa mais?
-- Por que importa: define onde um projeto novo nasce com risco maior.
-- Técnica: participação no total com janela sobre agregado.
select
    uf, fonte,
    round(sum(corte_mwh) / 1000)::int                                                  as corte_gwh,
    round(100 * sum(corte_mwh) / sum(corte_mwh + geracao_mwh), 1)                      as corte_pct,
    round(100 * sum(corte_mwh) / sum(sum(corte_mwh)) over (), 1)                       as participacao_pct
from corte
where year(inicio) = 2026
group by 1, 2
having sum(corte_mwh) > 0
order by corte_gwh desc, uf
limit 15;
