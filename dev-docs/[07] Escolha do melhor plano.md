# Escolha do melhor plano

Documento escrito em 20/10/2026. Explica as decisões Q33
([`[02] Modelagem do Problema.md`](<[02] Modelagem do Problema.md>)) e Q34
([`[04] Plano de experimentos.md`](<[04] Plano de experimentos.md>)): como o
gerente de produto sai da fronteira de Pareto com um plano só. Responde à
pergunta levantada na aula de 13/10/2026, "como escolher o melhor plano?".

## A pergunta: a fronteira não tem um melhor plano

O programa entrega a fronteira: os planos válidos que ninguém domina, cada um
com a satisfação `S` e o risco `R`. No exemplo dos slides (A = 4 h, 6, 5;
B = 3 h, 4, 2; C = 2 h, 2, 1; equipe com 6 h), os planos válidos são:

| Plano  | `x`       | Horas | `S` | `R` | Situação         |
| ------ | --------- | ----- | --- | --- | ---------------- |
| nenhum | (0, 0, 0) | 0     | 0   | 0   | fronteira        |
| C      | (0, 0, 1) | 2     | 2   | 1   | fronteira        |
| B      | (0, 1, 0) | 3     | 4   | 2   | fronteira        |
| B+C    | (0, 1, 1) | 5     | 6   | 3   | fronteira        |
| A      | (1, 0, 0) | 4     | 6   | 5   | dominado por B+C |
| A+C    | (1, 0, 1) | 6     | 8   | 6   | fronteira        |

A+B (7 h) e A+B+C (9 h) estouram as horas. A fronteira tem cinco planos, e cada
degrau acima ganha satisfação pagando risco: C compra 2 de satisfação por 1 de
risco; A+C compra mais 2 por mais 3. Nenhum plano é o melhor nos dois objetivos
ao mesmo tempo. "Melhor" depende de quanto risco o gerente aceita, e isso é uma
preferência de quem decide, não uma conta que o algoritmo possa fazer sozinho.

## O método: um limite de risco (Q33)

- **Entrada:** a fronteira `F` (planos com `S` e `R`) e o limite `L`, o risco
  máximo que o gerente aceita.
- **Saída:** o plano de `F` com a maior satisfação entre os que têm `R ≤ L`;
  `None` quando nenhum plano cabe no limite.

Em fórmula: escolher `x` em `F` que maximiza `S(x)` sujeito a `R(x) ≤ L`.

A resposta é única porque, dentro da fronteira, a satisfação cresce junto com o
risco: se dois planos da fronteira tivessem a mesma satisfação, o de menor
risco dominaria o outro, e os dois não poderiam estar na fronteira. Então a
fronteira é uma escada (Q55), e o plano escolhido é o último degrau com
`R ≤ L`. No código, isso é um `max` sobre os planos que cabem.

A conta vale para a fronteira de Pareto, a da regra fraca (Q32). O arquivo da
regra forte (Q60) pode guardar dois planos com a mesma satisfação, porque um
empate impede a dominância forte. Nesse caso, o `max` fica com o primeiro da
lista `plans`, que está em ordem de risco crescente: o de menor risco.

No exemplo:

| `L`       | Planos com `R ≤ L`     | Escolhido `(S, R)` |
| --------- | ---------------------- | ------------------ |
| −1        | nenhum cabe            | `None`             |
| 0         | nenhum                 | nenhum (0, 0)      |
| 1         | nenhum, C              | C (2, 1)           |
| 2         | nenhum, C, B           | B (4, 2)           |
| 3, 4 ou 5 | nenhum, C, B, B+C      | B+C (6, 3)         |
| 6 ou mais | nenhum, C, B, B+C, A+C | A+C (8, 6)         |

Leitura: subir o limite de 3 para 5 não muda nada, porque não existe plano com
risco 4 ou 5 na fronteira; só em 6 o gerente ganha 2 de satisfação, pagando 3
de risco. A fronteira mostra esses saltos, então o gerente vê o que cada
unidade de risco a mais compra.

