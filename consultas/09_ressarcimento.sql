-- Pergunta: que parte do corte segue para o cálculo de ressarcimento?
-- Por que importa: pelo dicionário do ONS, só REL vai à CCEE para apurar o encargo de constrained-off.
-- Técnica: a referência final (com as regras de apuração do ONS) só tem sentido nas linhas REL.
select
    year(inicio)                                                                       as ano,
    round(sum(corte_mwh) / 1000)::int                                                  as corte_gwh,
    round(sum(corte_mwh) filter (motivo = 'REL') / 1000)::int                          as rel_gwh,
    round(coalesce(sum(greatest(referencia_final_mwh - geracao_mwh, 0))
        filter (motivo = 'REL'), 0) / 1000)::int                                       as rel_apos_regras_gwh,
    round(100 * coalesce(sum(greatest(referencia_final_mwh - geracao_mwh, 0))
        filter (motivo = 'REL'), 0) / sum(corte_mwh), 1)                               as parcela_do_corte_pct
from corte
group by 1
order by 1;
