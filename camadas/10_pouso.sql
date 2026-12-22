-- Lê os arquivos do ONS sem mudar valor nenhum, só o tipo.
-- union_by_name: a ordem e o conjunto de colunas variam entre os meses.
-- val_cmo: é número em 2024 e 2025 e texto em 2026. O cast é estrito de propósito:
-- se um dia vier algo que não é número, a carga para em vez de virar nulo.
create or replace view pouso_corte as
select *, regexp_extract(filename, '(eolica|fotovoltaica)') as fonte
from read_parquet(
    ['{pasta}/eolica_*.parquet', '{pasta}/fotovoltaica_*.parquet'],
    union_by_name = true, filename = true
);

create or replace table cmo as
select id_subsistema as subsistema, din_instante as inicio, val_cmo::double as cmo
from read_parquet('{pasta}/cmo_*.parquet', union_by_name = true);
