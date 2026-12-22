-- Pergunta: algum operador é mais cortado do que os vizinhos na mesma situação?
-- Por que importa: separa azar de localização e fonte de um problema do próprio ativo.
-- Técnica: taxa esperada = taxa da mesma fonte e UF na mesma meia hora (janela), comparada à real.
with base as (
    select
        operador, corte_mwh, corte_mwh + geracao_mwh as potencial,
        sum(corte_mwh) over w / nullif(sum(corte_mwh + geracao_mwh) over w, 0) as taxa_vizinhos
    from corte
    where year(inicio) = 2026
    window w as (partition by inicio, fonte, uf)
)
select
    operador,
    round(sum(potencial) / 1000)::int                                                  as potencial_gwh,
    round(100 * sum(corte_mwh) / sum(potencial), 1)                                    as corte_pct,
    round(100 * sum(potencial * taxa_vizinhos) / sum(potencial), 1)                    as esperado_pct,
    round(100 * (sum(corte_mwh) - sum(potencial * taxa_vizinhos)) / sum(potencial), 1) as excesso_pp
from base
where taxa_vizinhos is not null
group by 1
having sum(potencial) >= 0.01 * (select sum(corte_mwh + geracao_mwh) from corte where year(inicio) = 2026)
order by excesso_pp desc, operador;
