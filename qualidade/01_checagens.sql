-- Cada checagem é uma visão com as linhas suspeitas. As marcadas com "deve ser zero"
-- param a carga; as outras são características da base que o README explica.

-- deve ser zero: a mesma usina duas vezes na mesma meia hora
create or replace view q01_duplicada as
select usina, inicio, count(*) as vezes from corte group by all having count(*) > 1;

-- deve ser zero: a apuração do ONS tem que ser referência menos geração, mínimo zero
create or replace view q02_apuracao_nao_fecha as
select * from corte
where motivo is not null
  and abs(corte_mwh - greatest(referencia_mwh - geracao_mwh, 0)) > 0.01;

-- deve ser zero: mês com meia hora faltando para uma usina que aparece no dia inteiro
create or replace view q03_dia_incompleto as
select usina, inicio::date as dia, count(*) as meias_horas
from corte group by all having count(*) not in (48);

-- deve ser zero: geração ou referência ausente
create or replace view q04_valor_ausente as
select * from corte where geracao_mwh is null or referencia_mwh is null;

create or replace view q05_corte_sem_motivo as
select * from corte where corte_mwh > 0 and motivo is null;

create or replace view q06_geracao_negativa as
select * from corte where geracao_mwh < 0;

create or replace view q07_dia_sem_cmo as
select distinct inicio::date as dia
from corte c where not exists (select 1 from cmo m where m.subsistema = c.subsistema and m.inicio = c.inicio);

create or replace view q08_cmo_negativo as
select * from cmo where cmo < 0;
