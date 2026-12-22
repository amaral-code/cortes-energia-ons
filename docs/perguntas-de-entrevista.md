# Perguntas de entrevista sobre este projeto

Cada resposta aponta onde dá para conferir.

## Negócio

**O que é curtailment?**
É a ordem do operador para uma usina gerar menos do que poderia. Os motivos são
rede indisponível (REL), confiabilidade (CNF) e sobra de energia (ENE).

**Construir linhas de transmissão resolve?**
Cada vez menos. A sobra de energia foi de 40% para 91% do corte solar entre 2024
e 2026 (abril a novembro). Ver a [consulta 02](../consultas/02_ano_a_ano.sql).

**O setor fala em R$ 6,5 bilhões de prejuízo em 2025. Por que você achou R$ 3,2?**
Porque são contas diferentes. Eu uso o custo marginal da hora do corte, que é o
que o sistema deixou de economizar. O gerador olha a receita que deixou de
receber. Ver as [conclusões](conclusoes.md#3-prejuízo-do-gerador-não-é-prejuízo-do-sistema).

**Você investiria em uma bateria?**
Só se ela custar menos de R$ 269 por kWh, já com a operação na conta. É o que a média de 2024 a
2026 paga. Em 2026 a bateria renderia R$ 299 mil por MW, mas em 2024, só R$ 35 mil, e não
dá para contar com o melhor ano por 15 anos.

## Dados

**Como você sabe que o número está certo?**
Por três caminhos. A checagem `q02` refaz a apuração do ONS em todas as linhas. Os
testes recalculam consultas em pandas, sem passar pelo meu SQL. E o corte de 2025
dá 20,7% e 4,25 GW médios, os mesmos valores publicados pela S&P Global citando o
ONS.

**Qual foi o seu maior erro?**
Usar a coluna "referência final" por causa do nome. O corte de 2025 ficava 2,8%
menor. Percebi pelo salto em outubro de 2026 e confirmei no dicionário. Ver a
[decisão 2](decisoes.md#2-duas-referências-dois-usos).

**O que acontece se o ONS mudar o arquivo?**
Se mudar a ordem das colunas ou incluir outra, a leitura por nome absorve. Se o
preço vier com texto que não é número, a carga para. Se um dia vier incompleto, a
checagem `q03` para.

**Por que não preencheu os 10 dias sem CMO?**
Porque qualquer preenchimento seria um preço inventado. Os cinco de 2026 são 2% do corte
do ano. O volume conta, o valor não, e a consulta 08 mostra a cobertura.

## Método

**Como funciona a decomposição de volume e risco?**
O corte é potencial vezes taxa. O efeito volume é a variação do potencial vezes a
taxa média dos dois anos; o efeito risco é o contrário. No ponto médio não sobra
resíduo, e há teste de que a soma fecha.

**Um operador com excesso positivo é ruim?**
Não dá para afirmar. O excesso compara com a mesma fonte, estado e meia hora, mas
a posição na rede dentro do estado também conta. Serve para escolher onde
investigar.

**Por que programação linear?**
O problema é linear: maximizar preço vezes descarga, com limites de potência, de
energia e de sobra disponível. O resultado é o ótimo exato do dia, e isso
transforma o teto em um número confiável.

**Por que não usou machine learning?**
Porque primeiro medi quanto valeria. Prever o preço com perfeição somaria no
máximo 16% à receita de 2026. Um modelo real captura só parte disso, então a regra
simples vem antes.

**E se a bateria for grande a ponto de mexer no preço?**
A receita calculada deixa de valer. Por isso a tabela de saturação mostra só
energia. Modelar o preço exigiria simular o sistema inteiro.

## Engenharia

**Por que DuckDB?**
Lê parquet direto, faz janelas sobre 11 milhões de linhas em segundos e roda no CI
sem servidor.

**Como o CI testa sem os 175 MB?**
Com a amostra que está no repositório. Ele regera `RESPOSTAS_AMOSTRA.md` e falha
se o arquivo mudar.
