-- Corte de cada meia hora com o custo marginal do subsistema da usina.
-- left join: faltam 10 dias inteiros na série do CMO, e o corte desses dias existe.
create or replace view corte_valorado as
select c.*, m.cmo, c.corte_mwh * m.cmo as valor_rs
from corte c
left join cmo m using (subsistema, inicio);

-- Janela comparável entre os três anos: a base solar começa em abril de 2024 e
-- dezembro de 2026 ainda não fechou.
create or replace view abril_a_novembro as
select *, year(inicio) as ano
from corte
where month(inicio) between 4 and 11;
