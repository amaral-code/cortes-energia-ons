# Conclusões

Números de [RESPOSTAS.md](../RESPOSTAS.md). Os de 2026 vão até 20 de dezembro.

## 1. O corte dobrou e trocou de causa

De abril a novembro, a eólica passou de 9,8% de corte em 2024 para 21,3% em
2026, e a solar de 13,1% para 29,1%.

O motivo é o que muda a solução:

- **Confiabilidade (CNF)** e **rede indisponível (REL)** são limites da rede.
  Uma linha nova ajuda.
- **Sobra de energia (ENE)** é geração sem consumo. A linha não cria consumidor.

Em 2024, a sobra respondia por 24% do corte eólico e 40% do solar. Em 2026,
66% e 91%.

**Implicação:** um plano baseado só em transmissão ataca uma parte cada vez
menor do problema.

## 2. Cada MWh corre mais risco

Entre 2024 e 2025, o corte eólico cresceu 12,2 TWh: 2,5 porque havia mais energia
disponível e 9,7 porque a taxa subiu. Na solar, 1,6 e 4,1.

De 2025 para 2026 a taxa quase parou de subir (20,1% para 21,3% na eólica). A solar cresceu 2,0 TWh em corte só
porque há mais energia disponível. É estabilização em nível alto, não melhora.

**Implicação:** o modelo financeiro de uma usina feito com o corte de 2024
subestima o risco pela metade.

## 3. Prejuízo do gerador não é prejuízo do sistema

A energia cortada em 2026 valia R$ 1,7 bilhão pelo custo marginal (CMO) da hora
do corte, em média R$ 45 por MWh. E 69% dela foi cortada com CMO abaixo de R$ 1.

A consultoria Volt Robotics, [segundo a Agência iNFRA](https://agenciainfra.com/blog/agentes-tem-prejuizo-de-r-65-bi-por-curtailment-em-2025-diz-estudo/),
fala em R$ 6,5 bilhões para 2025, e a conta deste projeto
para aquele ano dá R$ 3,2 bilhões. As duas podem estar certas, porque medem
coisas diferentes: o que o gerador deixa de receber e o que o sistema deixou de
economizar.

**Implicação:** antes de discutir quem paga, é preciso dizer qual das duas
contas está na mesa.

## 4. Lugar importa mais do que operador

O Rio Grande do Norte tem 32% do corte nacional; o Nordeste inteiro, 81%.
Doze pontos de conexão, de 124, somam 40%.

A Copel tem corte de 35,5%, bem acima da Auren (21,1%). Mas usinas da mesma
fonte e do mesmo estado, na mesma meia hora, teriam 32,4% e 19,3%. A maior parte
da diferença é onde e o que cada uma gera.

O que sobra depois da comparação vai de −6,8 a +4,6 pontos. Isso é ponto de
partida para investigar, não veredito: dentro de um mesmo estado há pontos da
rede muito diferentes.

## 5. A bateria: receita real, mas instável

Com a regra fixa, 1 MW de 4 horas renderia R$ 299 mil em 2026, contra R$ 221 mil
em 2025 e R$ 35 mil em 2024.

- A receita existe por causa de dois fatores juntos: sobra em 84% dos dias e
  preço alto à noite. Em 2024 havia sobra em 24% dos dias.
- Prever o preço com perfeição somaria 16% à receita de 2026. É o máximo que um
  modelo sofisticado poderia acrescentar à regra simples.
- Os primeiros 5 GW fazem 289 ciclos por ano. Com 20 GW, a frota toda faz 193.
- Em 2024, os 10% melhores dias trouxeram 97% da receita. Em 2025 e 2026, 26% e 33%.
- O investimento máximo vai de R$ 51 por kWh, se todo ano for como 2024, a R$ 435, se for
  como 2026. Na média dos três anos, R$ 269.

**Recomendação:** usar R$ 269 por kWh como teto, já com operação de 4% ao ano. Começar pequeno, perto dos pontos de conexão mais cortados,
com a regra fixa. Assinar contrato longo só com alguma proteção contra um ano
como 2024.

## O que este estudo não diz

- **A bateria não mexe no preço.** Vale para poucos MW. Com muitos GW, o preço das
  18h cairia, e por isso a tabela de saturação mostra só energia, não receita.
- **O custo de operação é dos Estados Unidos.** Os 4% ao ano do NREL já pagam a reposição da
  capacidade perdida. Com 2,5%, o limite seria R$ 295. Com 4% e mais 2% de desgaste ao ano, R$ 243.
- **CMO não é o preço de liquidação.** O PLD tem piso e teto. O CMO mostra o
  valor econômico, não a receita contábil.
- **A bateria é avaliada no Nordeste como um todo.** Limites dentro da região
  podem impedir que um ponto específico carregue.
- **Corte por sobra acontece em todo o sistema.** Com mais baterias, a ordem de
  quem é cortado também mudaria.
- **A geração de referência é uma estimativa do ONS.** O corte herda o erro dela.
