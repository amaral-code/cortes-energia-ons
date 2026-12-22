-- Pergunta: quanto o corte seria inflado se toda diferença entre referência e geração contasse?
-- Por que importa: é o erro mais fácil de cometer com esta base.
-- Técnica: compara a apuração oficial com a conta ingênua.
select
    year(inicio)                                                                       as ano,
    round(sum(corte_mwh) / 1e6, 1)                                                     as corte_oficial_twh,
    round(sum(diferenca_sem_ordem_mwh) / 1e6, 1)                                       as diferenca_sem_ordem_twh,
    round(100 * sum(diferenca_sem_ordem_mwh) / sum(corte_mwh), 1)                      as inflaria_em_pct
from corte
group by 1
order by 1;
