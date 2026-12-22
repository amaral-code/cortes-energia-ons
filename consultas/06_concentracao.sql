-- Pergunta: o corte está espalhado ou preso em poucos pontos da rede?
-- Por que importa: se for concentrado, poucas obras (ou baterias) resolvem muito.
-- Técnica: participação acumulada por ponto de conexão.
with ponto as (
    select ponto, min(nome_ponto) as nome, min(uf) as uf,
           count(distinct usina) as usinas, sum(corte_mwh) as corte
    from corte
    where year(inicio) = 2026
    group by 1
)
select
    row_number() over (order by corte desc, ponto)                                     as posicao,
    nome, uf, usinas,
    round(corte / 1000)::int                                                           as corte_gwh,
    round(100 * corte / sum(corte) over (), 1)                                         as participacao_pct,
    round(100 * sum(corte) over (order by corte desc, ponto) / sum(corte) over (), 1)  as acumulado_pct
from ponto
order by posicao
limit 12;
