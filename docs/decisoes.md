# Decisões

Cada escolha do projeto, o que ela evita e o que custa.

## 1. O corte é o número apurado pelo ONS

O ONS publica a "Geração Não Realizada Apurada": referência menos geração, com
mínimo zero, só quando houve ordem de limitação.

**Alternativa descartada:** calcular a diferença para todas as linhas. Ela existe
também quando não há ordem nenhuma (vento que faltou, usina parada, erro da
estimativa) e inflaria o corte de 2026 em 22%. A consulta
[10](../consultas/10_diferenca_sem_ordem.sql) mede o tamanho do erro.

**Custo:** o projeto depende da apuração do ONS. Para não confiar às cegas, a
checagem `q02` refaz a conta em todas as linhas com motivo e para a carga se
alguma diferir.

## 2. Duas referências, dois usos

A primeira versão usava `val_geracaoreferenciafinal` sempre que ela existia,
porque o nome sugere um valor melhor. O corte de 2025 caía 2,8%.

O dicionário diz que a final é calculada para restrições do tipo REL, para a CCEE
apurar o encargo de constrained-off. Ela só aparece na consulta de
[ressarcimento](../consultas/09_ressarcimento.sql).

**Sinal que levou à descoberta:** a diferença entre os dois cálculos saltava em
outubro de 2026, mês em que o ONS passou a preencher a coluna em quase todas as
linhas com corte. Mudança brusca numa série costuma ser método, não realidade.

## 3. Razão de somas, nunca média de razões

A taxa é o corte total dividido pelo potencial total. A média das taxas de cada
usina daria a uma usina pequena o mesmo peso de um complexo de 1 GW.

## 4. Abril a novembro para comparar anos

A série solar começa em abril de 2024 e dezembro de 2026 não fechou. A janela
comum evita comparar períodos diferentes, já que o vento muda muito ao longo do
ano.

**Custo:** perde os meses de verão. Eles estão na consulta mensal.

## 5. Conversão estrita do preço

O CMO de 2026 vem como texto. `try_cast` seria mais tolerante, mas um valor
inválido viraria nulo e sumiria da conta em silêncio. Com `cast`, a carga para e
alguém olha.

## 6. A bateria responde "quanto posso pagar", não "vale a pena"

O custo de uma bateria muda todo mês e depende de contrato. Fixar um valor daria
uma resposta com prazo de validade. A receita por MW é o limite do custo anual:
quem tem a cotação compara e decide.

A conversão para R$ por kWh usa juros de 10% e 15 anos, identificados como
premissas. A simulação supõe eficiência de 85%: de cada 100 MWh carregados, 85
voltam para a rede.

**Que anos se repetem?** A primeira versão destacava só 2026, o melhor ano da série, e
isso inflava a resposta: R$ 568 por kWh. O resultado principal agora usa a média de 2024
a 2026, com os extremos ao lado.

**E a operação?** A segunda versão dizia R$ 351 "antes da operação". A ressalva estava lá, mas o número que
circula é o do destaque, e ele era otimista. Agora a conta desconta 4% do investimento por ano, valor do
[NREL](https://atb.nlr.gov/electricity/2025/utility-scale_battery_storage) que já inclui repor a capacidade
perdida, e o limite cai para R$ 269. Por isso o desgaste não é descontado de novo: seria contar duas vezes.

**Custo:** são só três anos, e a tendência é de alta. A média pode ser conservadora se a
sobra continuar crescendo.

## 7. Regra fixa como resultado principal, ótimo como teto

O ótimo conhece os preços do dia inteiro antes de acontecerem. Divulgar só ele
seria prometer o que ninguém consegue. A regra fixa não prevê nada e poderia ser
operada amanhã. O início às 18h foi escolha minha: entre 17h e 18h a receita de 2026 muda
menos de 1%. A distância entre os dois é o valor máximo de um bom modelo de
previsão.

A bateria começa e termina o dia vazia. Isso simplifica e é conservador: na
prática ela poderia guardar energia para a madrugada.

## 8. DuckDB em memória

São 11,4 milhões de linhas em parquet. O DuckDB monta tudo em cerca de 5 segundos
sem servidor, e o CI não precisa de banco. Se houvesse várias pessoas gravando ao
mesmo tempo, a escolha seria PostgreSQL.

## 9. Amostra por dia, não por linha

A amostra traz todas as usinas no dia 15 de cada mês. Linhas soltas ocupariam o
mesmo espaço, mas quebrariam a curva horária e a simulação da bateria.

**Custo:** os números da amostra não representam a série e o arquivo avisa isso.

## O que ficou de fora

- **PLD, o preço de liquidação:** fica na CCEE, não no ONS. É o próximo passo para
  chegar à receita contábil.
- **Previsão de corte para o dia seguinte:** exigiria previsão de vento e carga
  como era conhecida na véspera, e não a verificada.
- **Efeito da bateria no preço:** pede um modelo do sistema inteiro.
