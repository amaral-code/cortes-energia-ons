-- Pergunta: quanto vale a energia cortada?
-- Por que importa: o gerador pode perder a receita do contrato; o sistema perde só o CMO, que na hora
-- do corte costuma ser perto de zero. Confundir os dois infla a conta.
-- Técnica: média ponderada pelo corte, parcela com CMO abaixo de R$ 1, cobertura do preço.
select
    year(inicio)                                                                       as ano,
    round(sum(corte_mwh) / 1e6, 1)                                                     as corte_twh,
    round(100 * sum(corte_mwh) filter (cmo is not null) / sum(corte_mwh), 1)           as com_cmo_pct,
    round(sum(valor_rs) / 1e9, 2)                                                      as valor_no_cmo_rs_bi,
    round(sum(valor_rs) / sum(corte_mwh) filter (cmo is not null))::int                as cmo_na_hora_do_corte,
    round(100 * sum(corte_mwh) filter (cmo < 1)
        / sum(corte_mwh) filter (cmo is not null), 1)                                  as cortado_com_cmo_quase_zero_pct
from corte_valorado
group by 1
order by 1;
