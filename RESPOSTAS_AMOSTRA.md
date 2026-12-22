# Respostas

Amostra: todas as usinas, só no dia 15 de cada mês. **Não cite estes números**: servem ao CI. Não edite à mão: regere com `python responder.py --amostra`.

## Qualidade dos dados

Linhas que cada checagem encontrou.

| checagem | linhas |
|---|---|
| `q01_duplicada` | 0 |
| `q02_apuracao_nao_fecha` | 0 |
| `q03_dia_incompleto` | 0 |
| `q04_valor_ausente` | 0 |
| `q05_corte_sem_motivo` | 0 |
| `q06_geracao_negativa` | 0 |
| `q07_dia_sem_cmo` | 0 |
| `q08_cmo_negativo` | 16 |

## 01 corte mensal

Pergunta: quanto da energia eólica e solar foi cortada em cada mês? Por que importa: é o indicador que investidor, gerador e regulador acompanham. Técnica: razão de somas (e não média de razões), pivô com FILTER.

[SQL](consultas/01_corte_mensal.sql)

| mês | eólica (GWh) | solar (GWh) | eólica (%) | solar (%) |
|---|---|---|---|---|
| 2024-01 | 0 |  | 0,0 |  |
| 2024-02 | 6 |  | 4,2 |  |
| 2024-03 | 0 |  | 0,0 |  |
| 2024-04 | 1 | 0 | 0,5 | 0,0 |
| 2024-05 | 6 | 3 | 1,7 | 3,6 |
| 2024-06 | 20 | 7 | 5,8 | 9,8 |
| 2024-07 | 50 | 13 | 12,1 | 15,1 |
| 2024-08 | 71 | 11 | 15,5 | 11,3 |
| 2024-09 | 89 | 32 | 20,9 | 32,4 |
| 2024-10 | 32 | 7 | 7,7 | 6,5 |
| 2024-11 | 69 | 17 | 14,5 | 20,4 |
| 2024-12 | 57 | 31 | 17,6 | 33,5 |
| 2025-01 | 0 | 0 | 0,0 | 0,4 |
| 2025-02 | 81 | 27 | 20,6 | 22,7 |
| 2025-03 | 6 | 11 | 2,3 | 9,4 |
| 2025-04 | 0 | 1 | 0,0 | 0,8 |
| 2025-05 | 130 | 30 | 28,7 | 30,3 |
| 2025-06 | 85 | 42 | 21,2 | 45,1 |
| 2025-07 | 84 | 26 | 19,1 | 24,9 |
| 2025-08 | 114 | 38 | 23,5 | 30,3 |
| 2025-09 | 149 | 31 | 26,2 | 24,5 |
| 2025-10 | 157 | 42 | 28,9 | 32,0 |
| 2025-11 | 189 | 70 | 36,4 | 45,7 |
| 2025-12 | 28 | 4 | 8,6 | 3,1 |
| 2026-01 | 107 | 29 | 25,5 | 20,1 |
| 2026-02 | 85 | 51 | 22,8 | 35,9 |
| 2026-03 | 10 | 64 | 14,1 | 51,2 |
| 2026-04 | 63 | 25 | 17,8 | 18,8 |
| 2026-05 | 6 | 3 | 2,3 | 2,2 |
| 2026-06 | 10 | 26 | 3,0 | 19,2 |
| 2026-07 | 139 | 42 | 25,8 | 33,4 |
| 2026-08 | 202 | 81 | 35,6 | 49,5 |
| 2026-09 | 111 | 63 | 23,4 | 36,1 |
| 2026-10 | 6 | 1 | 2,4 | 0,6 |
| 2026-11 | 44 | 35 | 20,1 | 27,9 |
| 2026-12 | 7 | 0 | 2,1 | 0,1 |

## 02 ano a ano

Pergunta: o corte está crescendo, e por qual motivo? Por que importa: linha de transmissão resolve CNF e REL; não resolve ENE, que é sobra de energia. Técnica: mesma janela (abril a novembro) nos três anos, participação por motivo.

[SQL](consultas/02_ano_a_ano.sql)

| fonte | ano | corte (TWh) | corte (%) | sobra de energia (%) | confiabilidade (%) | rede indisponível (%) |
|---|---|---|---|---|---|---|
| eólica | 2024 | 0,3 | 10,8 | 28,9 | 59,8 | 11,3 |
| eólica | 2025 | 0,9 | 25,4 | 60,4 | 34,2 | 5,4 |
| eólica | 2026 | 0,6 | 19,6 | 70,4 | 20,1 | 9,5 |
| solar | 2024 | 0,1 | 12,9 | 49,9 | 40,5 | 9,6 |
| solar | 2025 | 0,3 | 30,4 | 63,0 | 23,1 | 14,0 |
| solar | 2026 | 0,3 | 24,7 | 87,5 | 2,5 | 10,0 |

