[English](README.en.md)

[![CI](https://github.com/amaral-code/cortes-energia-ons/actions/workflows/ci.yml/badge.svg)](https://github.com/amaral-code/cortes-energia-ons/actions/workflows/ci.yml)

# Energia jogada fora: cortes de eólica e solar no Brasil

> **Resposta curta:** em 2026, 21,6% da energia eólica e solar foi cortada. Uma bateria que só use essa
> energia se paga até **R$ 269 por kWh** instalado. Se todo ano fosse como 2024, o limite seria R$ 51.

O Brasil manda usinas eólicas e solares pararem mesmo com vento e sol. Este
projeto usa os dados oficiais do ONS (11,4 milhões de linhas, 276 usinas e
conjuntos, de janeiro de 2024 a dezembro de 2026) para responder quanto se
perde, por quê, quanto isso vale e **quanto se pode pagar por uma bateria que
aproveite essa energia**.

![Corte por motivo](figuras/1-motivos.png)

## Como explicar em 1 minuto

1. **Problema:** em 2026, até 20 de dezembro, 21,6% da energia que as usinas
   eólicas e solares poderiam gerar foi cortada: 38,3 TWh. Quem investe
   precisa saber se isso se resolve com linha de transmissão ou com bateria.
2. **Decisão:** separar o corte por motivo, medir quanto ele vale na hora em
   que acontece e calcular a receita de uma bateria que só usa energia cortada.
3. **Engenharia:** DuckDB lê 72 arquivos do ONS e monta o banco em cerca de
   5 segundos. São quatro checagens que param a carga, dez consultas em SQL e
   uma simulação de bateria (regra fixa contra programação linear).
4. **Prova:** 43 testes, com arquivos escritos à mão, erros plantados e
   consultas refeitas em pandas. O corte de 2025 dá 20,7%, ou 4,25 GW médios,
   os mesmos dois números que
   a [S&P Global](https://www.spglobal.com/energy/en/news-research/latest-news/energy-transition/051126-brazil-renewable-energy-investments-stall-on-curtailment-woes)
   publicou citando o ONS.
5. **O que deu errado:** a base tem duas colunas de "geração de referência", e
   a primeira versão usava a final quando ela existia. O corte de 2025 caía de
   37,2 para 36,2 TWh, e o de eólicas em outubro de 2026 encolhia 10%. O
   dicionário do ONS explica: a final serve só para o cálculo de ressarcimento.

## O que os dados mostram

Números de [RESPOSTAS.md](RESPOSTAS.md). Análise em
[docs/conclusoes.md](docs/conclusoes.md).

- **O problema mudou de natureza.** De abril a novembro de 2024, 40% do corte
  solar era por sobra de energia. No mesmo período de 2026, 91%. Linha de
  transmissão ajuda pouco quando falta quem consuma.
- **O salto foi risco, não crescimento.** Dos 12,2 TWh a mais de corte eólico
  entre 2024 e 2025, 9,7 vieram de uma taxa de corte maior e só 2,5 de mais
  energia disponível.
- **Boa parte valia quase nada para o sistema naquela hora.** Em 2026, 69% do
  corte aconteceu com o custo marginal abaixo de R$ 1 por MWh. Às 18h, o custo
  médio no Nordeste é R$ 318.
- **O Rio Grande do Norte concentra 32% do corte do país.** Doze dos 124 pontos
  de conexão somam 40%.
- **Só cerca de 10% do corte segue para o cálculo de ressarcimento.**

![Corte e preço por hora](figuras/2-por-hora.png)

## A decisão: quanto pagar por uma bateria

Uma bateria de 1 MW e 4 horas no Nordeste, carregada só com energia que seria
cortada, teria vendido no fim do dia:

| Ano | Ciclos por ano | Receita com regra fixa | Teto com previsão perfeita |
|---|---|---|---|
| 2024 | 80 | R$ 35 mil | R$ 48 mil |
| 2025 | 228 | R$ 221 mil | R$ 293 mil |
| 2026 | 302 | R$ 299 mil | R$ 348 mil |

A receita anual é o limite do custo anual, com a operação incluída. Para virar investimento, falta dizer que
anos vão se repetir:

| Se os próximos 15 anos forem como | Receita por ano | Investimento máximo |
|---|---|---|
| 2024 | R$ 35 mil | R$ 51 por kWh |
| **A média de 2024 a 2026** | **R$ 185 mil** | **R$ 269 por kWh** |
| 2026 | R$ 299 mil | R$ 435 por kWh |

**Eu usaria R$ 269 por kWh.** Pagar R$ 435 é apostar que o melhor ano da série se
repete por 15 anos. A conta supõe juros de 10%, 15 anos de vida, 85% da energia carregada de
volta à rede e operação de 4% do investimento por ano. Esse valor é o do
[NREL](https://atb.nlr.gov/electricity/2025/utility-scale_battery_storage), dos Estados Unidos, e já inclui
repor a capacidade que a bateria perde. Com juros de 8% ou 12%, o limite vai a R$ 295 ou R$ 247.
Sem custo de operação, seria R$ 351: a primeira versão destacava esse número, que era otimista.

- **Regra simples basta para começar.** Encher quando há corte e vender a partir
  das 18h captura 86% do teto em 2026. Começar às 17h ou às 17h30 daria quase o mesmo;
  às 19h, 13% a menos.
- **O negócio depende do ano.** A receita de 2024 não chegaria a um oitavo da de
  2026. Um contrato de longo prazo precisa olhar para isso.
- **Em 2024, quase tudo veio de poucos dias.** Os 10% melhores dias trouxeram 97% da receita. Em
  2025 e 2026, 26% e 33%.
- **Não resolve sozinha.** Seriam 10 GW para aproveitar 55% da sobra do Nordeste.

![Saturação](figuras/3-saturacao.png)

## Arquitetura

```mermaid
flowchart LR
    A[ONS<br/>72 arquivos parquet] -->|ETag mudou?| B[dados/bruto]
    B --> C[pouso<br/>só acerta os tipos]
    C --> D[(corte<br/>usina x meia hora)]
    C --> E[(cmo<br/>subsistema x meia hora)]
    D --> F{4 checagens<br/>que param a carga}
    F --> G[10 consultas]
    F --> H[bateria<br/>regra x ótimo]
    E --> G
    E --> H
    G --> I[RESPOSTAS.md]
    H --> I
```

## Técnicas

| Técnica | Onde |
| --- | --- |
| Decomposição de volume e risco que fecha com a variação | [consultas/03](consultas/03_decomposicao.sql) |
| Comparação de cada operador com os vizinhos da mesma meia hora (janela) | [consultas/07](consultas/07_operadores.sql) |
| Participação acumulada com janela sobre agregado | [consultas/06](consultas/06_concentracao.sql) |
| Leitura de arquivos com esquema que muda, com conversão estrita | [camadas/10_pouso.sql](camadas/10_pouso.sql) |
| Programação linear esparsa por dia | [bateria.py](bateria.py) |
| Download que só repete o que o servidor mudou (ETag) | [extrair/ons.py](extrair/ons.py) |

## Qualidade dos dados

- **O preço muda de tipo.** O CMO é número em 2024 e 2025 e texto em 2026. A
  conversão é estrita: se vier algo que não é número, a carga para.
- **Faltam 10 dias inteiros de CMO.** O corte desses dias entra no volume e fica
  fora do valor.
- **Diferença não é corte.** Somar toda a diferença entre referência e geração,
  sem olhar se houve ordem do ONS, inflaria o corte de 2026 em 22%.
- **A série solar começa em abril de 2024.** Por isso a comparação entre anos
  usa abril a novembro.
- **46 registros têm corte e nenhum motivo.** Ficam no total e fora da divisão
  por motivo.

## Como rodar

Precisa de Python 3.13 e uns 200 MB de disco para os dados.

```bash
python -m venv .venv
.venv/bin/pip install -r requirements.txt   # Windows: .venv/Scripts/pip
python extrair/ons.py                       # baixa 175 MB do ONS
python banco.py                             # monta e confere (~5 s)
pytest -q                                   # 43 testes
python responder.py                         # regera RESPOSTAS.md (~20 s)
python figuras.py                           # regera os gráficos
```

Sem baixar nada, `python responder.py --amostra` usa a amostra do repositório
(todas as usinas, no dia 15 de cada mês). É o que o CI faz.

O ONS regrava os meses recentes, então os números de 2026 podem mudar. A versão
usada aqui está em [dados/versoes.csv](dados/versoes.csv).

Uma vez por mês, o [GitHub Actions](.github/workflows/fonte.yml) baixa a série completa e roda
as checagens, para avisar se a fonte mudar de formato.

## Estrutura

```
extrair/     download do ONS e amostra
camadas/     leitura, tabela de cortes e visões
qualidade/   8 checagens, 4 delas param a carga
consultas/   10 perguntas, uma por arquivo
bateria.py   regra fixa, ótimo e saturação
tests/       arquivos à mão, erros plantados e conferência em pandas
docs/        decisões, conclusões e perguntas de entrevista
```

## Fonte

[Dados abertos do ONS](https://dados.ons.org.br): restrição de operação por
constrained-off de usinas eólicas e fotovoltaicas, e CMO semi-horário. Dados
públicos, sem informação pessoal.

## Treino

[docs/perguntas-de-entrevista.md](docs/perguntas-de-entrevista.md) tem as
perguntas que este projeto costuma gerar, com resposta.
