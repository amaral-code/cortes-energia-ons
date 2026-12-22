-- Pergunta: em que hora a energia é jogada fora, e quanto ela valeria mais tarde?
-- Por que importa: a distância entre a hora do corte e a hora cara é o negócio da bateria.
-- Técnica: agregação por hora em 2026, CMO médio do Nordeste em subconsulta própria
-- (juntar no fato pesaria o CMO pelo número de usinas).
with preco as (
    select hour(inicio) as hora, avg(cmo) as cmo
    from cmo
    where subsistema = 'NE' and year(inicio) = 2026
    group by 1
)
select
    hour(inicio)                                                                       as hora,
    round(sum(corte_mwh) filter (fonte = 'eólica') / 1000)::int                        as eolica_gwh,
    round(coalesce(sum(corte_mwh) filter (fonte = 'solar'), 0) / 1000)::int            as solar_gwh,
    round(100 * sum(corte_mwh) filter (motivo = 'ENE') / sum(corte_mwh), 1)            as sobra_de_energia_pct,
    round(any_value(p.cmo), 0)::int                                                    as cmo_nordeste
from corte
join preco p on p.hora = hour(inicio)
where year(inicio) = 2026
group by 1
order by 1;
