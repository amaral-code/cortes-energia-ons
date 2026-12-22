# Respostas

Série completa do ONS, com os arquivos listados em [dados/versoes.csv](dados/versoes.csv). Não edite à mão: regere com `python responder.py`.

## Qualidade dos dados

Linhas que cada checagem encontrou.

| checagem | linhas |
|---|---|
| `q01_duplicada` | 0 |
| `q02_apuracao_nao_fecha` | 0 |
| `q03_dia_incompleto` | 0 |
| `q04_valor_ausente` | 0 |
| `q05_corte_sem_motivo` | 46 |
| `q06_geracao_negativa` | 46 |
| `q07_dia_sem_cmo` | 10 |
| `q08_cmo_negativo` | 348 |

## 01 corte mensal

Pergunta: quanto da energia eólica e solar foi cortada em cada mês? Por que importa: é o indicador que investidor, gerador e regulador acompanham. Técnica: razão de somas (e não média de razões), pivô com FILTER.

[SQL](consultas/01_corte_mensal.sql)

| mês | eólica (GWh) | solar (GWh) | eólica (%) | solar (%) |
|---|---|---|---|---|
| 2024-01 | 34 |  | 0,6 |  |
| 2024-02 | 190 |  | 3,1 |  |
| 2024-03 | 108 |  | 2,1 |  |
| 2024-04 | 96 | 63 | 1,6 | 2,9 |
| 2024-05 | 376 | 194 | 4,2 | 8,4 |
| 2024-06 | 791 | 272 | 7,8 | 12,3 |
| 2024-07 | 1306 | 395 | 11,0 | 16,0 |
| 2024-08 | 1843 | 458 | 13,9 | 16,2 |
| 2024-09 | 2078 | 628 | 15,5 | 20,6 |
| 2024-10 | 1094 | 403 | 9,5 | 13,1 |
| 2024-11 | 841 | 343 | 8,0 | 11,5 |
| 2024-12 | 790 | 498 | 8,0 | 15,6 |
| 2025-01 | 549 | 387 | 9,0 | 12,3 |
| 2025-02 | 2515 | 832 | 26,0 | 25,1 |
| 2025-03 | 898 | 696 | 9,9 | 19,2 |
| 2025-04 | 623 | 514 | 8,0 | 15,8 |
| 2025-05 | 1733 | 895 | 14,4 | 27,4 |
| 2025-06 | 1676 | 881 | 13,9 | 28,2 |
| 2025-07 | 2368 | 1041 | 17,9 | 30,8 |
| 2025-08 | 3139 | 1393 | 21,8 | 36,7 |
| 2025-09 | 3721 | 1363 | 23,8 | 35,1 |
| 2025-10 | 4838 | 1346 | 29,8 | 32,5 |
| 2025-11 | 2542 | 990 | 22,9 | 25,5 |
| 2025-12 | 1613 | 662 | 16,1 | 16,8 |
| 2026-01 | 2458 | 747 | 22,8 | 19,0 |
| 2026-02 | 504 | 345 | 8,9 | 10,3 |
| 2026-03 | 850 | 865 | 12,4 | 21,4 |
| 2026-04 | 1421 | 1044 | 16,2 | 25,7 |
| 2026-05 | 2088 | 1152 | 18,2 | 28,6 |
| 2026-06 | 1774 | 999 | 15,9 | 26,0 |
| 2026-07 | 3091 | 1268 | 23,3 | 29,7 |
| 2026-08 | 4022 | 1595 | 26,7 | 32,8 |
| 2026-09 | 3459 | 1655 | 25,1 | 33,3 |
| 2026-10 | 2673 | 1448 | 21,9 | 28,9 |
| 2026-11 | 1922 | 1224 | 18,3 | 26,3 |
| 2026-12 | 1133 | 568 | 15,0 | 17,0 |

## 02 ano a ano

Pergunta: o corte está crescendo, e por qual motivo? Por que importa: linha de transmissão resolve CNF e REL; não resolve ENE, que é sobra de energia. Técnica: mesma janela (abril a novembro) nos três anos, participação por motivo.

[SQL](consultas/02_ano_a_ano.sql)

| fonte | ano | corte (TWh) | corte (%) | sobra de energia (%) | confiabilidade (%) | rede indisponível (%) |
|---|---|---|---|---|---|---|
| eólica | 2024 | 8,4 | 9,8 | 24,2 | 65,7 | 10,2 |
| eólica | 2025 | 20,6 | 20,1 | 55,8 | 39,6 | 4,6 |
| eólica | 2026 | 20,4 | 21,3 | 66,1 | 21,8 | 12,1 |
| solar | 2024 | 2,8 | 13,1 | 40,0 | 49,1 | 10,9 |
| solar | 2025 | 8,4 | 29,3 | 67,1 | 26,4 | 6,5 |
| solar | 2026 | 10,4 | 29,1 | 91,2 | 2,6 | 6,2 |

