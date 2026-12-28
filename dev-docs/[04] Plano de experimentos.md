# Plano de experimentos e análise

Plano escrito a partir da modelagem ([`[02] Modelagem do Problema.md`](<[02] Modelagem do Problema.md>)), do enunciado (seção 3.2) e do resumo da Aula 06. O enunciado e o resumo ficaram fora desta cópia pública.

> [!IMPORTANT]
> **Status: aprovado em 14/10/2026** (PR #4). As decisões Q23 a Q31 continuam a numeração da [02] e valem como as outras: as docstrings de `experiments/` as citam pelo número. A [02] fixa o que roda; este documento fixa o que se mede. A Q34 foi acrescentada em 15/10/2026, depois das Q32 e Q33 da [02]. A Q61 foi acrescentada em 20/10/2026, junto com a Q60 da [02], por sugestão do professor. As Q42 e Q56 a Q59 apareceram ao implementar os scripts, em 20/10/2026.

A [02] já fixa o que roda: 18 instâncias (Q13 a Q16), 10 execuções por instância e os números do GA (seção "Parametrização"). Este documento fixa **o que se mede, como se resume e como se apresenta**, antes de rodar qualquer coisa. Decidir as métricas e os critérios antes de ver os números evita escolher a análise que favorece o resultado.

## Perguntas

A Aula 06 diz que a escolha do experimento começa pela pergunta, não pela ferramenta. Cada pergunta abaixo tem uma tabela ou um gráfico que a responde.

| Nº  | Pergunta                                                                                                                                                                | Instâncias                   | Onde a resposta aparece                                         |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------- | --------------------------------------------------------------- |
| P1  | O quanto a fronteira do GA chega perto da fronteira exata?                                                                                                              | n = 15, 20                   | T2, G1                                                          |
| P2  | O GA encontra mais da fronteira que um sorteio com o mesmo orçamento?                                                                                                   | n ≥ 15                       | T4, G2                                                          |
| P3  | As 10 execuções de uma instância chegam a fronteiras parecidas?                                                                                                         | todas                        | T2, T3, G4                                                      |
| P4  | Como o tempo do GA e o da força bruta crescem com `n`?                                                                                                                  | todas                        | T2, T3, G3                                                      |
| P5  | O que muda na saída do GA quando a regra é a dominância forte (Q60)?                                                                                                    | n = 10, 15, 20               | T6, G5                                                          |
| P6  | Com o orçamento fixo em 20.100 avaliações, quanto a taxa de acerto muda com cruzamento, mutação, torneio e população?                                                   | calibração, n = 10, 15, 20   | seção "Sensibilidade (Q78)", `paired.csv` e figuras do degrau 2 |
| P7  | Quanto ela muda com o orçamento, fixo (5.100, 20.100, 50.100) ou proporcional a `n` (1.000 por requisito)?                                                              | calibração, n = 10 a 100     | seção "Sensibilidade (Q78)", `summary.md` dos degraus 2 e 3     |
| P8  | Quanto a parada por estagnação ou perto do limite superior economiza de avaliações, e quanto custa em acerto?                                                           | calibração, n = 10 a 100     | seção "Sensibilidade (Q78)", `summary.md` dos degraus 2 e 3     |
| P9  | Reparo ou penalidade: qual acerta mais no mesmo orçamento?                                                                                                              | calibração, n = 10, 15, 20   | seção "Sensibilidade (Q78)", `paired.csv` do degrau 2           |
| P10 | O GA continua acima da busca aleatória, no mesmo orçamento, com poucas (30 %) e com muitas (70 %) horas da equipe?                                                      | cenários, n = 10 a 100       | seção "Cenários (Q79)", `summary.md` e `cenarios.png`           |
| P11 | E com a ligação forte (`d` de -1 a 1) e com a fraca (`d` de -4 a 4) entre satisfação e risco?                                                                           | cenários, n = 10 a 100       | seção "Cenários (Q79)", `summary.md` e `cenarios.png`           |
| P12 | Como o tamanho da fronteira exata muda em cada cenário?                                                                                                                 | cenários, n = 10 a 100       | seção "Cenários (Q79)", `references.jsonl`                      |
| P13 | Com 1.000 avaliações por requisito em vez de 20.100 fixas, quanto cai a lacuna de satisfação e sobe o acerto exato com `n = 50`, `100` e `200`, e a que custo de tempo? | calibração, n = 50, 100, 200 | seção "Orçamento das instâncias grandes (Q85)"                  |

Com `n = 10`, os dois algoritmos devem chegar a 100 % da fronteira exata (Q31). Esse tamanho é o caso de controle: confirma que o código funciona, mas não distingue os algoritmos, então P1 e P2 são lidas em `n = 15` e `n = 20`.

## Variáveis do experimento

Termos da Aula 06.

| Tipo                  | No nosso experimento                                                                                                                                                |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Variável independente | O tamanho `n` da instância (10, 15, 20, 50, 100, 200) e o algoritmo (GA ou busca aleatória, Q25).                                                                   |
| Variáveis controladas | Os números do GA (população 100, 200 gerações, mutação 50 %), as faixas de valores das instâncias (Q14, Q15) e o orçamento de 20.100 planos avaliados por execução. |
| Ruído                 | A semente de cada execução, a sorte de cada instância (por isso 3 por tamanho, Q16) e, só no tempo, a carga da máquina.                                             |

## Decisões

| Nº  | Decisão                                                                                                                                                                                                                                                                                                                                                                                                                                                        | Motivo                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q23 | Medida nas instâncias pequenas: comparar o arquivo do GA com a fronteira exata pelos pares `(S, R)`. Contar os pontos exatos achados, os perdidos e os planos do GA dominados por um ponto exato. Resumir na **taxa de acerto** = achados ÷ tamanho da fronteira exata.                                                                                                                                                                                        | É a "distância até o gabarito" da Aula 06, e a função `compare` do esqueleto já devolve as três contagens. A comparação por pares `(S, R)` funciona porque o GA e a força bruta seguem a mesma regra (Q22).                                                                                                                                                                                                                                                                                                                                 |
| Q24 | Medida nas instâncias grandes: comparar com a **melhor fronteira conhecida**, formada pelos planos não dominados da união de todas as execuções da instância (GA e busca aleatória). As contagens e a taxa são as mesmas da Q23, e a T3 relata também a contagem de dominados.                                                                                                                                                                                 | Para `n ≥ 50` não existe gabarito (Q13). A união reaproveita o `Archive` e a mesma `compare`, sem métrica nova. Preço: a referência é feita das próprias execuções, então a taxa mede **quanto uma execução concorda com as outras**, não a distância até o ótimo. O texto diz "melhor conhecida", nunca "exata", e a Interpretação (Q30) repete essa ressalva. Com `n >= 50`, a melhor conhecida não chega ao maior `S` possível, que a programação dinâmica da Q76 calcula; os números estão na seção "Limites e validação da fronteira". |
| Q25 | Linha de base: **busca aleatória** com o mesmo orçamento do GA. Sorteia 20.100 planos como na população inicial (Q18), repara cada um (Q9, Q12) e guarda os não dominados no mesmo arquivo (Q20, Q22). Usa as mesmas sementes de execução do GA.                                                                                                                                                                                                               | Responde se seleção, cruzamento e mutação fazem diferença ou se o arquivo, sozinho, já faria o trabalho. É a pergunta "como os algoritmos se comparam?" da Aula 06. Reaproveita `RandomInitializer` e `Archive`, então quase não exige código novo.                                                                                                                                                                                                                                                                                         |
| Q26 | Variação: cada medida das 10 execuções é relatada com **média, desvio-padrão, mínimo e máximo**, calculados com o módulo `statistics` da biblioteca padrão.                                                                                                                                                                                                                                                                                                    | "Um resultado sem repetições é uma observação, não uma medida" (Aula 06, seção 5.2). Mínimo e máximo mostram o pior e o melhor caso, que a média esconde.                                                                                                                                                                                                                                                                                                                                                                                   |
| Q27 | Tempo: medido com `time.perf_counter` só em volta da chamada do algoritmo, sem leitura e gravação de arquivos. A força bruta é medida **3 vezes** por instância pequena, e o relatório traz média, mínimo e máximo. O relatório registra o processador e a versão do Python.                                                                                                                                                                                   | O tempo depende da máquina, então só vale para comparar dentro da mesma máquina (Aula 06: "um resultado vale só para o degrau e os cenários em que foi medido"). Três medições custam segundos e deixam a força bruta sob a mesma regra da Q26. Mede o tempo da força bruta com `n = 20`, que a [02] só estimava.                                                                                                                                                                                                                           |
| Q28 | Os gráficos de fronteira mostram a **execução mediana**: entre as 10, a que tem a **5ª menor taxa de acerto**. Empate fica com a de menor número de execução.                                                                                                                                                                                                                                                                                                  | Mostrar a melhor execução daria uma impressão otimista; a mediana é a execução típica. Com 10 execuções há duas no meio, então a regra escolhe uma delas; a regra de empate deixa a escolha reproduzível.                                                                                                                                                                                                                                                                                                                                   |
| Q29 | Gatilho do elitismo (Q21), fixado antes de rodar: se, em alguma instância com `n = 15` ou `n = 20`, a taxa de acerto média do GA **não superar a da busca aleatória** (Q25), roda-se uma variante com elitismo como experimento extra, com as mesmas sementes.                                                                                                                                                                                                 | A Q21 diz "se o GA ficar longe do gabarito, testar elitismo", mas não diz o que é "longe". Um limite fixo (por exemplo, 90 %) seria um número sem base. Comparar com o sorteio de mesmo orçamento responde a dúvida da Q21 sem número arbitrário: se o GA não faz melhor que sortear, seleção, cruzamento e mutação não estão ajudando. `n = 10` fica de fora pela Q31.                                                                                                                                                                     |
| Q30 | O texto dos resultados (slides e README) separa **Resultados**, só números e observações, de **Interpretação**, que explica cada resultado citando-o pelo número da tabela ou do gráfico. Toda conclusão diz "nas instâncias geradas".                                                                                                                                                                                                                         | O enunciado (seção 3.2) pede "uma análise que separa os resultados das interpretações". A ressalva das instâncias vem da Aula 06.                                                                                                                                                                                                                                                                                                                                                                                                           |
| Q31 | `n = 10` é **caso de controle**: a expectativa é 100 % de acerto para o GA e para a busca aleatória. Esse tamanho não entra em P1, P2 nem no gatilho da Q29. A Q13 não muda.                                                                                                                                                                                                                                                                                   | Uma instância com `n = 10` tem cerca de 520 planos válidos, e 20.100 sorteios visitam todos eles. Trocar por `n = 25` exigiria mudar a Q13 e `references.MAX_SIZE` e multiplicaria o tempo da força bruta por cerca de 32. Manter `n = 10` como controle é mais barato e ainda mostra que o código acha a fronteira inteira quando ela é alcançável.                                                                                                                                                                                        |
| Q34 | Tabela **T5**, ilustração de uso: na instância com `n = 20` mostrada no G1, os limites `L` valem **25 %, 50 % e 75 % do maior risco da fronteira exata**, arredondados para baixo. Para cada `L`, a T5 mostra o plano que `pareto.best_within_risk` (Q33) escolhe no arquivo da execução mediana do GA (Q28) e na fronteira exata. A T5 fica fora de P1 a P4 e da divisão Resultados/Interpretação (Q30), numa seção à parte sobre como o gerente usa a saída. | A regra dos limites é fixada antes de rodar e se adapta a qualquer instância; números fixos (por exemplo, 10, 20 e 30) poderiam cair fora da fronteira. Com a fronteira exata, dá para conferir se o plano escolhido sobre o GA é o melhor possível para aquele limite. A tabela não testa nenhuma hipótese sobre o GA: mostra a ferramenta do gerente funcionando, então tratá-la como pergunta exigiria analisar algo que não mede a qualidade do algoritmo.                                                                              |

## Execuções

| Algoritmo       | Instâncias | Execuções por instância | Total | Planos avaliados por execução |
| --------------- | ---------- | ----------------------- | ----- | ----------------------------- |
| GA              | 18         | 10                      | 180   | 100 + 200 × 100 = 20.100      |
| Busca aleatória | 18         | 10                      | 180   | 20.100                        |
| Força bruta     | 9 (n ≤ 20) | 3 (só para o tempo)     | 27    | até 2²⁰ ≈ 1 milhão            |
| GA, regra forte | 9 (n ≤ 20) | 10                      | 90    | 20.100 (Q61)                  |

A execução `k` da busca aleatória usa a mesma semente da execução `k` do GA (`settings.run_seed`). A força bruta é determinística: as 3 execuções dão a mesma fronteira e servem só para medir o tempo (Q27).

## Tabelas

| Nº  | Conteúdo                                                                                                                                                                                                                                                    | Responde   |
| --- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------- |
| T1  | As 18 instâncias: nome, `n`, `Σ eᵢ`, capacidade `C` e semente.                                                                                                                                                                                              | contexto   |
| T2  | Instâncias pequenas, uma linha por instância: tamanho da fronteira exata; pontos achados, perdidos e dominados (média ± desvio, mínimo, máximo); taxa de acerto; tempo do GA; tempo da força bruta (média, mínimo, máximo).                                 | P1, P3, P4 |
| T3  | Instâncias grandes, uma linha por instância: tamanho da melhor fronteira conhecida; as mesmas contagens e a taxa de acerto em relação a ela; tamanho do arquivo; tempo do GA.                                                                               | P3, P4     |
| T4  | GA × busca aleatória nas 18 instâncias: taxa de acerto média ± desvio de cada um, em relação à fronteira exata (pequenas) ou à melhor conhecida (grandes).                                                                                                  | P2         |
| T5  | Escolha do gerente (Q34): para cada limite `L`, o plano escolhido no arquivo da execução mediana do GA e na fronteira exata, com `S` e `R` de cada um.                                                                                                      | ilustração |
| T6  | Dominância fraca e forte (Q61), uma linha por instância pequena e regra: tamanho da fronteira exata; planos no arquivo, achados, fora da fronteira e taxa de acerto (média ± desvio, mínimo, máximo). Em `results/dominance.md` e `results/dominance.json`. | P5         |

## Gráficos

Nos gráficos de fronteira, o risco fica no eixo x e a satisfação no eixo y, como já previsto em `make_report.py`. Assim, os melhores planos ficam no canto superior esquerdo.

| Nº  | Conteúdo                                                                                                                                     | Responde |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| G1  | Uma instância de cada tamanho pequeno: fronteira exata e arquivo da execução mediana do GA (Q28), sobrepostos.                               | P1       |
| G2  | Uma instância de cada tamanho grande: melhor fronteira conhecida, execução mediana do GA e execução mediana da busca aleatória, sobrepostas. | P2       |
| G3  | Tempo médio por execução em função de `n`, com o GA e a força bruta no mesmo gráfico e o eixo y em escala logarítmica.                       | P4       |
| G4  | Distribuição da taxa de acerto das 10 execuções por tamanho `n` (diagrama de caixa), com GA e busca aleatória lado a lado.                   | P2, P3   |
| G5  | `n010_i0`: fronteira exata, execução mediana do GA com a regra fraca e com a regra forte, sobrepostas (Q61).                                 | P5       |

O G3 liga os resultados ao conteúdo de complexidade da disciplina: a força bruta dobra de trabalho a cada requisito a mais (`2ⁿ` planos), enquanto o GA avalia sempre 20.100 planos.

## Arquivos em `results/`

Em 20/10/2026 a pasta foi retirada do repositório para ser refeita pelas issues
#16 a #19, um passo por PR; a Q42 continua valendo, e os PRs dessas issues
devolvem os arquivos. Na reprodução feita nesse dia, as fronteiras, as
referências, `comparison.csv`, `dominance.csv`, `dominance.md` e os gráficos
G1, G2, G4 e G5 saíram idênticos aos originais; só `runs.csv`,
`exact_times.csv`, as colunas de tempo de `tabelas.md` e `tabelas.json` e o G3
dependem do processador.

Desde 27/10/2026 (Q65), as fronteiras ficam em `results/fronts/` e os gráficos
em `results/figures/`; as tabelas e os CSV de resumo continuam na raiz de
`results/`.

| Arquivo                                     | Uma linha por          | Colunas                                                                                                                                                  |
| ------------------------------------------- | ---------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `fronts/<instância>_<algoritmo>_run<k>.csv` | plano do arquivo       | bits, esforço, satisfação, risco (formato de `results_io.write_front`)                                                                                   |
| `runs.csv`                                  | execução               | instância, `n`, algoritmo, execução, semente, tamanho do arquivo, segundos                                                                               |
| `comparison.csv`                            | execução               | instância, `n`, algoritmo, execução, tipo de referência (exata ou melhor conhecida), tamanho da referência, achados, perdidos, dominados, taxa de acerto |
| `exact_times.csv`                           | medição da força bruta | instância, `n`, tamanho da fronteira exata, medição (1 a 3), segundos                                                                                    |
| `fronts/<instância>_ga_strong_run<k>.csv`   | plano do arquivo       | as mesmas de `write_front`, para as execuções com a regra forte (Q61)                                                                                    |
| `dominance.csv`                             | execução e regra       | instância, `n`, regra, execução, tamanho da fronteira exata, tamanho do arquivo, achados, perdidos, dominados, taxa de acerto (Q61)                      |
| `dominance.md`, `dominance.json`            | tabela T6              | gerada por `compare_dominance.py` (Q61); a tela Resultados lê o JSON (Q40)                                                                               |
| `fronts/<instância>_exact.csv`, `_best.csv` | plano da referência    | as mesmas de `write_front`: a fronteira exata (`n ≤ 20`, Q57) ou a melhor conhecida (`n ≥ 50`)                                                           |
| `tabelas.md`, `tabelas.json`                | tabela                 | T1 a T5 e o gatilho da Q29 (Q58)                                                                                                                         |
| `figures/G1_*.png` a `G5_*.png`             | gráfico                | os gráficos G1 a G4 (`make_report.py`) e o G5 (`compare_dominance.py`, Q61)                                                                              |

Os nomes das colunas nos CSV estão em inglês, como os identificadores do código (`instance`, `n`, `algorithm`, `run`, `seed`, `archive_size`, `seconds`, `reference`, `reference_size`, `found`, `missed`, `dominated`, `hit_rate`).

## Implementação

Os cinco scripts da entrega continuam em `experiments/`. A busca aleatória está
no pacote em `references.RandomSearch` (Q25, Q74), e o arcabouço programático
está em `experiment/` (Q74), junto da proveniência da Q75 e de `processor`,
que saiu de `make_report.py`. As métricas da entrega permanecem nos scripts.
A função que a T5 usa, `pareto.best_within_risk`, serve ao gerente (Q33).

- `random_search.py`: fachada que chama `references.RandomSearch` numa linha (Q25, Q74). A classe chama `RandomInitializer.create` com o orçamento inteiro e alimenta um `Archive`; a entrega continua usando 20.100 planos (Q62).
- `run_experiments.py`: roda o GA e a busca aleatória, grava a fronteira e o tempo de cada execução (Q27) e, nas instâncias pequenas, mede a força bruta.
- `compare_with_exact.py`: importa `compare` de `experiment/metrics.py` (Q77), que devolve `found`, `missed` e `dominated`, porque nas instâncias grandes a referência não é exata (Q24). A taxa de acerto é calculada a partir delas.
- `make_report.py`: gera as tabelas T1 a T5 e os gráficos G1 a G4 a partir dos CSV, sem rodar nenhum algoritmo de novo, e o texto do gatilho da Q29.
- `compare_dominance.py` (Q61): roda a regra forte nas instâncias pequenas, reaproveita as execuções da fraca e gera a T6 e o G5.

Ordem: `generate_instances.py`, `run_experiments.py` (cerca de 5 min), `compare_with_exact.py`, `make_report.py` e, como extra, `compare_dominance.py` (cerca de 40 s). As escolhas abaixo apareceram ao escrever os scripts.

| Nº  | Decisão                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Motivo                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Q42 | `instances/` e `results/` entram no git: as 18 instâncias, as fronteiras de cada execução, as referências, os CSV, as tabelas e os gráficos (cerca de 6 MB).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | O enunciado diz que a apresentação "se apoia nos artefatos do repositório". O professor confere qualquer número sem rodar os experimentos, e a tela Resultados da interface lê esses arquivos ([06]).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| Q56 | Sementes: a instância `i` do tamanho `n` usa `10·n + i`; a execução `k` dela usa `100·(10·n + i) + k`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                | Fórmula simples, com uma semente diferente para cada uma das 18 instâncias e das 180 execuções (um teste confere).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| Q57 | `run_experiments.py` também grava a fronteira exata (`<instância>_exact.csv`) e os 3 tempos da força bruta. `compare_with_exact.py` só lê os arquivos e grava a melhor fronteira conhecida (`<instância>_best.csv`).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | A força bruta é uma execução medida, como as outras (Q27). Assim, a comparação não roda nenhum algoritmo de novo.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  |
| Q58 | As tabelas saem em `results/tabelas.md` (para colar nos slides e no README) e em `results/tabelas.json` (para a interface), com o processador e a versão do Python. Números com vírgula decimal, no formato "média ± desvio (mínimo a máximo)". Os resultados do arcabouço (Q74) têm commit e ambiente no manifesto (Q75).                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                            | A versão do Python e das bibliotecas fica fixada pela Q84. O plano não fixava o formato. O mesmo dado gera os dois arquivos, então eles não se contradizem.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| Q59 | Os gráficos G1 e G2 usam a instância `i0` de cada tamanho, e a T5 usa `n020_i0`, a mesma do G1. Os limites da T5 são frações do maior risco da **fronteira exata**.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | O plano dizia "uma instância de cada tamanho" sem dizer qual. Calcular `L` pela fronteira exata deixa os limites iguais para qualquer execução.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                    |
| Q61 | Experimento extra, sugerido pelo professor: o GA roda com a **dominância forte** (Q60) nas 9 instâncias pequenas, com as mesmas 10 sementes das execuções com a fraca, que são reaproveitadas de `run_experiments.py` (mesma semente, mesma execução). Cada arquivo é comparado com a **fronteira exata de Pareto** pelas contagens da Q23. A **T6** relata, por instância e regra, o tamanho do arquivo, os achados, os planos **fora da fronteira** (dominados por um ponto exato) e a taxa de acerto; o **G5** sobrepõe a fronteira exata e a execução mediana (Q28) de cada regra em `n010_i0`. Script: `experiments/compare_dominance.py`, que grava `results/dominance.csv`, a T6 em `results/dominance.md` e em `results/dominance.json` (o mesmo conteúdo, para a interface) e `results/figures/G5_dominancia.png`.                                                                                                                                                                                                                                                                                                           | A referência é a fronteira de Pareto nas duas regras porque é ela que o gerente quer (Q32): assim a T6 mostra o que a forte entrega a mais (planos que empatam com um ponto da fronteira num objetivo e perdem no outro) e se ela acha mais ou menos da fronteira. Só as instâncias pequenas, porque têm gabarito e porque o arquivo geral da forte compara cada plano com todos os guardados. Mesmas sementes para que a única diferença entre as duas execuções seja a regra. O G5 usa `n010_i0`, e não a instância da T5, porque com 24 pontos exatos os planos extras da forte ficam visíveis; com 76 eles se sobrepõem. A T6 fica fora de `tabelas.md` para não misturar o experimento extra com o principal. |
| Q65 | `results/` separa os arquivos pelo papel: `fronts/` guarda as 468 fronteiras (as 450 execuções e as 18 referências), `figures/` guarda os gráficos G1 a G5, e a raiz fica com as tabelas (`tabelas.md`, `tabelas.json`, `dominance.md`, `dominance.json`) e os CSV de resumo (`runs.csv`, `comparison.csv`, `exact_times.csv`, `dominance.csv`). Os caminhos ficam em `settings.FRONTS_DIR` e `settings.FIGURES_DIR`; a API lê as referências de `fronts/` e a tela Resultados pede os gráficos em `/results/figures/`.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | Com 482 arquivos numa pasta só, os 13 que alguém abre (tabelas, resumos e gráficos) ficavam perdidos entre as fronteiras. Separar por extensão não resolveria: os CSV de resumo continuariam misturados às 468 fronteiras. Os nomes das pastas seguem o inglês das pastas irmãs (`instances/`, `results/`, `experiments/`). Os arquivos só mudaram de lugar; os cinco scripts, rodados de novo do zero, gravam nas mesmas pastas.                                                                                                                                                                                                                                                                                  |
| Q66 | Teste de regressão: com os valores padrão, o código reproduz as 18 instâncias de `instances/` e as fronteiras de `results/fronts/` dos casos de `tests/test_regression.py`. Mudança que altere esses resultados precisa de decisão nova e de experimentos refeitos.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   | As issues #39 a #52 mexem no GA, no gerador e nos experimentos, e a regra delas é que, com os valores padrão, nenhum resultado muda. O teste prova isso em todo PR. Os casos cobrem os três tamanhos com gabarito e um sem, as duas regras de dominância e a busca aleatória, e rodam em cerca de 6 s.                                                                                                                                                                                                                                                                                                                                                                                                             |
| Q75 | Cada execução do arcabouço (Q74) grava um `manifest.json` com os cinco itens da aula: instâncias (`instance_sets`, com arquivo, SHA-256 e tamanho), algoritmos e parâmetros (`config`, com o arquivo de configuração e o seu SHA-256), sementes (`seeds`, com a regra da Q56), versão do código (`git`: commit completo, branch e se há mudança não commitada) e ambiente (`environment`: Python, sistema, processador, número de processadores, versões do pacote e do matplotlib e o SHA-256 do `uv.lock`, Q84). O manifesto também guarda o comando, os horários com fuso, a duração, as contagens e o SHA-256 de cada arquivo gravado. Nasce com `"status": "running"` e é regravado com `"complete"` no fim. A pasta se chama `<nome>-<AAAAMMDDTHHMMSSZ>-<commit curto>`, com `-dirty` quando a árvore está suja. Arquivo não rastreado não suja a árvore, porque a própria pasta de resultados nasce não rastreada. As peças ficam em `experiment/provenance.py` (`GitState`, `Environment`, `Manifest`, `execution_id`, `sha256_file`); a gravação do manifesto e a recusa da árvore suja estão integradas ao `run_all` (Q74). | O texto-aula das Aulas 13 a 15 (seção 5.1, lâmina 15) lista os cinco itens, e a lâmina 16 pede que cada pasta de resultados guarde a configuração e o commit que a geraram. Os resultados da entrega registram só o processador e o Python (Q58). O status `running` deixa registro de uma execução que caiu no meio.                                                                                                                                                                                                                                                                                                                                                                                              |
| Q84 | uv gerencia as dependências: `pyproject.toml` declara faixas e o grupo `dev`, e `uv.lock` trava versões exatas, inclusive indiretas. `requirements.txt` e `requirements-dev.txt` são exportados do lock com hashes e nunca editados à mão. `.python-version` seleciona Python 3.13, mantendo `requires-python >=3.12` e os alvos `py312`. A CI instala com `uv sync --locked` e confere `uv lock --check`. Atualizações usam `uv lock --upgrade` ou `--upgrade-package`, reexportação e critério de pronto no mesmo commit.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           | Evita que instalações do mesmo projeto usem bibliotecas diferentes; registra o ambiente do experimento (Aulas 13 a 15, seção 5.1). O lock é de bibliotecas; a série 3.13 não fixa a revisão de correção do Python.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |

### Integração da proveniência (Q75)

Antes da execução, `GitState.read` identifica o código usado. Alterações em
arquivos rastreados provocam a recusa: "há mudanças não commitadas; commite
antes ou use --allow-dirty". Com a opção explícita e alterações locais,
`uncommitted.diff` guarda exatamente a saída de `git diff HEAD`, incluindo
mudanças staged e unstaged; `outputs` também guarda o SHA-256 desse arquivo.
Arquivo não rastreado não marca a árvore como suja. Uma rodada limpa não gera diff.

Cada item de `instance_sets` tem `name`, `file`, `sha256` e `instances`
(quantidade de registros), conforme o formato do manifesto. O início e o fim
levam fuso e precisão de segundos; a pasta continua usando horário UTC. O início
fornecido por `now` conserva o fuso informado no manifesto.

O manifesto começa em `running` e só passa a `complete` depois de fechar os
brutos e calcular seus hashes e contagens. Uma falha na terceira chamada de
`run` deixa `running` e conserva as duas linhas de CSV e fronteiras já gravadas.
O manifesto é substituído atomicamente, evitando um JSON truncado.

## Limites e validação da fronteira (Q76)

O texto-aula das Aulas 13 a 15 (seção 3.2, lâmina 11) separa os testes de
validade (cada restrição e o valor recalculado a partir da solução) dos testes
de limite (o valor nunca passa de um limite que toda solução válida respeita).
Uma fonte de limite é a relaxação: o problema sem alguma restrição. As contas
usam `Fraction`, então nenhum limite muda por erro de ponto flutuante.

| Função                                              | Pasta         | O que limita                                    | De onde vem                                                      |
| --------------------------------------------------- | ------------- | ----------------------------------------------- | ---------------------------------------------------------------- |
| `satisfaction_upper_bound(instance)`                | `problem/`    | limite superior da satisfação                   | mochila contínua nas horas: ordena por `s/e` e fraciona o último |
| `risk_lower_bound(instance, S)`                     | `problem/`    | limite inferior do risco para alcançar `S`      | sem a restrição de horas: ordena por `r/s` e fraciona o último   |
| `satisfaction_upper_bound_within_risk(instance, R)` | `problem/`    | limite superior da satisfação com risco até `R` | o menor entre a relaxação nas horas e a relaxação no risco       |
| `max_satisfaction(instance)`                        | `references/` | o maior `S` exato                               | programação dinâmica da mochila 0/1, em `n · C` passos           |
| `exact_pairs(instance)`                             | `references/` | os pares `(S, R)` da fronteira exata            | programação dinâmica em horas e risco, em `n · C · Σr` passos    |

`check_front(instance, front, rule)` junta os dois tipos de teste: confere o
tamanho e os bits de cada plano, as horas, a avaliação guardada, a dominância
pela regra dada, os pares repetidos, `S <= max_satisfaction`,
`S <= satisfaction_upper_bound_within_risk(R)` e `R >= risk_lower_bound(S)`.
Devolve a lista das violações, vazia quando está tudo certo.

A **lacuna de satisfação** de uma execução é
`(máximo exato - maior S achado) / máximo exato`, com o máximo de
`max_satisfaction`; a #47 a usa na análise. Na execução avulsa, o critério de
parada `bound_gap` (desligado por padrão) faz o mesmo papel sem a referência
exata: o GA calcula uma vez `satisfaction_upper_bound` e para quando
`(limite - maior S do arquivo) / limite <= bound_gap`. A relaxação pode ficar
acima do ótimo (na instância de 3 requisitos `(3, 4, 1)`, `(3, 4, 1)` e
`(4, 6, 1)` com `C = 5`, ela dá 22/3 e o ótimo é 6), então uma meta pequena
demais pode nunca ser alcançada, e o limite de gerações para o GA. O lado do
risco não serve de meta: o limite inferior é 0, o plano vazio.

### Complexidade

O GA é uma heurística e continua em tempo polinomial. Com população `P`, `n`
requisitos e `G` gerações, cada geração custa `P²` comparações na contagem de
dominadores (Q8), `P · n` no cruzamento, na mutação e na penalidade, até
`P · n²` no reparo e até `P · k` na atualização do arquivo, em que `k` é o
tamanho dele. Todo plano do arquivo foi avaliado em alguma geração, então
`k <= P · (G + 1)`, e a ordem total, `G · (P² + P · n² + P · k)`, é polinomial
em `P`, `G` e `n`. Com as faixas da Q14, `k <= 10n + 1` pela regra fraca
(Q20) e `k <= (10n + 1)²` pela forte, e a ordem fica `G · (P² + P · n²)`. Os
critérios de parada custam um número fixo de passos por geração, e a relaxação
do `bound_gap` é calculada uma vez, em `n log n`.

A força bruta (`2ⁿ` planos, exponencial, só com `n <= 20`, Q13) e as duas
programações dinâmicas (pseudo-polinomiais, porque o custo cresce com `C` e
`Σr`, e não só com `n`) ficam **fora** do GA: servem só de referência nos
testes e na análise. Pela arquitetura (Q83), `ga/` não importa `references/`;
`tests/test_architecture.py` confere a importação, e `test_ga_stays_polynomial`
confere que o GA roda sem chamá-las.

### Achados nas instâncias grandes

Conferidos com `max_satisfaction`, `satisfaction_upper_bound` e `exact_pairs`
sobre `instances/` e `results/fronts/`. A melhor fronteira conhecida (Q24)
não chega ao maior `S` possível em nenhuma das 9 instâncias com `n >= 50`. É um
resultado da busca, não um defeito da medida.

| Instância | Maior S na melhor conhecida | Maior S possível (programação dinâmica) | Limite da relaxação |
| --------- | --------------------------- | --------------------------------------- | ------------------- |
| n050_i0   | 211                         | 227                                     | 228,11              |
| n050_i1   | 183                         | 204                                     | 204,82              |
| n050_i2   | 172                         | 193                                     | 193,67              |
| n100_i0   | 322                         | 389                                     | 389,77              |
| n100_i1   | 426                         | 506                                     | 507,19              |
| n100_i2   | 336                         | 395                                     | 395,21              |
| n200_i0   | 692                         | 887                                     | 887,25              |
| n200_i1   | 666                         | 832                                     | 832,50              |
| n200_i2   | 693                         | 891                                     | 891,40              |

Contra a fronteira exata de `exact_pairs`, o acerto do GA é bem menor que o da
T3, porque a T3 mede quanto uma execução concorda com as outras (Q24), e não a
distância até o ótimo. Os acertos são médias das 10 execuções de cada
instância. A última coluna é a média, nos planos do GA com `R > 0`, de
`(melhor S com risco até R - S) / melhor S com risco até R`: quanto de
satisfação falta para o melhor plano com o mesmo risco.

| Instância | Fronteira exata | Pontos exatos na melhor conhecida | Acerto na T3 | Acerto contra a exata | Busca aleatória contra a exata | Satisfação que falta, no mesmo risco |
| --------- | --------------- | --------------------------------- | ------------ | --------------------- | ------------------------------ | ------------------------------------ |
| n050_i0   | 208             | 132 de 170                        | 61,2 %       | 48,0 %                | 2,9 %                          | 3,0 %                                |
| n050_i1   | 176             | 95 de 142                         | 54,4 %       | 41,0 %                | 1,6 %                          | 3,7 %                                |
| n050_i2   | 163             | 94 de 128                         | 56,5 %       | 42,0 %                | 3,3 %                          | 4,0 %                                |
| n100_i0   | 340             | 99 de 206                         | 33,3 %       | 17,4 %                | 0,6 %                          | 6,2 %                                |
| n100_i1   | 428             | 92 de 237                         | 20,1 %       | 7,8 %                 | 0,6 %                          | 6,0 %                                |
| n100_i2   | 347             | 105 de 200                        | 46,3 %       | 23,9 %                | 0,7 %                          | 6,0 %                                |
| n200_i0   | 792             | 75 de 349                         | 12,0 %       | 1,7 %                 | 0,2 %                          | 8,3 %                                |
| n200_i1   | 715             | 65 de 331                         | 9,7 %        | 1,0 %                 | 0,3 %                          | 8,3 %                                |
| n200_i2   | 794             | 123 de 369                        | 14,7 %       | 3,9 %                 | 0,2 %                          | 6,9 %                                |

| Nº  | Decisão                                                                                                                                                                                                                                                                                                                                 | Motivo                                                                                                                                                                                                                                                                                                                    |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q76 | Limites de satisfação e de risco pelas relaxações (`problem/relaxation.py`, em `Fraction`), referências exatas por programação dinâmica e `check_front` fora do GA (`references/bounds.py`), a lacuna de satisfação como métrica e a parada opcional `bound_gap`, pela relaxação. O GA não chama nada exponencial ou pseudo-polinomial. | A lâmina 11 das Aulas 13 a 15 pede testes de validade e de limite. A programação dinâmica dá gabarito exato nas instâncias grandes, onde antes só havia a melhor conhecida (Q24), e a arquitetura (Q83) garante que ela não vire atalho do GA. A lacuna dá uma meta objetiva sem chamar referência exata durante a busca. |

## Arcabouço de execução programática (Q74)

Os experimentos novos seguem o fluxo das Aulas 13 a 15: configuração →
`run_all()` → `run(instância, parâmetros, semente)` → brutos → análise.
Os cinco scripts e os resultados históricos da entrega continuam funcionando.

`configs/exemplo.json` é o primeiro degrau: duas instâncias (n = 5 e 8),
duas sementes, GA e random, população 10 e 10 gerações, mais uma variação
isolada de cruzamento para 0,5. Gera 16 execuções em poucos segundos.
`python -m knapsack_ga.instances configs/exemplo.json` gera/confere o JSONL;
`python -m knapsack_ga.experiment configs/exemplo.json` executa a rodada.
Todos os caminhos de conjuntos são relativos à raiz atual, não à pasta configs.

### Formato da configuração

| Campo           | Regra                                                                                                                                                                                                                                                               |
| --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `name`          | Letras minúsculas, dígitos e hífen; igual ao nome do arquivo sem `.json`.                                                                                                                                                                                           |
| `description`   | Texto obrigatório com a pergunta do experimento.                                                                                                                                                                                                                    |
| `instance_sets` | Lista não vazia de `InstanceSetSpec` (Q73), com nomes únicos; JSONLs já existentes. Cada registro, semente, gerador e dado precisa coincidir com a especificação.                                                                                                   |
| `seeds`         | Inteiro de 1 a 100. Para o índice k, de 0 a seeds − 1, usa-se `100 * seed_da_instância + k` (Q56).                                                                                                                                                                  |
| `algorithms`    | Lista não vazia e sem repetições de `ga` e `random`; random exige ga.                                                                                                                                                                                               |
| `references`    | Booleano; calcula força bruta somente quando verdadeiro e n ≤ 20.                                                                                                                                                                                                   |
| `ga`            | Campos de `GAConfig`; `{}` usa todos os padrões.                                                                                                                                                                                                                    |
| `variations`    | Único campo opcional: parâmetro → lista de valores. A base tem rótulo `padrão`; cada alternativa tem rótulo `parâmetro=valor`, mudando só um campo. Valores iguais à base são pulados, e valores repetidos na mesma lista são recusados; não há produto cartesiano. |

Chaves desconhecidas são erros no topo, no GA, nas variações, nos conjuntos e
nos geradores. Tipos, faixas, arquivos e procedência são conferidos antes de
criar a pasta. `run_all` confere os conjuntos de novo para detectar alterações
posteriores à leitura da configuração.

### Ordem e arquivos brutos

`run_all(config, root, now=None)` cria uma pasta exclusiva
`results/raw/<name>-AAAAMMDDTHHMMSSZ-<commit curto>/`, com horário UTC (Q75). Se ela já existir,
recusa sem sobrescrever. Os conjuntos seguem a ordem da configuração, as
instâncias seguem n crescente e, dentro delas, percorrem-se configurações e
sementes. Cada GA é seguido pelo random com a mesma semente e exatamente as
avaliações efetivamente consumidas pelo GA. A base reparada usa o mesmo sorteio
inicial da Q18. Com penalidade, o GA pode começar com planos inviáveis; o
random mantém o reparo da linha de base Q25. Variações sem mudança de orçamento
repetem o random pareado; isso é esperado, não é uma segunda medida independente.

| Arquivo            | Conteúdo                                                                                                                                                                                                          |
| ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `config.json`      | Cópia byte a byte da configuração validada.                                                                                                                                                                       |
| `manifest.json`    | Commit, branch, ambiente, hashes das entradas e saídas, regra de sementes, horários, duração, contagens e status running/complete (Q75).                                                                          |
| `runs.csv`         | Uma linha por execução, com identificador sequencial a partir de 1, procedência da instância, algoritmo, configuração, parâmetros, semente, parada, tamanho da fronteira, maior satisfação, início UTC e duração. |
| `fronts.jsonl`     | `run_id`, `front` com planos `[bits, effort, satisfaction, risk]`, `archive_sizes` e `infeasible_counts`. Históricos incluem a população inicial; no random são null.                                             |
| `references.jsonl` | Uma linha por instância com `set`, `instance`, `n`, `exact_front` (mesmo formato dos planos) e `exact_seconds`. Os dois últimos são null quando a referência não foi pedida ou n > 20.                            |

Ordem das colunas de `runs.csv` (`RUNS_FIELDS`):

```text
run_id, set, instance, n, capacity, instance_seed, algorithm, setting,
population_size, generations, mutation_chance, crossover_rate,
tournament_size, dominance, max_evaluations, stagnation, penalty,
bound_gap, seed, generations_run, evaluations, stop_reason,
last_change_generation, archive_size, max_satisfaction, started_at, seconds
```

No random, os parâmetros de GA de `population_size` a `bound_gap`,
`generations_run` e `last_change_generation` ficam vazios; o motivo da parada é
`budget`. `time.perf_counter` mede só a chamada do algoritmo (Q27), excluindo
carregamento e serialização; `started_at` usa ISO 8601 com UTC explícito.
Cada execução é gravada com `flush()` antes da próxima, para conservar o que
terminou se houver uma queda. **Bruto nunca é editado à mão.** As rodadas de
conferência `results/raw/exemplo-*` ficam no `.gitignore`; o exemplo JSON e o
JSONL de entrada são versionados. A Q75 já está integrada: a pasta inclui o commit
curto, o manifesto nasce em running e é substituído atomicamente por complete ao
terminar. Uma queda conserva running. Por padrão, a árvore Git precisa estar limpa;
`--allow-dirty` permite conferência, registra dirty no manifesto e acrescenta
`-dirty` ao nome da pasta. A análise dos derivados chega na #47.

| Nº  | Decisão                                                                                                                                                                                                        | Motivo                                                                                                                           |
| --- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Q74 | Configurações validadas por `ExperimentConfig`, variações de um campo, execução por `run`/`run_all`, random pareado por orçamento e gravação incremental de configuração, execuções, fronteiras e referências. | Automatiza o laço experimental das Aulas 13 a 15, evita cópia de números da tela e preserva a comparação com as mesmas sementes. |

## Análise de brutos e resultados derivados (Q77)

`python -m knapsack_ga.experiment.analysis results/raw/<execução>` é a etapa só
para análise: não executa o GA nem a busca aleatória. `RawResults.load` exige
manifesto schema 1 em complete e confere os SHA-256 de todos os brutos registrados
(inclusive a configuração e o diff quando existir) e dos JSONLs de instâncias.
Confere também as colunas CSV, identificadores e contagens. A pasta bruta, as
instâncias e os dados da entrega permanecem inalterados.

### Métricas em analysis.csv

Uma linha por execução, na ordem de runs.csv. Os campos de run_id até seed são
copiados, sem mudar identificações, parâmetros ou sementes.

| Medida                                                                     | Regra                                                                                                                                                                                                |
| -------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| reference                                                                  | exact quando há fronteira exata gravada; senão best, união não dominada de todas as execuções do mesmo par conjunto/instância (Q24).                                                                 |
| reference_size, found, missed, dominated, hit_rate                         | compare (Q23) usa os pares S/R; hit_rate = found/reference_size.                                                                                                                                     |
| archive_size, max_satisfaction                                             | Quantidade de planos e maior S da fronteira efetivamente gravada.                                                                                                                                    |
| dp_max_satisfaction, satisfaction_gap                                      | Máximo pela DP da Q76 e (máximo − maior S)/máximo.                                                                                                                                                   |
| exact_hit_rate                                                             | Pares da execução que pertencem a exact_pairs, divididos pelo tamanho da fronteira exata. A DP é calculada uma vez por conjunto/instância e reaproveitada em todas as linhas, inclusive nas grandes. |
| violations                                                                 | Número de mensagens de check_front (Q76), com dominance da execução; random usa weak. Deve ser 0.                                                                                                    |
| generations_run, evaluations, stop_reason, last_change_generation, seconds | Copiados do bruto.                                                                                                                                                                                   |
| evaluations_to_last_change                                                 | population_size × (last_change_generation + 1); vazio no random.                                                                                                                                     |
| final_infeasible                                                           | Último infeasible_counts (Q71); vazio no random.                                                                                                                                                     |

### Resumos, pareamento e figuras

`summary.csv` agrupa por set, n, algorithm e setting e tem runs e, para cada
medida numérica, os sufixos _mean, _std, _min e _max. O desvio é amostral;
um único valor dá desvio zero, e medidas ausentes continuam vazias.
`summary.md` apresenta média ± desvio (mínimo a máximo), com vírgula decimal (Q58).
Quando um grupo contém n = 15 e 20, ganha também o resumo n = 15+20; n = 10
é controle e não entra nessa agregação (Q31).

`paired.csv` compara cada alternativa com padrão no mesmo conjunto, instância,
algoritmo e semente. Agrupa por set, n, algorithm e setting, com wins, ties,
losses e pairs, usando exact_hit_rate: maior taxa ganha. Sem base correspondente,
não há par. O pareamento não mistura GA com random nem conjuntos homônimos.

`figures.py` reutiliza o estilo da entrega: styled_axes, STYLE, SURFACE e MUTED
são exportados pelo pacote; INK fica interno. `make_report.py` importa esses
objetos, e compare_with_exact.py importa compare. compare_dominance.py importa
diretamente do pacote os quatro ajudantes comuns e mantém o STYLE próprio do G5.
Os ajudantes de tabelas permanecem em make_report.py.

Com variations, cada parâmetro gera sensibilidade_<parâmetro>.png: valores no x,
exact_hit_rate no y, pontos individuais e linha da mediana, com painel por conjunto
e n. Valores numéricos mantêm suas distâncias; valores nominais usam categorias.
Sem variações e com vários conjuntos, cenarios.png mostra barras de média e
desvio por conjunto e algoritmo, com painel por n.

### Manifesto dos derivados

Tudo fica em results/derived/<execução>/: analysis.csv, summary.csv, summary.md,
paired.csv, figures/ e manifest.json. O manifesto tem schema, raw_folder, inputs
(hashes de todos os arquivos lidos, inclusive manifesto bruto e instâncias), git
(commit, branch e dirty do código de análise), created_at com fuso e outputs
(hashes dos arquivos gerados). Pode-se refazer a análise; os três CSVs têm os
mesmos bytes para os mesmos brutos. O manifesto registra o horário da nova análise.
results/derived/exemplo-* fica no .gitignore, como as rodadas brutas de conferência.

| Nº  | Decisão                                                                                                                                                | Motivo                                                                                                                                           |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Q77 | RawResults valida a proveniência e gera métricas, resumos, comparação pareada e figuras a partir dos brutos, com manifesto separado para os derivados. | A lâmina 16 distingue o registro original da execução da análise refeita por script; cada número pode ser conferido sem executar o GA novamente. |

## Quebras de linha e hashes (Q86)

O Windows termina cada linha de texto com dois caracteres (CRLF, `\r\n`), e o
Linux com um (LF, `\n`). Sem regra, o Git do Windows (`core.autocrlf`) troca LF
por CRLF ao baixar os arquivos e CRLF por LF no commit. Os manifestos (Q75, Q77)
guardam o SHA-256 dos bytes gravados, e um caractere a mais em cada linha muda o
hash inteiro.

Na revisão de 29/10/2026, as quatro rodadas feitas no Windows não passavam na
conferência num clone Linux. Nas três da sensibilidade (Q78), `RawResults.load`
recusava o `config.json` ("SHA-256 diferente do manifesto"), e o `config.json`,
o `manifest.json` bruto e o `summary.md` derivado tinham sido gravados com CRLF e
guardados no Git com LF. Na do orçamento das grandes (Q85), o mesmo aconteceu
com o `manifest.json` bruto e o `summary.md`. Nos onze arquivos, o hash do
manifesto é exatamente o da versão CRLF, então os bytes originais foram
restaurados, e só depois dessa conferência. Nenhum valor mudou, e as outras 57
entradas dos manifestos já batiam.

| Nº  | Decisão                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Motivo                                                                                                                                                                                                                                                                                                                      |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q86 | `.gitattributes` marca `configs/`, `instances/` e `results/` como `-text`: o Git guarda e devolve os bytes exatos em qualquer sistema. O código grava todo texto com `newline="\n"` (manifestos, `summary.md`, instâncias, T6 e tabelas da entrega; os CSV e JSONL já fixavam a quebra), então o mesmo experimento dá os mesmos bytes no Windows e no Linux. `tests/experiment/test_committed_results.py` carrega cada pasta bruta versionada e confere todos os hashes de cada manifesto derivado. | Um hash só prova algo se o arquivo lido é o que foi gravado. Uma regra global `text eol=lf` mexeria nos 472 arquivos de `results/` já guardados com CRLF (as fronteiras da entrega, Q66). Restaurar os bytes provados pelo hash preserva as rodadas originais; rodá-las de novo mudaria os tempos e o ambiente registrados. |

## Sensibilidade (Q78)

Análise de sensibilidade da lâmina 14 e do texto-aula das Aulas 13 a 15 (seção
4.1): cada configuração muda um único parâmetro em relação à base, e os outros
ficam fixos. A base é a parametrização da [02] com teto de 2.000 gerações e
orçamento de 20.100 avaliações, para o orçamento mandar. As instâncias são de
calibração, geradas com sementes a partir de 5000, longe das 18 da entrega
(seção 4.2 do texto-aula). Toda conclusão abaixo vale para essas instâncias.

| Nº  | Decisão                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                             | Motivo                                                                                                                                                                                                                                                                                                                                          |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q78 | `GAConfig.evaluations_per_requirement` (desligado por padrão) dá a cada instância o orçamento `population_size + evaluations_per_requirement · n`, calculado por `GAConfig.for_size(n)` antes do laço; quando ligado, substitui `max_evaluations`. Em `runs.csv`, a coluna `max_evaluations` mostra o orçamento usado na instância, e o rótulo da variação mostra a regra. A sensibilidade roda 18 configurações (a base e 17 variações de um parâmetro só) em três degraus: `configs/sensibilidade-n10.json` (`n = 10`), `sensibilidade.json` (`n = 10, 15, 20`) e `sensibilidade-grandes.json` (`n = 50, 100`), com 3 instâncias por tamanho e 10 sementes. O gatilho vale só para as variações que mantêm o orçamento (cruzamento, mutação, torneio, população e penalidade): uma vence se tiver `exact_hit_rate` maior que a da `"padrão"` em mais da metade das 60 execuções pareadas com `n = 15` e `n = 20`. | O texto-aula (seção 6.1) dá a cada instância um orçamento proporcional ao tamanho, e a entrega usa 20.100 avaliações de `n = 10` a `n = 200`. As variações de orçamento, estagnação e lacuna do limite mudam o número de avaliações, então compará-las com a base pelo gatilho não seria justo (seção 4.2); elas respondem P7 e P8 sem gatilho. |

### Execução

| Degrau | Pasta em `results/raw/` e `results/derived/`     | Execuções | Duração |
| ------ | ------------------------------------------------ | --------- | ------- |
| 1      | `sensibilidade-n10-20261029T012248Z-77e2820`     | 540       | 271 s   |
| 2      | `sensibilidade-20261029T013304Z-a21c3a3`         | 1.620     | 874 s   |
| 3      | `sensibilidade-grandes-20261029T014739Z-e6c59ae` | 1.080     | 1.318 s |

Os três manifestos estão em `"complete"`, com `dirty: false`, e os três
`analysis.csv` têm `violations` 0 em todas as linhas. Máquina: Intel64 Family 6
Model 151 Stepping 2, Python 3.13.15. Conferências feitas antes da
interpretação:

- **Reprodutibilidade (lâmina 15):** o degrau 1 rodou duas vezes, e o SHA-256 de
  `fronts.jsonl` foi o mesmo nas duas (`be4a6606…`); a segunda pasta foi
  apagada.
- **Controle do orçamento por requisito:** com `n = 20`, o orçamento é 20.100,
  igual ao da `"padrão"`, e as 30 execuções pareadas têm `hit_rate`,
  `exact_hit_rate`, `archive_size` e `max_satisfaction` iguais. Com `n = 50`, o
  orçamento é 50.100, e as 30 execuções são iguais às de
  `"max_evaluations=50100"`.
- **Controle com `n = 10` (Q31):** o GA padrão acerta 99,6 % da fronteira exata
  nas instâncias de calibração, com 4 das 30 execuções abaixo de 100 %. Na
  entrega, o acerto foi de 99,8 %, com 2 das 30 abaixo.

### Resultados

Taxa de acerto contra a fronteira exata (`exact_hit_rate`, média das execuções)
e avaliações médias. Com `n = 10`, os números do degrau 1 e do degrau 2 são os
mesmos, porque as instâncias e as sementes são as mesmas. Fontes: `summary.md` e
`analysis.csv` de cada degrau.

| Configuração        | `n = 10` | `n = 15+20` | `n = 50` | `n = 100` | Avaliações (`n = 20` / `n = 100`) |
| ------------------- | -------- | ----------- | -------- | --------- | --------------------------------- |
| padrão              | 99,6 %   | 90,3 %      | 41,2 %   | 22,1 %    | 20.100 / 20.100                   |
| cruzamento 0,6      | 99,7 %   | 91,9 %      | 39,3 %   | 15,4 %    | 20.100 / 20.100                   |
| cruzamento 0,8      | 99,8 %   | 91,2 %      | 40,9 %   | 19,7 %    | 20.100 / 20.100                   |
| mutação 0,1         | 94,1 %   | 72,9 %      | 29,2 %   | 8,3 %     | 20.100 / 20.100                   |
| mutação 0,9         | 100,0 %  | 94,0 %      | 16,1 %   | 2,0 %     | 20.100 / 20.100                   |
| torneio 3           | 99,4 %   | 88,2 %      | 44,4 %   | 26,6 %    | 20.100 / 20.100                   |
| torneio 5           | 98,8 %   | 87,4 %      | 47,0 %   | 27,1 %    | 20.100 / 20.100                   |
| população 50        | 99,5 %   | 91,2 %      | 37,5 %   | 18,1 %    | 20.100 / 20.100                   |
| população 200       | 99,3 %   | 90,8 %      | 45,2 %   | 21,3 %    | 20.000 / 20.000                   |
| orçamento 5.100     | 97,9 %   | 84,1 %      | 15,3 %   | 0,2 %     | 5.100 / 5.100                     |
| orçamento 50.100    | 99,9 %   | 93,1 %      | 46,3 %   | 26,0 %    | 50.100 / 50.100                   |
| 1.000 por requisito | 99,3 %   | 90,1 %      | 46,3 %   | 27,9 %    | 20.100 / 100.100                  |
| estagnação 25       | 97,7 %   | 87,4 %      | 40,5 %   | 22,1 %    | 10.693 / 20.000                   |
| estagnação 50       | 98,9 %   | 89,2 %      | 41,2 %   | 22,1 %    | 17.207 / 20.100                   |
| penalidade 1        | 99,2 %   | 90,4 %      | 41,5 %   | 21,0 %    | 20.100 / 20.100                   |
| penalidade 10       | 98,2 %   | 88,6 %      | 42,3 %   | 21,8 %    | 20.100 / 20.100                   |
| lacuna 0,05         | 84,8 %   | 85,1 %      | 41,2 %   | 22,1 %    | 17.777 / 20.100                   |
| lacuna 0,1          | 40,2 %   | 50,7 %      | 41,2 %   | 22,1 %    | 6.947 / 20.100                    |

Com `n = 10`, a estagnação 25 para em média com 4.500 avaliações, e a lacuna
0,05, com 8.457. Com população 200, o orçamento de 20.100 dá 99 gerações
(20.000 avaliações, 0,5 % a menos que a base).

Gatilho (`paired.csv` do degrau 2, `n = 15` e `n = 20`, 60 pares cada):

| Configuração   | Vence | Empata | Perde | Resultado                |
| -------------- | ----- | ------ | ----- | ------------------------ |
| mutação 0,9    | 44    | 13     | 3     | vence                    |
| cruzamento 0,6 | 34    | 14     | 12    | vence                    |
| população 50   | 31    | 14     | 15    | vence                    |
| cruzamento 0,8 | 30    | 16     | 14    | não vence (metade exata) |
| penalidade 1   | 25    | 12     | 23    | não vence                |
| população 200  | 25    | 16     | 19    | não vence                |
| penalidade 10  | 12    | 16     | 32    | não vence                |
| torneio 3      | 11    | 10     | 39    | não vence                |
| torneio 5      | 11    | 12     | 37    | não vence                |
| mutação 0,1    | 0     | 0      | 60    | não vence                |

Figuras: `results/derived/sensibilidade-20261029T013304Z-a21c3a3/figures/` e `results/derived/sensibilidade-grandes-20261029T014739Z-e6c59ae/figures/`, uma por parâmetro
(`sensibilidade_<parâmetro>.png`).

### Interpretação

- **P6, parâmetros com o mesmo orçamento.** Com `n = 15` e `n = 20`, a mutação
  é o parâmetro que mais pesa: 0,9 acerta 94,0 %, e 0,1 cai para 72,9 %, contra
  90,3 % da base. Cruzamento abaixo de 1 e população 50 ganham pouco (cerca de 1
  ponto), e torneio maior perde de 2 a 3 pontos. Nas grandes, o efeito se
  inverte: com `n = 100`, mutação 0,9 cai para 2,0 % e cruzamento 0,6 para
  15,4 %, enquanto torneio 5 sobe para 27,1 %. Mais mutação ajuda a cobrir uma
  fronteira pequena, mas espalha a busca quando o espaço é grande, e um
  torneio maior concentra a busca perto da fronteira. Esse é o limite da
  análise de um parâmetro por vez: o melhor valor depende do tamanho, como na
  aula o melhor `p` dependia do orçamento.
- **P7, orçamento.** Mais avaliações ajudam em todo tamanho, e muito mais nas
  grandes: com `n = 100`, o acerto vai de 0,2 % (5.100) para 22,1 % (20.100) e
  26,0 % (50.100). Com o orçamento fixo de 20.100, o acerto médio vai de 99,6 %
  (`n = 10`) a 22,1 % (`n = 100`), uma faixa de 77,5 pontos; com 1.000 por
  requisito, vai de 99,3 % a 27,9 %, 71,4 pontos. O orçamento proporcional
  varia menos entre os tamanhos, mas pouco, e custa 5 vezes mais avaliações com
  `n = 100`.
- **P8, parada antecipada.** A estagnação 25 economiza de 47 % (`n = 20`) a 78 %
  (`n = 10`) das avaliações e custa de 2 a 3 pontos de acerto; nas grandes, o
  arquivo continua mudando, e ela quase nunca para antes. A lacuna do limite
  superior só para nas pequenas: com 0,05, custa 15 pontos com `n = 10`; com
  0,1, para cedo demais e acerta cerca de metade. Com `n ≥ 50`, o GA fica longe
  do limite da relaxação (Q76), e nenhuma das duas lacunas é alcançada.
- **P9, reparo ou penalidade.** No mesmo orçamento, a penalidade com peso 1
  empata com o reparo (90,4 % contra 90,3 %; 25 vitórias e 23 derrotas), e com
  peso 10 perde (88,6 %). O reparo continua o padrão.
- **Gatilho.** Mutação 0,9, cruzamento 0,6 e população 50 vencem a base em mais
  da metade dos pares com `n = 15` e `n = 20`. Pela regra fixada antes de rodar,
  elas seguiram para a #77, que as rodou nas 18 instâncias da entrega
  (subseção abaixo). Como as três perdem para a base com `n = 50` e
  `n = 100`, a #77 olhou todos os tamanhos antes de decidir.

### Vencedoras nas instâncias da entrega (#77)

As três variações que venceram o gatilho rodaram nas 18 instâncias da entrega
(`configs/entrega-vencedores.json`), contra a base de 20.100 avaliações. A
base usa o teto de 2.000 gerações da sensibilidade, para a população 50 rodar
401 gerações com o mesmo orçamento; com população 100, ela para em 200
gerações e é o GA da entrega. As instâncias vêm de
`instances/entrega-pequenas.jsonl` e `entrega-grandes.jsonl`, gerados pela
regra de sementes da entrega (Q56) e iguais aos 18 JSONs de `instances/` e ao
`instances/base.jsonl` da Q81. Regra da #77, aplicada a cada tamanho: uma variação só troca a parametrização
da [02] se o acerto médio contra a fronteira exata não ficar abaixo do da base
em nenhum tamanho. Toda conclusão vale para essas instâncias geradas.

Execução: `results/raw/entrega-vencedores-20261029T033339Z-0d3b56c/` e
`results/derived/entrega-vencedores-20261029T033339Z-0d3b56c/`, 720 execuções
do GA em 686 s, manifesto `"complete"` com `dirty: false` e `violations` 0 em
todas as linhas. Máquina: Intel64 Family 6 Model 151 Stepping 2, GenuineIntel,
Python 3.13.15. A execução rodou em parte junto com a da #79, então os tempos
são aproximados. Conferências: as 180 fronteiras da base são idênticas às do
GA em `results/fronts/`, e o acerto da base contra a exata nas instâncias
grandes é o da tabela da seção "Limites e validação da fronteira".

#### Resultados

Acerto contra a fronteira exata (`exact_hit_rate`, média das 30 execuções de
cada tamanho, `analysis.csv`):

| Configuração   | `n = 10` | `n = 15` | `n = 20` | `n = 50` | `n = 100` | `n = 200` |
| -------------- | -------- | -------- | -------- | -------- | --------- | --------- |
| base (entrega) | 99,8 %   | 93,5 %   | 84,3 %   | 43,7 %   | 16,4 %    | 2,2 %     |
| mutação 0,9    | 100,0 %  | 97,0 %   | 86,5 %   | 22,1 %   | 1,3 %     | 0,1 %     |
| cruzamento 0,6 | 99,9 %   | 95,2 %   | 86,0 %   | 40,6 %   | 10,7 %    | 0,1 %     |
| população 50   | 99,9 %   | 95,7 %   | 82,4 %   | 39,7 %   | 10,8 %    | 2,3 %     |

Pareamento com a base em `exact_hit_rate` (vence/empata/perde, 30 pares por
tamanho, `paired.csv`):

| Configuração   | `n = 10` | `n = 15` | `n = 20` | `n = 50` | `n = 100` | `n = 200` |
| -------------- | -------- | -------- | -------- | -------- | --------- | --------- |
| mutação 0,9    | 2/28/0   | 24/6/0   | 17/5/8   | 0/0/30   | 0/0/30    | 0/12/18   |
| cruzamento 0,6 | 2/27/1   | 18/8/4   | 18/5/7   | 9/1/20   | 1/0/29    | 1/11/18   |
| população 50   | 1/29/0   | 18/8/4   | 8/3/19   | 3/0/27   | 1/0/29    | 15/2/13   |

#### Interpretação

- **Nenhuma das três passa na regra da #77.** Cada uma fica abaixo da base em
  pelo menos um tamanho:
  - mutação 0,9: pior com `n = 50`, `n = 100` e `n = 200`; a maior queda é
    com `n = 50`, 22,1 % contra 43,7 %.
  - cruzamento 0,6: pior com `n = 50`, `n = 100` e `n = 200`; a maior queda é
    com `n = 100`, 10,7 % contra 16,4 %.
  - população 50: pior com `n = 20`, `n = 50` e `n = 100`; a maior queda é com
    `n = 100`, 10,8 % contra 16,4 %.
- **O ganho nas pequenas não compensa a perda nas grandes.** Nas instâncias da
  entrega, como nas de calibração, mais mutação e menos cruzamento ajudam a
  cobrir uma fronteira pequena, mas espalham a busca quando o espaço tem `2ⁿ`
  planos com `n` grande. A parametrização da [02] (mutação 0,5, cruzamento 1,
  população 100) fica, e a [02] não muda.
- **Limite.** A regra compara médias por tamanho, uma configuração por vez. Uma
  parametrização diferente por tamanho, como a Q85 faz com o orçamento, seria
  outra decisão, com o seu próprio gatilho.

## Orçamento das instâncias grandes (Q85)

A #48 mediu o orçamento proporcional a `n` até `n = 100`, sem gatilho para as
variações de orçamento. Esta execução responde a P13 com `n = 50`, `100` e
`200` e transforma o resultado numa decisão, a Q85, registrada na [02]. A
configuração é `configs/orcamento-grandes.json`: a base e a variação
`evaluations_per_requirement=1000` da #48, nas instâncias de
`instances/calibracao-grandes-200.jsonl`. As de `n = 50` e `100` são as mesmas
de `calibracao-grandes.jsonl` (linha a linha, exceto a chave `set`), e as de
`n = 200` usam as sementes 7000 a 7002. Toda conclusão abaixo vale para essas
instâncias de calibração geradas.

Execução: `results/raw/orcamento-grandes-20261029T022854Z-2f18e93/` e `results/derived/orcamento-grandes-20261029T022854Z-2f18e93/`, 180 execuções em
1.212 s, manifesto `"complete"` com `dirty: false` e `violations` 0 em todas as
linhas. Máquina: Intel64 Family 6 Model 151 Stepping 2, Python 3.13.15. Durante
a execução, a máquina também rodou outras tarefas, então os tempos são
aproximados; a comparação entre as duas configurações vale porque elas rodaram
intercaladas, instância a instância.

Conferências antes de interpretar:

- **Reprodutibilidade (lâmina 15):** a configuração rodou duas vezes, e o
  SHA-256 de `fronts.jsonl` foi o mesmo nas duas (`bc9a97bb…`); a segunda
  pasta foi apagada.
- **Controle contra a #48:** as linhas `"padrão"` de `n = 50` e `n = 100` têm
  `exact_hit_rate`, `archive_size` e `max_satisfaction` iguais às do degrau 3
  da #48, e as da variação com `n = 50` são iguais às de
  `"max_evaluations=50100"` (0 diferenças nos 90 pares). O `hit_rate` difere em
  todas, e isso é esperado: nas instâncias grandes ele é medido contra a melhor
  conhecida, a união das execuções da mesma pasta (Q24). A #48 junta 18
  configurações, e esta junta 2; em `n050_i0`, a melhor conhecida tem 155
  pontos na #48 e 139 aqui.
- **Garantia do orçamento:** em `paired.csv`, a variação tem 0 perdas em
  `exact_hit_rate` nos três tamanhos, como a seção "Por quê" da #58 prevê:
  com a mesma semente, as primeiras 200 gerações são as da base, e cada
  geração a mais só mantém ou melhora o arquivo.

### Resultados

Média ± desvio (mínimo a máximo) das 30 execuções de cada tamanho
(`analysis.csv`). `satisfaction_gap` é `(máximo − maior S)/máximo`, com o
máximo da programação dinâmica (Q76).

| `n` | Configuração        | Avaliações | `satisfaction_gap`            | `exact_hit_rate`              | Tempo (s)    |
| --- | ------------------- | ---------- | ----------------------------- | ----------------------------- | ------------ |
| 50  | padrão              | 20.100     | 0,178 ± 0,024 (0,124 a 0,216) | 0,412 ± 0,030 (0,341 a 0,470) | 0,85 ± 0,07  |
| 50  | 1.000 por requisito | 50.100     | 0,161 ± 0,022 (0,124 a 0,199) | 0,463 ± 0,024 (0,424 a 0,512) | 2,15 ± 0,11  |
| 100 | padrão              | 20.100     | 0,236 ± 0,020 (0,176 a 0,265) | 0,221 ± 0,026 (0,171 a 0,264) | 1,29 ± 0,10  |
| 100 | 1.000 por requisito | 100.100    | 0,219 ± 0,017 (0,176 a 0,252) | 0,279 ± 0,021 (0,244 a 0,320) | 9,65 ± 2,96  |
| 200 | padrão              | 20.100     | 0,291 ± 0,018 (0,249 a 0,319) | 0,033 ± 0,037 (0,000 a 0,112) | 2,24 ± 0,71  |
| 200 | 1.000 por requisito | 200.100    | 0,264 ± 0,029 (0,213 a 0,313) | 0,217 ± 0,027 (0,181 a 0,277) | 24,19 ± 5,34 |

Pareamento em `exact_hit_rate` (`paired.csv`, 30 pares por tamanho):

| `n` | Vence | Empata | Perde |
| --- | ----- | ------ | ----- |
| 50  | 29    | 1      | 0     |
| 100 | 30    | 0      | 0     |
| 200 | 30    | 0      | 0     |

Figura: `results/derived/orcamento-grandes-20261029T022854Z-2f18e93/figures/sensibilidade_evaluations_per_requirement.png`.

### Interpretação

- **P13.** Com 1.000 avaliações por requisito, a lacuna de satisfação cai 1,6
  ponto com `n = 50`, 1,7 com `n = 100` e 2,7 com `n = 200`, e o acerto contra
  a fronteira exata sobe 5,1, 5,8 e 18,4 pontos. O ganho cresce com `n`: com
  20.100 avaliações, o GA quase não acha pontos da fronteira exata com
  `n = 200` (3,3 %), e com 200.100 acha 21,7 %. O custo também cresce: cerca de
  2,5 vezes o tempo com `n = 50`, 7,5 com `n = 100` e 11 com `n = 200`.
- **Gatilho.** A variação vence a base em mais da metade dos 30 pares nos três
  tamanhos e tem lacuna média menor em todos. Por isso, a Q85 adota o orçamento
  de 1.000 avaliações por requisito para os experimentos com `n ≥ 50`, e a #79
  rodou a entrega com ele, sem substituir os resultados de 26/10 (subseção
  abaixo).
- **Limite.** Mesmo com 10 vezes mais avaliações, a lacuna com `n = 200` fica
  perto de 26 %: o orçamento ajuda, mas não leva o GA ao ótimo nas grandes.
  Outras mudanças (mutação por bit, reparo guiado) mudam os sorteios desde a
  geração 1 e ficam fora desta decisão, como a #58 registra.

### Entrega com o orçamento da Q85 (#79)

A Q85 foi aplicada às 18 instâncias da entrega com duas configurações, porque
cada arquivo tem um único bloco `ga` (Q74):
`configs/entrega-orcamento-pequenas.json` (`n ≤ 20`, parametrização da [02]) e
`configs/entrega-orcamento-grandes.json` (`n ≥ 50`, 1.000 avaliações por
requisito; teto de 3.000 gerações, para a parada sair pelo orçamento). As duas
rodam o GA e a busca aleatória de mesmo orçamento (Q25), com 10 sementes por
instância. Os conjuntos `instances/entrega-pequenas.jsonl` e
`entrega-grandes.jsonl` saem da regra de sementes da entrega (Q56,
`seed_offset` 0) e têm as mesmas instâncias e sementes dos 18 JSONs de
`instances/`. São as instâncias do `instances/base.jsonl` da Q81, separadas
por tamanho, porque cada configuração usa só as suas. Toda conclusão abaixo
vale para essas instâncias geradas.

| Configuração | Pasta em `results/raw/` e `results/derived/`          | Execuções | Duração |
| ------------ | ----------------------------------------------------- | --------- | ------- |
| pequenas     | `entrega-orcamento-pequenas-20261029T031958Z-fa7599b` | 180       | 97 s    |
| grandes      | `entrega-orcamento-grandes-20261029T032137Z-fa7599b`  | 180       | 2.761 s |

Os dois manifestos estão em `"complete"`, com `dirty: false`, e os dois
`analysis.csv` têm `violations` 0 em todas as linhas. Máquina: Intel64 Family
6 Model 151 Stepping 2, GenuineIntel, Python 3.13.15. A execução das grandes
rodou em parte junto com a da #77, então os tempos são aproximados.

Conferências:

- **Pequenas:** as 180 fronteiras (90 do GA e 90 da busca aleatória) são
  idênticas às de `results/fronts/`, e o acerto por instância é o da T2.
  `experiments/verify_base.py` (Q81) confirma: 9 exatas, 90 do GA e 90 da
  busca aleatória idênticas, e as 180 taxas de acerto idênticas.
- **Garantia do orçamento:** com a mesma semente, as primeiras 200 gerações
  são as da entrega, e o arquivo só mantém ou melhora depois delas. Nas 90
  execuções do GA com `n ≥ 50`, nenhum par da fronteira exata achado pela
  entrega se perdeu com o orçamento da Q85.
- **Antes:** o acerto da entrega contra a exata, recalculado com `exact_pairs`
  sobre `results/fronts/`, é o da tabela da #46 em todas as 9 instâncias.
- **Paradas:** todas as execuções do GA pararam pelo orçamento
  (`"evaluations"`), e todas as da busca aleatória, pelo orçamento pareado
  (`"budget"`).

#### Resultados

Por instância, antes (entrega de 26/10, 20.100 avaliações, tabelas da seção
"Limites e validação da fronteira") e depois (Q85):

| Instância | Avaliações       | GA contra a exata | Busca aleatória contra a exata | Maior S conhecido | Maior S possível |
| --------- | ---------------- | ----------------- | ------------------------------ | ----------------- | ---------------- |
| n050_i0   | 20.100 → 50.100  | 48,0 % → 52,6 %   | 2,9 % → 3,3 %                  | 211 → 211         | 227              |
| n050_i1   | 20.100 → 50.100  | 41,0 % → 45,6 %   | 1,6 % → 2,0 %                  | 183 → 186         | 204              |
| n050_i2   | 20.100 → 50.100  | 42,0 % → 47,4 %   | 3,3 % → 3,7 %                  | 172 → 179         | 193              |
| n100_i0   | 20.100 → 100.100 | 17,4 % → 24,0 %   | 0,6 % → 0,6 %                  | 322 → 328         | 389              |
| n100_i1   | 20.100 → 100.100 | 7,8 % → 19,6 %    | 0,6 % → 0,9 %                  | 426 → 426         | 506              |
| n100_i2   | 20.100 → 100.100 | 23,9 % → 29,3 %   | 0,7 % → 0,8 %                  | 336 → 336         | 395              |
| n200_i0   | 20.100 → 200.100 | 1,7 % → 18,0 %    | 0,2 % → 0,3 %                  | 692 → 702         | 887              |
| n200_i1   | 20.100 → 200.100 | 1,0 % → 20,1 %    | 0,3 % → 0,3 %                  | 666 → 670         | 832              |
| n200_i2   | 20.100 → 200.100 | 3,9 % → 20,8 %    | 0,2 % → 0,3 %                  | 693 → 700         | 891              |

Por tamanho, média ± desvio das 30 execuções (`analysis.csv` das grandes):

| `n` | Avaliações | GA contra a exata | Busca aleatória contra a exata | Lacuna de satisfação do GA | Tempo do GA | Tempo da busca |
| --- | ---------- | ----------------- | ------------------------------ | -------------------------- | ----------- | -------------- |
| 50  | 50.100     | 48,5 % ± 3,5      | 3,0 %                          | 17,4 % ± 3,1               | 2,3 s       | 1,7 s          |
| 100 | 100.100    | 24,3 % ± 4,3      | 0,8 %                          | 24,3 % ± 2,9               | 6,2 s       | 8,1 s          |
| 200 | 200.100    | 19,6 % ± 1,8      | 0,3 %                          | 24,1 % ± 3,6               | 22,4 s      | 51,3 s         |

#### Interpretação

- **O orçamento da Q85 aumenta o acerto do GA nas 9 instâncias grandes da
  entrega.** O ganho vai de 4,6 a 19,1 pontos de acerto contra a fronteira
  exata. Com `n = 200`, o GA passa de 1,0 % a 3,9 % para 18,0 % a 20,8 %; com
  `n = 50`, de 41,0 % a 48,0 % para 45,6 % a 52,6 %.
- **A busca aleatória continua longe do GA.** Com o mesmo orçamento, ela fica
  abaixo do GA em todas as 9 instâncias: sortear mais planos quase não acha
  pontos da fronteira exata quando o espaço tem `2ⁿ` planos.
- **O GA continua longe do ótimo nas maiores.** Com `n = 200`, ainda falta em
  média 24,1 % da maior satisfação possível. O orçamento ajuda, como a Q85
  previu, mas não fecha a lacuna.
- **O custo é o tempo:** com `n = 200`, cada execução do GA leva cerca de
  22,4 s, contra cerca de 2,2 s com 20.100 avaliações nesta mesma máquina
  (base da #58).

## Cenários (Q79)

| Nº  | Decisão                                                                                                                                                                                                                                                                                                                                                                                          | Motivo                                                                                                                                                                                                                                     |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Q79 | Rodar GA e busca aleatória, com o mesmo orçamento e a parametrização da [02] (com a Q85 nas instâncias com `n ≥ 50`), em cinco cenários que mudam um campo do gerador por vez: horas da equipe com 30 %, 50 % e 70 % de `Σ eᵢ` (`capacity_ratio`) e ligação entre satisfação e risco com `d` de -1 a 1, de -2 a 2 e de -4 a 4 (`risk_shift_range`). Todos os conjuntos usam `seed_offset` 10000. | A lâmina 12 das Aulas 13 a 15 pede vários cenários (representatividade, generalização e não determinismo), e a lâmina 13 pede variar o jeito como os dados se espalham. Até aqui, toda conclusão valia só para `C = 50 %` e `d` de -2 a 2. |

As configurações são `configs/cenarios-n10.json` (`n = 10`),
`configs/cenarios.json` (`n = 10, 15, 20`) e `configs/cenarios-grandes.json`
(`n = 50, 100`), com os conjuntos `instances/cenarios-<cenário>[-n10|-grandes].jsonl`:
`horas30`, `horas50` (a referência, igual ao gerador padrão), `horas70`,
`ligacao1` e `ligacao4`. Cada configuração tem 3 instâncias por tamanho, 10
sementes, GA e busca aleatória (Q25) e referências exatas (força bruta até
`n = 20`, `exact_pairs` acima, Q76). Toda conclusão abaixo vale para essas
instâncias geradas.

**Pares de instâncias.** Com a mesma semente, `horas30` e `horas70` têm os
mesmos requisitos de `horas50` e mudam só `C`: conferido nas 18 instâncias de
cada cenário.
Já `ligacao1` e `ligacao4` mantêm os esforços e `C`, mas não só o risco: como
sortear `d` numa faixa de outro tamanho consome o gerador de outro jeito, a
satisfação dos requisitos seguintes também muda (85 de 135 requisitos em
`ligacao1` e 67 de 135 em `ligacao4` com `n = 10, 15, 20`). Por isso, a
comparação da ligação muda a ligação e parte das satisfações, e não um campo
só.

### Execução

| Degrau | Execução                                                 | Execuções | Duração |
| ------ | -------------------------------------------------------- | --------- | ------- |
| 1      | `results/raw/cenarios-n10-20261029T051309Z-a106167/`     | 300       | 96 s    |
| 2      | `results/raw/cenarios-20261029T051446Z-a106167/`         | 900       | 364 s   |
| 3      | `results/raw/cenarios-grandes-20261029T054101Z-0c333ab/` | 600       | 2.232 s |

Os três manifestos estão `"complete"`, com `dirty: false`, e nenhuma linha de
`analysis.csv` tem violação. Máquina: AMD Ryzen 5 5500U, Python 3.13.15. Os
derivados estão nas pastas de mesmo nome em `results/derived/`.

O degrau 3 segue a Q85: com `n ≥ 50`, o GA usa 1.000 avaliações por requisito
(`"generations": 3000`, `"evaluations_per_requirement": 1000`), e a busca
aleatória recebe o mesmo orçamento. Uma primeira rodada do degrau 3, com as
20.100 avaliações da entrega, ficou em
`results/raw/cenarios-grandes-20261029T052056Z-a106167/` (commit `a106167`,
quando `configs/cenarios-grandes.json` ainda tinha `"ga": {}`); ela serve de
comparação abaixo. O degrau 1 repete as instâncias e as sementes de `n = 10` do
degrau 2 (mesmo `seed_offset`) e deu os mesmos números; a tabela usa só o
degrau 2.

### Resultados

Médias de 30 execuções por linha (3 instâncias × 10 sementes): `n ≤ 20` do
degrau 2 e `n ≥ 50` do degrau 3. "GA vence / empata / perde" compara o acerto
contra a fronteira exata da execução do GA com o da busca aleatória de mesma
semente. A última coluna conta os pares em que a busca aleatória achou um plano
com mais satisfação que o maior do GA.

| `n` | Cenário    | GA contra a exata | Busca aleatória contra a exata | GA vence / empata / perde | Fronteira exata (média) | Maior `S`: busca acima do GA |
| --- | ---------- | ----------------- | ------------------------------ | ------------------------- | ----------------------- | ---------------------------- |
| 10  | `horas30`  | 98,3 %            | 100,0 %                        | 0 / 23 / 7                | 15,7                    | 3 de 30                      |
| 10  | `horas50`  | 99,4 %            | 100,0 %                        | 0 / 26 / 4                | 24,7                    | 2 de 30                      |
| 10  | `horas70`  | 98,9 %            | 100,0 %                        | 0 / 20 / 10               | 30,3                    | 10 de 30                     |
| 10  | `ligacao1` | 98,7 %            | 100,0 %                        | 0 / 18 / 12               | 35,7                    | 9 de 30                      |
| 10  | `ligacao4` | 99,0 %            | 100,0 %                        | 0 / 24 / 6                | 19,7                    | 4 de 30                      |
| 15  | `horas30`  | 89,2 %            | 96,3 %                         | 1 / 1 / 28                | 33,7                    | 27 de 30                     |
| 15  | `horas50`  | 93,4 %            | 85,4 %                         | 23 / 1 / 6                | 45,3                    | 22 de 30                     |
| 15  | `horas70`  | 96,7 %            | 75,6 %                         | 30 / 0 / 0                | 55,7                    | 24 de 30                     |
| 15  | `ligacao1` | 96,5 %            | 92,7 %                         | 20 / 4 / 6                | 59,3                    | 20 de 30                     |
| 15  | `ligacao4` | 94,9 %            | 79,8 %                         | 28 / 0 / 2                | 35,3                    | 19 de 30                     |
| 20  | `horas30`  | 83,7 %            | 49,4 %                         | 30 / 0 / 0                | 50,3                    | 30 de 30                     |
| 20  | `horas50`  | 86,1 %            | 24,3 %                         | 30 / 0 / 0                | 70,0                    | 27 de 30                     |
| 20  | `horas70`  | 87,3 %            | 23,4 %                         | 30 / 0 / 0                | 85,3                    | 28 de 30                     |
| 20  | `ligacao1` | 83,6 %            | 36,0 %                         | 30 / 0 / 0                | 74,7                    | 30 de 30                     |
| 20  | `ligacao4` | 87,9 %            | 16,8 %                         | 30 / 0 / 0                | 55,0                    | 18 de 30                     |
| 50  | `horas30`  | 45,1 %            | 2,1 %                          | 30 / 0 / 0                | 152,7                   | 17 de 30                     |
| 50  | `horas50`  | 43,3 %            | 1,7 %                          | 30 / 0 / 0                | 204,7                   | 22 de 30                     |
| 50  | `horas70`  | 47,3 %            | 1,3 %                          | 30 / 0 / 0                | 239,0                   | 26 de 30                     |
| 50  | `ligacao1` | 47,3 %            | 2,4 %                          | 30 / 0 / 0                | 204,7                   | 30 de 30                     |
| 50  | `ligacao4` | 43,2 %            | 2,4 %                          | 30 / 0 / 0                | 167,0                   | 20 de 30                     |
| 100 | `horas30`  | 17,9 %            | 0,9 %                          | 30 / 0 / 0                | 288,3                   | 22 de 30                     |
| 100 | `horas50`  | 30,1 %            | 0,7 %                          | 30 / 0 / 0                | 383,0                   | 30 de 30                     |
| 100 | `horas70`  | 29,0 %            | 0,5 %                          | 30 / 0 / 0                | 457,7                   | 30 de 30                     |
| 100 | `ligacao1` | 30,5 %            | 0,9 %                          | 30 / 0 / 0                | 407,3                   | 27 de 30                     |
| 100 | `ligacao4` | 27,5 %            | 0,7 %                          | 30 / 0 / 0                | 340,7                   | 27 de 30                     |

Efeito do orçamento da Q85 no acerto do GA (20.100 avaliações → 1.000 por
requisito), nas mesmas instâncias e sementes:

| `n` | `horas30`       | `horas50`       | `horas70`       | `ligacao1`      | `ligacao4`      |
| --- | --------------- | --------------- | --------------- | --------------- | --------------- |
| 50  | 35,1 % → 45,1 % | 37,9 % → 43,3 % | 40,7 % → 47,3 % | 42,7 % → 47,3 % | 37,7 % → 43,2 % |
| 100 | 7,1 % → 17,9 %  | 21,6 % → 30,1 % | 20,3 % → 29,0 % | 24,8 % → 30,5 % | 19,4 % → 27,5 % |

Figuras: `cenarios.png` em `results/derived/cenarios-20261029T051446Z-a106167/figures/`
(`n = 10, 15, 20`) e em `results/derived/cenarios-grandes-20261029T054101Z-0c333ab/figures/`
(`n = 50, 100`).

### Interpretação

- **P10, horas da equipe.** Com `n ≥ 20`, o GA fica acima da busca aleatória
  nos três cenários de horas e vence todos os 270 pares. Com `n = 15` e poucas
  horas (`horas30`), a busca aleatória ganha 28 dos 30 pares (96,3 % contra
  89,2 %): com `C` em 30 %, cabem poucos requisitos, o espaço de planos válidos
  fica pequeno, e 20.100 sorteios reparados cobrem quase tudo. Poucas horas
  também são o cenário mais difícil para o GA com `n = 100`: 17,9 %, contra
  30,1 % com 50 %.
- **P11, ligação entre satisfação e risco.** Com `n ≥ 20`, o GA vence todos os
  180 pares com a ligação forte e com a fraca. Com `n = 15`, vence 20 dos 30
  com `ligacao1` e 28 dos 30 com `ligacao4`; a vantagem é menor com a ligação
  forte (96,5 % contra 92,7 %).
- **P12, tamanho da fronteira exata.** Em todos os tamanhos, mais horas dão uma
  fronteira maior (`horas30 < horas50 < horas70`), e a ligação forte dá uma
  fronteira maior que a fraca. Uma explicação provável: com `r ≈ s`, quase
  todo aumento de satisfação custa risco, então muitos planos ficam lado a lado
  sem que um domine o outro; com `d` de -4 a 4, há requisitos baratos em risco
  que dominam muitos planos.
- **Orçamento (Q85).** Nos cinco cenários, 1.000 avaliações por requisito
  aumentam o acerto do GA com `n = 50` (de 4,6 a 10,0 pontos) e com `n = 100`
  (de 5,7 a 10,8 pontos). A decisão da Q85, tomada nas instâncias de
  calibração com `C = 50 %`, vale também com outras horas e outra ligação,
  nas instâncias geradas.
- **Controle `n = 10` (Q31).** A busca aleatória acerta 100 % em todos os
  cenários, e o GA de 98,3 % a 99,4 %: com 1.024 planos possíveis, 20.100
  sorteios cobrem o espaço, e o GA ainda deixa escapar um ou dois pontos.
- **O extremo de maior satisfação.** Em todos os cenários com `n ≥ 15`, a busca
  aleatória acha, em pelo menos 17 dos 30 pares, um plano com mais satisfação
  que o maior do GA, embora acerte muito menos da fronteira. O orçamento da Q85
  não muda isso. Já acontecia na entrega de 26/10 (execução
  `base-20261029T034816Z-22e8c0c`: 25, 26, 27, 30 e 29 dos 30 pares com
  `n = 15, 20, 50, 100, 200`). Nas instâncias geradas, o GA cobre bem o meio e
  a parte de baixo risco da fronteira e chega menos perto do plano de maior
  satisfação. A causa não foi medida; as hipóteses estão abaixo.

### Melhorias sugeridas (não implementadas)

Nenhuma entrou nesta issue. Cada uma muda o GA e precisaria de uma decisão
nova e de um experimento de uma variação por vez (lâmina 14):

- **Reparo guloso por razão.** `RandomRepair` tira requisitos ao acaso até o
  plano caber. Tirar primeiro o de menor `sᵢ / eᵢ` manteria planos de
  satisfação alta e pode recuperar o extremo que a busca aleatória acha.
- **Diversidade na seleção.** O torneio por número de dominadores (Q8) empata
  todos os planos não dominados; desempatar pelo plano mais isolado na
  fronteira (distância aos vizinhos) espalharia a população até os extremos.
- **Poucas horas e muitos requisitos.** `horas30` com `n = 100` continua o caso
  mais difícil mesmo com a Q85 (17,9 %). Um orçamento maior ou o reparo guloso
  seriam os primeiros testes.

## Alternativas consideradas e não adotadas

Pela regra YAGNI do `CLAUDE.md`, nenhuma entrou na entrega de 26/10/2026: as
perguntas P1 a P4 foram respondidas sem elas. As adotadas depois saem desta
tabela e viram decisões (Q76 em diante).

| Alternativa                                                                                | Por que não                                                                                                                                                                                        |
| ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hipervolume ou outros indicadores de qualidade de fronteira                                | Não aparecem nas aulas, exigiriam escolher um ponto de referência e seriam mais difíceis de explicar. As contagens das Q23 e Q24 respondem P1 a P3.                                                |
| Curva de convergência (pontos achados a cada geração)                                      | As perguntas P1 a P4 não pedem a curva. Os brutos guardam o tamanho do arquivo em cada geração (`archive_sizes`, Q74), mas nenhum gráfico o desenha.                                               |
| Variar dois parâmetros juntos                                                              | O trabalho testa uma coisa por vez (lâmina 14). A aula mostra que os parâmetros interagem (o melhor `p` dependia do orçamento), e a interação fica como limite da análise de sensibilidade da Q78. |
| Testes estatísticos de hipótese (por exemplo, Wilcoxon) na comparação GA × busca aleatória | Não aparecem nas aulas. Média, desvio, mínimo e máximo (Q26) e o diagrama de caixa (G4) já mostram se as distribuições se sobrepõem.                                                               |
| Trocar `n = 10` por `n = 25`                                                               | Resolvido pela Q31: `n = 10` fica como caso de controle, e a Q13 não muda.                                                                                                                         |

## Resultado da Q61 (20/10/2026)

Resultados (`results/dominance.md`, T6): nas 9 instâncias pequenas, o arquivo da regra forte tem de 2,2 a 2,8 vezes o tamanho do da fraca (em `n020_i0`, 153,2 contra 67,6 planos em média) e deixa, em média, de 33 a 90 planos por execução fora da fronteira exata, contra no máximo 4 com a fraca. A taxa de acerto da forte fica dentro de 2 pontos percentuais da fraca em todas as instâncias: maior em 3, igual em 2 e menor em 4.

Interpretação: nas instâncias geradas, a regra forte não ajuda o GA a achar mais da fronteira de Pareto (T6, coluna "Taxa de acerto") e entrega ao gerente dezenas de planos que um ponto da fronteira vence por empate num objetivo e vantagem no outro (T6, coluna "Fora da fronteira"; G5). Isso confirma a Q32: a fraca continua a regra do GA, e a forte fica como parâmetro para a comparação.

## Reprodução rastreável da entrega (Q81)

| Q   | Decisão                                                                                                                                                                                                       | Motivo                                                                                                                                                                         |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Q81 | Reproduzir a entrega pelo arcabouço, com as mesmas instâncias, sementes e 20.100 avaliações; conferir fronteiras e taxas contra os CSVs originais. Guardar brutos e derivados com manifestos de árvore limpa. | Cada número mantém a configuração e o commit que o geraram, como pede a lâmina 16. A igualdade com a entrega valida o arcabouço sem substituir os dados usados pela interface. |

Os conjuntos `base-n10`, `base` e `base-pequenas` usam três instâncias por
tamanho, `seed_offset = 0` e o gerador padrão. As sementes são `10*n+i`,
e as de cada execução `100*seed+k` (Q56). Os JSONLs conservam requisitos,
capacidade e semente dos 18 JSONs originais. Os subconjuntos mudam só `set`.

A escada usa `configs/base-n10.json` (30 GA e 30 random), `configs/base.json`
(180 GA e 180 random) e `configs/dominancia.json` (90 GA com dominância forte).
Cada rodada é seguida pela análise Q77 e por `experiments/verify_base.py`.
O verificador compara conjuntos de planos completos (bits, esforço, satisfação
e risco), inclusive nove referências exatas. Para as grandes, confere a união
não dominada de GA e random pelos pares (S, R), como a Q24. Compara também
`hit_rate` do CSV derivado com `results/comparison.csv` em todas as execuções
da base; a forte não pertence a esse CSV. Qualquer diferença encerra com erro.

| Degrau | Execução                              | Commit dos brutos                          | Conferência                              |
| ------ | ------------------------------------- | ------------------------------------------ | ---------------------------------------- |
| n = 10 | `base-n10-20261029T034730Z-62d2f98`   | `62d2f985f965e04993b687135e1de9f034ee4b08` | 30 GA, 30 random, 3 exatas e 60 taxas    |
| base   | `base-20261029T034816Z-22e8c0c`       | `22e8c0cdf20d68784e30ef860061e9ce05882f2d` | 180 GA, 180 random, 9 exatas e 360 taxas |
| forte  | `dominancia-20261029T040631Z-04a27ff` | `04a27ffbad84a260eccebe711738c2bf15adec01` | 90 GA forte e 9 exatas                   |

As fronteiras de `results/fronts/` e as das novas execuções são idênticas;
só os tempos mudam. Os dados históricos permanecem intactos. Os manifestos
brutos estão completos e registram `dirty: false`; os derivados também
registram o commit da análise e seus hashes.

```bash
uv run python -m knapsack_ga.instances configs/base-n10.json
uv run python -m knapsack_ga.experiment configs/base-n10.json
uv run python -m knapsack_ga.experiment.analysis results/raw/<execução>
uv run python experiments/verify_base.py results/raw/<execução>
```

Repetir para `base.json` e `dominancia.json`, avançando apenas após a
conferência do degrau anterior. Os dados são gerados por script, nunca editados
à mão; a nota da seção 6 do README aponta para a rodada base conferida.
