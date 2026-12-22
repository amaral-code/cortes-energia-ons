-- Pergunta: o corte está crescendo, e por qual motivo?
-- Por que importa: linha de transmissão resolve CNF e REL; não resolve ENE, que é sobra de energia.
-- Técnica: mesma janela (abril a novembro) nos três anos, participação por motivo.
select
    fonte, ano,
    round(sum(corte_mwh) / 1e6, 1)                                                     as corte_twh,
    round(100 * sum(corte_mwh) / sum(corte_mwh + geracao_mwh), 1)                      as corte_pct,
    round(100 * sum(corte_mwh) filter (motivo = 'ENE') / sum(corte_mwh), 1)            as sobra_de_energia_pct,
    round(100 * sum(corte_mwh) filter (motivo = 'CNF') / sum(corte_mwh), 1)            as confiabilidade_pct,
    round(100 * sum(corte_mwh) filter (motivo = 'REL') / sum(corte_mwh), 1)            as rede_indisponivel_pct
from abril_a_novembro
group by 1, 2
order by 1, 2;