## 03 decomposicao

Pergunta: o corte cresceu porque há mais usinas e vento, ou porque cada MWh corre mais risco? Por que importa: o primeiro caso é tamanho do mercado; o segundo é piora do negócio. Técnica: decomposição no ponto médio (os dois efeitos somam exatamente a variação).

[SQL](consultas/03_decomposicao.sql)

| fonte | período | variação (TWh) | efeito volume (TWh) | efeito risco (TWh) |
|---|---|---|---|---|
| eólica | 2024 para 2025 | 12,22 | 2,52 | 9,69 |
| eólica | 2025 para 2026 | -0,19 | -1,3 | 1,11 |
| solar | 2024 para 2025 | 5,67 | 1,61 | 4,06 |
| solar | 2025 para 2026 | 1,96 | 2,04 | -0,08 |

## 04 por hora

Pergunta: em que hora a energia é jogada fora, e quanto ela valeria mais tarde? Por que importa: a distância entre a hora do corte e a hora cara é o negócio da bateria. Técnica: agregação por hora em 2026, CMO médio do Nordeste em subconsulta própria (juntar no fato pesaria o CMO pelo número de usinas).

[SQL](consultas/04_por_hora.sql)

| hora | eólica (GWh) | solar (GWh) | sobra de energia (%) | CMO do Nordeste (R$/MWh) |
|---|---|---|---|---|
| 0 | 457 | 0 | 0,0 | 167 |
| 1 | 417 | 0 | 0,0 | 154 |
| 2 | 393 | 0 | 0,0 | 147 |
| 3 | 360 | 0 | 0,0 | 142 |
| 4 | 328 | 0 | 0,0 | 146 |
| 5 | 322 | 2 | 2,8 | 155 |
| 6 | 572 | 171 | 41,2 | 136 |
| 7 | 1333 | 888 | 66,1 | 85 |
| 8 | 2088 | 1455 | 78,0 | 51 |
| 9 | 2562 | 1825 | 86,5 | 37 |
| 10 | 2624 | 2013 | 90,0 | 36 |
| 11 | 2473 | 1933 | 91,0 | 39 |
| 12 | 2367 | 1857 | 92,2 | 39 |
| 13 | 2027 | 1394 | 90,6 | 56 |
| 14 | 1600 | 857 | 84,6 | 74 |
| 15 | 1254 | 410 | 74,3 | 113 |
| 16 | 837 | 101 | 60,5 | 160 |
| 17 | 406 | 4 | 40,0 | 220 |
| 18 | 321 | 0 | 10,2 | 318 |
| 19 | 433 | 0 | 2,5 | 291 |
| 20 | 552 | 0 | 0,8 | 256 |
| 21 | 591 | 0 | 1,0 | 232 |
| 22 | 565 | 0 | 0,2 | 195 |
| 23 | 513 | 0 | 0,0 | 177 |

## 05 por estado

Pergunta: onde o corte pesa mais? Por que importa: define onde um projeto novo nasce com risco maior. Técnica: participação no total com janela sobre agregado.

[SQL](consultas/05_por_estado.sql)

| UF | fonte | corte (GWh) | corte (%) | participação (%) |
|---|---|---|---|---|
| RN | eólica | 11.115 | 30,2 | 29,0 |
| BA | eólica | 7314 | 16,2 | 19,1 |
| MG | solar | 4873 | 25,0 | 12,7 |
| PI | eólica | 2208 | 12,7 | 5,8 |
| BA | solar | 2195 | 30,3 | 5,7 |
| CE | eólica | 1692 | 24,8 | 4,4 |
| PI | solar | 1470 | 27,0 | 3,8 |
| RN | solar | 1303 | 25,0 | 3,4 |
| RS | eólica | 1227 | 23,1 | 3,2 |
| CE | solar | 1171 | 22,5 | 3,1 |
| PB | eólica | 1067 | 12,0 | 2,8 |
| PE | solar | 700 | 24,3 | 1,8 |
| SP | solar | 685 | 29,6 | 1,8 |
| PE | eólica | 394 | 12,1 | 1,0 |
| PB | solar | 256 | 19,8 | 0,7 |

## 06 concentracao

Pergunta: o corte está espalhado ou preso em poucos pontos da rede? Por que importa: se for concentrado, poucas obras (ou baterias) resolvem muito. Técnica: participação acumulada por ponto de conexão.