`None` é uma resposta, não uma falha (Q33): quer dizer "nenhum plano atende".
Na fronteira exata isso só acontece com `L < 0`, porque o plano vazio `(0, 0)`
é sempre válido (Q4). No arquivo do GA, o plano vazio só existe se o GA o
gerou, então `None` pode aparecer com `L` pequeno.

## Por que este método, e não outro

| Alternativa                      | Como seria                                      | Por que não                                                                                                                                                                                                   |
| -------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Soma com pesos                   | nota = `w·S − (1 − w)·R`, escolher a maior nota | `S` e `R` estão em escalas diferentes e o peso `w` esconde a troca: o gerente não vê o que ganha e o que paga. Exigiria escolher escalas (Q33).                                                               |
| "Joelho" da fronteira            | o ponto onde a fronteira dobra                  | Tem várias definições (Q33), e cada uma depende de como `S` e `R` são normalizados.                                                                                                                           |
| Ordem lexicográfica              | primeiro a maior `S`, depois o menor `R`        | Ignora um objetivo: sempre escolheria o plano de maior satisfação da fronteira, o mais arriscado.                                                                                                             |
| Limite de satisfação (o espelho) | o plano de menor `R` entre os que têm `S ≥ M`   | É o mesmo método, visto do outro lado. A descrição do tema fala em "trocas entre satisfação e risco", e "quanto risco eu aceito?" é a pergunta do gerente. Entra se for pedido; seria a mesma função (YAGNI). |

A Q82 acrescenta o argumento geométrico das lâminas 7 e 8 (texto-aula,
seção 2.3). Imagine uma reta encostando por baixo na fronteira de minimização
`(-S, R)`: mudar os pesos muda a inclinação da reta. Um plano num recuo fica
acima do segmento entre seus vizinhos, e nunca é o único ponto em que a reta
encosta. Nas seis rotas da aula, isso acontece com R3 e R5; os 1.001 pesos
escolhem somente R1, R2, R4 e R6. Os vértices do fecho convexo inferior são os
planos **suportados** no critério adotado aqui; um ponto colinear interno só
empata com os vértices em um peso e não conta como suportado. Dividir cada
objetivo por um valor positivo, como na normalização da aula, não muda esse
fecho e não resolve o recuo.

Nos nossos dados, a maioria dos planos exatos nunca é a única escolha dos
pesos. A tabela abaixo é gerada de `references_summary.csv` da análise da
execução base `base-20261029T034816Z-22e8c0c` (Q81):

<!-- Q82: tabela gerada de references_summary.csv -->

| Instância | Planos na fronteira exata | Planos que nenhum peso escolhe sozinho |
| --------- | ------------------------: | -------------------------------------: |
| n010_i0   |                        24 |                                     15 |
| n010_i1   |                        28 |                                     20 |
| n010_i2   |                        27 |                                     19 |
| n015_i0   |                        49 |                                     39 |
| n015_i1   |                        36 |                                     24 |
| n015_i2   |                        42 |                                     32 |
| n020_i0   |                        76 |                                     63 |
| n020_i1   |                        69 |                                     57 |
| n020_i2   |                        57 |                                     45 |

<!-- Q82: fim da tabela -->

Isso não torna esses planos ruins: eles continuam na fronteira de Pareto.
O limite de risco (ε-restrição) alcança cada plano da fronteira fraca: se
escolhermos `L` igual ao risco dele, nenhum plano de maior satisfação cabe
nesse limite. Assim a Q33 permite escolhas que a soma ponderada não faz
sozinha. Trata-se de escolher sobre a fronteira disponível; quando ela é a
do GA, continua sendo uma aproximação.

O limite de risco ganhou porque é uma pergunta que o gerente sabe responder, a
resposta é única e a conta é uma só passada pela fronteira.

## Na literatura