## 03 decomposicao

Pergunta: o corte cresceu porque há mais usinas e vento, ou porque cada MWh corre mais risco? Por que importa: o primeiro caso é tamanho do mercado; o segundo é piora do negócio. Técnica: decomposição no ponto médio (os dois efeitos somam exatamente a variação).

[SQL](consultas/03_decomposicao.sql)

| fonte | período | variação (TWh) | efeito volume (TWh) | efeito risco (TWh) |
|---|---|---|---|---|
| eólica | 2024 para 2025 | 0,57 | 0,08 | 0,49 |
| eólica | 2025 para 2026 | -0,33 | -0,13 | -0,19 |
| solar | 2024 para 2025 | 0,19 | 0,05 | 0,14 |
| solar | 2025 para 2026 | -0,0 | 0,05 | -0,06 |

## 04 por hora

Pergunta: em que hora a energia é jogada fora, e quanto ela valeria mais tarde? Por que importa: a distância entre a hora do corte e a hora cara é o negócio da bateria. Técnica: agregação por hora em 2026, CMO médio do Nordeste em subconsulta própria (juntar no fato pesaria o CMO pelo número de usinas).

[SQL](consultas/04_por_hora.sql)

| hora | eólica (GWh) | solar (GWh) | sobra de energia (%) | CMO do Nordeste (R$/MWh) |
|---|---|---|---|---|
| 0 | 13 | 0 |  | 180 |
| 1 | 11 | 0 |  | 161 |
| 2 | 10 | 0 |  | 152 |
| 3 | 9 | 0 |  | 152 |
| 4 | 8 | 0 |  | 152 |
| 5 | 7 | 0 |  | 161 |
| 6 | 11 | 2 | 11,0 | 134 |
| 7 | 34 | 25 | 70,6 | 45 |
| 8 | 56 | 46 | 76,1 | 21 |
| 9 | 77 | 57 | 80,5 | 18 |
| 10 | 81 | 65 | 84,7 | 21 |
| 11 | 78 | 65 | 84,8 | 45 |
| 12 | 75 | 61 | 85,4 | 51 |
| 13 | 65 | 47 | 86,9 | 75 |
| 14 | 52 | 31 | 85,5 | 87 |
| 15 | 44 | 15 | 79,9 | 90 |
| 16 | 34 | 5 | 72,0 | 147 |
| 17 | 16 | 0 | 54,7 | 286 |
| 18 | 12 | 0 | 15,0 | 371 |
| 19 | 18 | 0 |  | 367 |
| 20 | 22 | 0 |  | 350 |
| 21 | 22 | 0 |  | 341 |
| 22 | 20 | 0 |  | 279 |
| 23 | 17 | 0 |  | 210 |

## 05 por estado

Pergunta: onde o corte pesa mais? Por que importa: define onde um projeto novo nasce com risco maior. Técnica: participação no total com janela sobre agregado.

[SQL](consultas/05_por_estado.sql)

| UF | fonte | corte (GWh) | corte (%) | participação (%) |
|---|---|---|---|---|
| RN | eólica | 298 | 26,5 | 24,6 |
| BA | eólica | 277 | 17,8 | 22,9 |
| MG | solar | 180 | 26,9 | 14,9 |
| BA | solar | 75 | 30,7 | 6,2 |
| PI | eólica | 65 | 11,1 | 5,4 |
| CE | eólica | 53 | 24,4 | 4,3 |
| RS | eólica | 45 | 24,3 | 3,7 |
| PI | solar | 43 | 24,4 | 3,6 |
| CE | solar | 34 | 20,1 | 2,8 |
| RN | solar | 31 | 16,8 | 2,6 |
| PB | eólica | 28 | 10,6 | 2,3 |
| SP | solar | 24 | 31,0 | 2,0 |
| PE | solar | 20 | 21,1 | 1,6 |
| PE | eólica | 12 | 11,5 | 1,0 |
| MA | eólica | 8 | 12,0 | 0,7 |

## 06 concentracao

Pergunta: o corte está espalhado ou preso em poucos pontos da rede? Por que importa: se for concentrado, poucas obras (ou baterias) resolvem muito. Técnica: participação acumulada por ponto de conexão.

[SQL](consultas/06_concentracao.sql)