[SQL](consultas/06_concentracao.sql)

| posição | nome | UF | usinas | corte (GWh) | participação (%) | acumulado (%) |
|---|---|---|---|---|---|---|
| 1 | J. CAMARA III - 500 kV (A) | RN | 11 | 2142 | 5,6 | 5,6 |
| 2 | MONTE VERDE500kVA | RN | 4 | 1952 | 5,1 | 10,7 |
| 3 | ACU III500kVA | RN | 5 | 1918 | 5,0 | 15,7 |
| 4 | JANAUBA 3500kVA | MG | 2 | 1300 | 3,4 | 19,1 |
| 5 | GENTIO OURO II230kVA | BA | 3 | 1243 | 3,2 | 22,3 |
| 6 | CEARA MIRIM 2500kVA | RN | 2 | 1108 | 2,9 | 25,2 |
| 7 | SANTA LUZIA II500kVA | PB | 8 | 1068 | 2,8 | 28,0 |
| 8 | J. CAMARA II - 230 kV (A) | RN | 6 | 1003 | 2,6 | 30,6 |
| 9 | ARINOS 2500kVA | MG | 2 | 996 | 2,6 | 33,2 |
| 10 | J. CAMARA III230kVA | RN | 3 | 922 | 2,4 | 35,6 |
| 11 | OUROLANDIA II - 230 kV (A) | BA | 5 | 866 | 2,3 | 37,9 |
| 12 | MORRO CHAPEU2 - 230 kV (A) | BA | 7 | 800 | 2,1 | 40,0 |

## 07 operadores

Pergunta: algum operador é mais cortado do que os vizinhos na mesma situação? Por que importa: separa azar de localização e fonte de um problema do próprio ativo. Técnica: taxa esperada = taxa da mesma fonte e UF na mesma meia hora (janela), comparada à real.

[SQL](consultas/07_operadores.sql)

| operador | potencial (GWh) | corte (%) | esperado (%) | excesso (p.p.) |
|---|---|---|---|---|
| CPFL ENERGIAS | 3978 | 34,7 | 30,1 | 4,6 |
| CGN BRASIL | 4706 | 24,6 | 20,6 | 4,1 |
| CHAPADA BRANCA | 4866 | 24,2 | 20,6 | 3,6 |
| VISUS ENGENHARIA | 2573 | 27,3 | 23,9 | 3,4 |
| COPEL-GT | 3603 | 35,5 | 32,4 | 3,1 |
| STATKRAFT | 5512 | 24,5 | 21,4 | 3,1 |
| EDP BRASIL | 4451 | 30,4 | 27,6 | 2,8 |
| SIMM | 12.247 | 22,2 | 20,2 | 2,0 |
| AUREN OPERAÇÕES | 14.067 | 21,1 | 19,3 | 1,8 |
| ELERA RENOVAVEIS | 7072 | 23,2 | 21,5 | 1,7 |
| ENGIE | 13.954 | 21,7 | 21,6 | 0,1 |
| ENEL | 16.930 | 17,2 | 17,3 | -0,1 |
| COBRA BRASIL | 1992 | 25,0 | 25,3 | -0,3 |
| COTESA | 15.434 | 17,4 | 17,9 | -0,5 |
| NEO REN | 4861 | 16,0 | 16,7 | -0,7 |
| IQONY | 9048 | 22,5 | 23,2 | -0,8 |
| QAIR BRASIL | 2191 | 25,3 | 27,2 | -1,9 |
| CVER | 14.316 | 16,6 | 20,3 | -3,6 |
| VOLTALIA | 13.658 | 21,0 | 25,8 | -4,9 |
| ECHOENERGIA | 5711 | 17,5 | 24,3 | -6,8 |

## 08 valor

Pergunta: quanto vale a energia cortada? Por que importa: o gerador pode perder a receita do contrato; o sistema perde só o CMO, que na hora do corte costuma ser perto de zero. Confundir os dois infla a conta. Técnica: média ponderada pelo corte, parcela com CMO abaixo de R$ 1, cobertura do preço.

[SQL](consultas/08_valor.sql)

| ano | corte (TWh) | com CMO (%) | valor no CMO (R$ bi) | CMO na hora do corte (R$/MWh) | cortado com CMO quase zero (%) |
|---|---|---|---|---|---|
| 2024 | 12,8 | 98,0 | 0,96 | 77 | 44,0 |
| 2025 | 37,2 | 99,8 | 3,22 | 87 | 46,2 |
| 2026 | 38,3 | 97,9 | 1,7 | 45 | 69,0 |