- Os métodos de otimização multi-objetivo se dividem pelo momento em que a
  preferência de quem decide entra: **a priori** (a preferência vem antes, e o
  método acha a solução que melhor a atende), **a posteriori** (primeiro se
  acha um conjunto representativo de soluções de Pareto, e depois quem decide
  escolhe uma) e **interativos** (quem decide refina a escolha a cada rodada).
  O nosso é **a posteriori**: o GA entrega a fronteira (Q20) e a escolha vem
  depois (Q33). Fonte: Wikipedia, "Multi-objective optimization", seção sobre
  os métodos, consultada em 20/10/2026
  (<https://en.wikipedia.org/wiki/Multi-objective_optimization>).
- Deb (2011), seção 4.1, defende achar a fronteira inteira antes de decidir: se
  o projetista escolhe de antemão um problema escalarizado (como o método
  ε-constraint com um `ε` fixo), fica sem saber o que outra escolha de `ε` lhe
  daria. Fonte: K. Deb, "Multi-Objective Optimization Using Evolutionary
  Algorithms: An Introduction", KanGAL Report 2011003, seção 4.1
  (<https://www.egr.msu.edu/~kdeb/papers/k2011003.pdf>).
- O **método ε-constraint** (ε-restrição) otimiza um objetivo e transforma os
  outros em restrições: minimizar `f_j(x)` sujeito a `f_i(x) ≤ ε_i` para todo
  `i ≠ j` (Wikipedia, mesma página, seção "ε-constraint method"). A escolha
  pelo limite de risco tem exatamente essa forma, com `f_j = −S` (maximizar
  `S`), `f_i = R` e `ε = L`. A diferença: o método clássico resolve um problema
  de otimização para cada `ε`, aqui uma mochila NP-difícil por limite; o nosso
  aplica a restrição à fronteira já encontrada, numa passada por no máximo
  `10·n + 1` planos (Q20). Por isso a função é pura e instantânea.

## Onde está no código

| Peça                    | Onde                                                      | O que faz                                                                                                   |
| ----------------------- | --------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| A função (Q33)          | `pareto.best_within_risk(front, max_risk)`                | Filtra os planos com `R ≤ L` e devolve o de maior `S`, ou `None` (`max` com `default=None`).                |
| Linha de comando (Q37)  | `python -m knapsack_ga --max-risk 40`                     | Imprime a fronteira e, no fim, o plano escolhido ou "nenhum plano cabe".                                    |
| Interface (Q40, Q47)    | parâmetro `max_risk` da API, tela Execução                | O limite é aplicado em Python, pela mesma função; o React só desenha o plano escolhido e a linha de `L`.    |
| Experimentos (Q34, Q59) | `make_report.t5_choice`, tabela T5                        | `L` = 25 %, 50 % e 75 % do maior risco da fronteira exata de `n020_i0`; compara a escolha no GA e na exata. |
| Testes                  | `tests/pareto/test_pareto.py`, os três `best_within_risk` | Limite exatamente num degrau, limite entre dois degraus e limite em que nenhum plano cabe.                  |

## Limites do método

- Depende de `L` na escala do risco total, que é a soma dos `rᵢ` (cada um de 1
  a 10). A fronteira mostra essa escala: `R` vai de 0 ao risco do plano de maior
  satisfação.
- Sobre o arquivo do GA, que é aproximado, o plano escolhido pode ser pior que
  o escolhido sobre a fronteira exata. A T5 confere isso em `n020_i0`: os dois
  coincidiram nos três limites. Para `n > 20` não há fronteira exata para
  conferir (Q13).
- Entre dois degraus da fronteira, aumentar `L` não muda a resposta (tabela
  acima). Isso é uma propriedade da fronteira, não um defeito do método.

## Na arguição

- "Como escolher o melhor plano?" Não existe um; a fronteira mostra as trocas,
  e o gerente escolhe pelo risco que aceita (Q33).
- "Por que não pesos?" Escalas diferentes, troca escondida e planos num recuo
  que nunca são a única escolha dos pesos (Q82); o limite de risco é a
  pergunta que o gerente faz.
- "Isso tem nome?" Método a posteriori; a escolha tem a forma do método
  ε-constraint, aplicada à fronteira já pronta.
- "E se nenhum plano couber?" `None`, que é uma resposta: nenhum plano atende ao
  limite.