| posição | nome | UF | usinas | corte (GWh) | participação (%) | acumulado (%) |
|---|---|---|---|---|---|---|
| 1 | J. CAMARA III - 500 kV (A) | RN | 11 | 54 | 4,4 | 4,4 |
| 2 | JANAUBA 3500kVA | MG | 2 | 52 | 4,3 | 8,7 |
| 3 | MONTE VERDE500kVA | RN | 4 | 51 | 4,2 | 12,9 |
| 4 | ACU III500kVA | RN | 5 | 47 | 3,9 | 16,8 |
| 5 | GENTIO OURO II230kVA | BA | 3 | 46 | 3,8 | 20,6 |
| 6 | OUROLANDIA II - 230 kV (A) | BA | 5 | 41 | 3,4 | 23,9 |
| 7 | CEARA MIRIM 2500kVA | RN | 2 | 36 | 3,0 | 26,9 |
| 8 | ARINOS 2500kVA | MG | 2 | 35 | 2,9 | 29,8 |
| 9 | MORRO CHAPEU2 - 230 kV (A) | BA | 7 | 34 | 2,8 | 32,6 |
| 10 | SANTA LUZIA II500kVA | PB | 8 | 28 | 2,3 | 34,9 |
| 11 | SOL DO SERTÃO500kVA | BA | 2 | 26 | 2,2 | 37,1 |
| 12 | PECEM II - 230 kV (A) | CE | 8 | 26 | 2,2 | 39,3 |

## 07 operadores

Pergunta: algum operador é mais cortado do que os vizinhos na mesma situação? Por que importa: separa azar de localização e fonte de um problema do próprio ativo. Técnica: taxa esperada = taxa da mesma fonte e UF na mesma meia hora (janela), comparada à real.

[SQL](consultas/07_operadores.sql)

| operador | potencial (GWh) | corte (%) | esperado (%) | excesso (p.p.) |
|---|---|---|---|---|
| CPFL ENERGIAS | 122 | 30,0 | 27,0 | 3,0 |
| CGN BRASIL | 159 | 22,5 | 19,6 | 2,9 |
| CHAPADA BRANCA | 163 | 22,5 | 19,9 | 2,7 |
| VISUS ENGENHARIA | 88 | 28,4 | 26,1 | 2,3 |
| COPEL-GT | 109 | 30,7 | 28,5 | 2,2 |
| ELERA RENOVAVEIS | 235 | 24,0 | 22,1 | 1,9 |
| SIMM | 402 | 21,6 | 19,7 | 1,9 |
| AUREN OPERAÇÕES | 457 | 19,8 | 18,1 | 1,7 |
| EDP BRASIL | 142 | 25,9 | 24,2 | 1,7 |
| STATKRAFT | 182 | 22,0 | 21,5 | 0,6 |
| ENEL | 575 | 17,3 | 17,2 | 0,1 |
| ENGIE | 478 | 21,1 | 21,0 | 0,1 |
| COBRA BRASIL | 62 | 19,8 | 19,8 | 0,0 |
| COTESA | 509 | 18,8 | 19,4 | -0,6 |
| NEO REN | 157 | 13,9 | 14,8 | -0,9 |
| CVER | 460 | 17,7 | 18,8 | -1,1 |
| IQONY | 318 | 22,5 | 23,9 | -1,4 |
| QAIR BRASIL | 70 | 23,6 | 25,0 | -1,4 |
| VOLTALIA | 441 | 19,9 | 24,4 | -4,5 |
| ECHOENERGIA | 179 | 17,3 | 22,6 | -5,3 |
| PEDRA BRANCA | 58 | 13,2 | 19,0 | -5,8 |

## 08 valor

Pergunta: quanto vale a energia cortada? Por que importa: o gerador pode perder a receita do contrato; o sistema perde só o CMO, que na hora do corte costuma ser perto de zero. Confundir os dois infla a conta. Técnica: média ponderada pelo corte, parcela com CMO abaixo de R$ 1, cobertura do preço.

[SQL](consultas/08_valor.sql)

| ano | corte (TWh) | com CMO (%) | valor no CMO (R$ bi) | CMO na hora do corte (R$/MWh) | cortado com CMO quase zero (%) |
|---|---|---|---|---|---|
| 2024 | 0,5 | 100,0 | 0,04 | 85 | 36,3 |
| 2025 | 1,3 | 100,0 | 0,11 | 85 | 43,7 |
| 2026 | 1,2 | 100,0 | 0,08 | 63 | 63,8 |

## 09 ressarcimento

