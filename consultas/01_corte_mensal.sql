-- Pergunta: quanto da energia eólica e solar foi cortada em cada mês?
-- Por que importa: é o indicador que investidor, gerador e regulador acompanham.
-- Técnica: razão de somas (e não média de razões), pivô com FILTER.
select
    strftime(inicio, '%Y-%m')                                                          as mes,
    round(sum(corte_mwh) filter (fonte = 'eólica') / 1000)::int                        as eolica_gwh,
    round(sum(corte_mwh) filter (fonte = 'solar') / 1000)::int                         as solar_gwh,
    round(100 * sum(corte_mwh) filter (fonte = 'eólica')
        / sum(corte_mwh + geracao_mwh) filter (fonte = 'eólica'), 1)                   as eolica_pct,
    round(100 * sum(corte_mwh) filter (fonte = 'solar')
        / sum(corte_mwh + geracao_mwh) filter (fonte = 'solar'), 1)                    as solar_pct
from corte
group by 1
order by 1;
