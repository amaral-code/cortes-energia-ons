-- Uma linha por usina (ou conjunto) e meia hora. MW médio vira MWh: divide por 2.
--
-- corte_mwh é a "Geração Não Realizada Apurada" do ONS: referência menos geração
-- verificada, mínimo zero, só quando houve ordem de limitação. A diferença entre
-- referência e geração SEM ordem do ONS não é corte: é vento que faltou, usina
-- parada ou erro da estimativa. Ela fica em diferenca_sem_ordem_mwh, à parte.
create or replace table corte as
select
    din_instante                                               as inicio,
    id_ons                                                     as usina,
    nom_usina                                                  as nome,
    case fonte when 'eolica' then 'eólica' else 'solar' end    as fonte,
    id_estado                                                  as uf,
    id_subsistema                                              as subsistema,
    id_pontoconexao                                            as ponto,
    nom_pontoconexao                                           as nome_ponto,
    nom_agenteoperador                                         as operador,
    cod_razaorestricao                                         as motivo,
    cod_origemrestricao                                        as origem,
    val_geracao / 2                                            as geracao_mwh,
    val_geracaoreferencia / 2                                  as referencia_mwh,
    val_geracaoreferenciafinal / 2                             as referencia_final_mwh,
    coalesce(val_geracaonaorealizadaapurada, 0) / 2            as corte_mwh,
    case when val_geracaonaorealizadaapurada is null
         then greatest(val_geracaoreferencia - val_geracao, 0) / 2
         else 0 end                                            as diferenca_sem_ordem_mwh
from pouso_corte;