Pergunta: que parte do corte segue para o cálculo de ressarcimento? Por que importa: pelo dicionário do ONS, só REL vai à CCEE para apurar o encargo de constrained-off. Técnica: a referência final (com as regras de apuração do ONS) só tem sentido nas linhas REL.

[SQL](consultas/09_ressarcimento.sql)

| ano | corte (GWh) | REL (GWh) | REL após as regras (GWh) | parcela do corte (%) |
|---|---|---|---|---|
| 2024 | 520 | 53 | 37 | 7,2 |
| 2025 | 1345 | 115 | 100 | 7,5 |
| 2026 | 1210 | 115 | 109 | 9,0 |

## 10 diferenca sem ordem

Pergunta: quanto o corte seria inflado se toda diferença entre referência e geração contasse? Por que importa: é o erro mais fácil de cometer com esta base. Técnica: compara a apuração oficial com a conta ingênua.

[SQL](consultas/10_diferenca_sem_ordem.sql)

| ano | corte oficial (TWh) | diferença sem ordem (TWh) | inflaria em (%) |
|---|---|---|---|
| 2024 | 0,5 | 0,1 | 23,1 |
| 2025 | 1,3 | 0,2 | 17,2 |
| 2026 | 1,2 | 0,3 | 26,7 |

## 11 receita da bateria

Pergunta: quanto 1 MW de bateria de 4 horas no Nordeste ganharia por ano só com energia que seria cortada? Valores em R$ mil por MW, levados para 365 dias. O investimento máximo supõe juros de 10% ao ano, 15 anos de vida e operação de 4% do investimento ao ano, já com a reposição de capacidade.

[Código](bateria.py)

| ano | dias avaliados | dias com sobra (%) | ciclos por ano | preço de venda (R$/MWh) | receita regra (R$ mil por MW) | receita ótima (R$ mil por MW) | investimento máximo (R$ por kWh) |
|---|---|---|---|---|---|---|---|
| 2024 | 12 | 33,3 | 94 | 162 | 61 | 82 | 89 |
| 2025 | 12 | 66,7 | 229 | 240 | 220 | 278 | 321 |
| 2026 | 12 | 58,3 | 213 | 229 | 195 | 230 | 284 |

Quanto pagar depende dos anos que se espera repetir. Investimento máximo em R$ por kWh, com três taxas de juros:

| cenário | receita (R$ mil por MW) | com juros de 8% | com juros de 10% | com juros de 12% | sem operação, juros de 10% |
|---|---|---|---|---|---|
| todo ano como 2024 | 61 | 97 | 89 | 82 | 116 |
| média de 2024 a 2026 | 159 | 253 | 231 | 212 | 302 |
| média de 2025 e 2026 | 207 | 330 | 302 | 277 | 394 |
| todo ano como 2026 | 195 | 310 | 284 | 260 | 370 |

E com outros custos? Mesma receita média, juros de 10%:

| hipótese | investimento máximo (R$ por kWh) |
|---|---|
| sem operação nem desgaste | 302 |
| operação de 2,5% ao ano | 253 |
| operação de 4% ao ano (usada) | 231 |
| operação de 2% e desgaste de 2% ao ano | 236 |
| operação de 4% e desgaste de 2% ao ano | 209 |

A receita depende de poucos dias?

| ano | dias com receita | receita dos 10% melhores dias (%) |
|---|---|---|
| 2024 | 4 | 81 |
| 2025 | 8 | 20 |
| 2026 | 7 | 26 |

E se a venda começasse em outra hora? Receita da regra fixa em R$ mil por MW:

| venda a partir de | 2024 (R$ mil por MW) | 2025 (R$ mil por MW) | 2026 (R$ mil por MW) |
|---|---|---|---|
| 17h | 61 | 224 | 194 |
| 17h30 | 61 | 222 | 196 |
| 18h | 61 | 220 | 195 |
| 18h30 | 61 | 218 | 191 |
| 19h | 60 | 215 | 187 |

## 12 saturação

Pergunta: quantos GW de bateria seriam necessários para acabar com a sobra do Nordeste em 2026?

[Código](bateria.py)

| potência (GW) | sobra aproveitada (%) | entregue (TWh) | ciclos por ano |
|---|---|---|---|
| 1 | 5,2 | 0,03 | 213 |
| 2 | 10,4 | 0,06 | 213 |
| 5 | 25,9 | 0,14 | 213 |
| 10 | 50,7 | 0,27 | 208 |
| 15 | 67,7 | 0,37 | 185 |
| 20 | 81,1 | 0,44 | 166 |