## 09 ressarcimento

Pergunta: que parte do corte segue para o cálculo de ressarcimento? Por que importa: pelo dicionário do ONS, só REL vai à CCEE para apurar o encargo de constrained-off. Técnica: a referência final (com as regras de apuração do ONS) só tem sentido nas linhas REL.

[SQL](consultas/09_ressarcimento.sql)

| ano | corte (GWh) | REL (GWh) | REL após as regras (GWh) | parcela do corte (%) |
|---|---|---|---|---|
| 2024 | 12.802 | 1218 | 836 | 6,5 |
| 2025 | 37.217 | 4849 | 3808 | 10,2 |
| 2026 | 38.304 | 4199 | 3972 | 10,4 |

## 10 diferenca sem ordem

Pergunta: quanto o corte seria inflado se toda diferença entre referência e geração contasse? Por que importa: é o erro mais fácil de cometer com esta base. Técnica: compara a apuração oficial com a conta ingênua.

[SQL](consultas/10_diferenca_sem_ordem.sql)

| ano | corte oficial (TWh) | diferença sem ordem (TWh) | inflaria em (%) |
|---|---|---|---|
| 2024 | 12,8 | 4,4 | 34,4 |
| 2025 | 37,2 | 6,6 | 17,6 |
| 2026 | 38,3 | 8,6 | 22,4 |

## 11 receita da bateria

Pergunta: quanto 1 MW de bateria de 4 horas no Nordeste ganharia por ano só com energia que seria cortada? Valores em R$ mil por MW, levados para 365 dias. O investimento máximo supõe juros de 10% ao ano, 15 anos de vida e operação de 4% do investimento ao ano, já com a reposição de capacidade.

[Código](bateria.py)

| ano | dias avaliados | dias com sobra (%) | ciclos por ano | preço de venda (R$/MWh) | receita regra (R$ mil por MW) | receita ótima (R$ mil por MW) | investimento máximo (R$ por kWh) |
|---|---|---|---|---|---|---|---|
| 2024 | 362 | 23,5 | 80 | 109 | 35 | 48 | 51 |
| 2025 | 364 | 63,7 | 228 | 242 | 221 | 293 | 322 |
| 2026 | 349 | 84,2 | 302 | 247 | 299 | 348 | 435 |

Quanto pagar depende dos anos que se espera repetir. Investimento máximo em R$ por kWh, com três taxas de juros:

| cenário | receita (R$ mil por MW) | com juros de 8% | com juros de 10% | com juros de 12% | sem operação, juros de 10% |
|---|---|---|---|---|---|
| todo ano como 2024 | 35 | 56 | 51 | 47 | 67 |
| média de 2024 a 2026 | 185 | 295 | 269 | 247 | 351 |
| média de 2025 e 2026 | 260 | 414 | 379 | 348 | 494 |
| todo ano como 2026 | 299 | 476 | 435 | 399 | 568 |

E com outros custos? Mesma receita média, juros de 10%:

| hipótese | investimento máximo (R$ por kWh) |
|---|---|
| sem operação nem desgaste | 351 |
| operação de 2,5% ao ano | 295 |
| operação de 4% ao ano (usada) | 269 |
| operação de 2% e desgaste de 2% ao ano | 275 |
| operação de 4% e desgaste de 2% ao ano | 243 |

A receita depende de poucos dias?

| ano | dias com receita | receita dos 10% melhores dias (%) |
|---|---|---|
| 2024 | 84 | 97 |
| 2025 | 230 | 26 |
| 2026 | 293 | 33 |

E se a venda começasse em outra hora? Receita da regra fixa em R$ mil por MW:

| venda a partir de | 2024 (R$ mil por MW) | 2025 (R$ mil por MW) | 2026 (R$ mil por MW) |
|---|---|---|---|
| 17h | 35 | 224 | 299 |
| 17h30 | 35 | 223 | 301 |
| 18h | 35 | 221 | 299 |
| 18h30 | 35 | 218 | 282 |
| 19h | 34 | 215 | 259 |

## 12 saturação

Pergunta: quantos GW de bateria seriam necessários para acabar com a sobra do Nordeste em 2026?

[Código](bateria.py)

| potência (GW) | sobra aproveitada (%) | entregue (TWh) | ciclos por ano |
|---|---|---|---|
| 1 | 6,5 | 1,15 | 301 |
| 2 | 12,9 | 2,29 | 300 |
| 5 | 31,1 | 5,53 | 289 |
| 10 | 55,0 | 9,78 | 256 |
| 15 | 71,7 | 12,76 | 222 |
| 20 | 82,9 | 14,75 | 193 |
