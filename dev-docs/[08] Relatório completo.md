# Relatório completo

Texto detalhado do trabalho de Teoria da Computação, com os códigos das decisões (Q1 a Q89), os experimentos e a declaração de uso de IA. Alguns trechos citam arquivos do repositório privado do grupo que ficaram fora desta cópia, como o enunciado, os resumos de aula, as páginas de `study/` e o `CLAUDE.md`.

## 1. Problema

Uma empresa de software decide quais requisitos entram na próxima versão. Cada
requisito tem **esforço** (horas), **satisfação** esperada dos clientes e
**risco** técnico; os requisitos **não dependem uns dos outros** e a equipe tem
um total fixo de horas. É o **Problema da Mochila 0/1** (cada requisito entra no
máximo uma vez, numa única mochila de capacidade fixa), na versão
**multi-objetivo**:

1. **maximizar** a satisfação total;
2. **minimizar** o risco total.

Os objetivos se opõem, então a saída é o **conjunto de planos não dominados**
(fronteira de Pareto), com satisfação e risco de cada plano. Algoritmo exigido:
**Algoritmo Genético (GA) clássico com dominância de Pareto**. Não é NSGA-II: os
planos são comparados pela contagem de dominadores (decisão Q8). A regra de
dominância é a que a aula chama de dominância fraca (Q32); a forte existe para
comparar as duas, no experimento (Q60, Q61) e na tela Execução (Q89). Para sair da fronteira com
um plano só, o gerente informa quanto risco aceita, e `pareto.best_within_risk`
devolve o plano de maior satisfação dentro desse limite (Q33); o método está
explicado em
[`dev-docs/[07] Escolha do melhor plano.md`](<[07] Escolha do melhor plano.md>).

## 2. Modelagem

A modelagem completa está em
[`dev-docs/[02] Modelagem do Problema.md`](<[02] Modelagem do Problema.md>):
as decisões Q1 a Q22 (a Q17 não existe), Q32, Q33 e Q60, mais as escolhas de
implementação Q41, Q53 a Q55, Q62, Q67 a Q73, Q82, Q83 e Q85, cada uma com a escolha e o motivo. A mesma
modelagem em página, com uma aba para testar as decisões, está em
[`dev-docs/[02] Modelagem do Problema.html`](<[02] Modelagem do Problema.html>).

Resumo do modelo (Camada 1):

<p align="center">
  <img src="diagramas/modelo-do-problema.png" width="80%" alt="Modelo da Camada 1. Parâmetros, inteiros ≥ 1 com i de 1 a n: n requisitos; eᵢ, esforço em horas, sᵢ, satisfação, e rᵢ, risco do requisito i; C, horas da equipe. Variável: xᵢ ∈ {0, 1}. Premissas: eᵢ ≤ C para todo i e Σ eᵢ &gt; C. Maximizar S(x) = Σ sᵢ·xᵢ, minimizar R(x) = Σ rᵢ·xᵢ, sujeito a Σ eᵢ·xᵢ ≤ C">
</p>

Laço do algoritmo, com os passos numerados como em
[`[02]`](<[02] Modelagem do Problema.md>) e a decisão de cada passo:

<p align="center">
  <img src="diagramas/fluxo-do-algoritmo.png" width="70%" alt="Laço do algoritmo genético com 100 planos por geração, até 200 gerações e chance de mutação de 0,5 por filho (Q62). Entrada: requisitos (esforço, satisfação, risco) e horas da equipe. 1. Sortear a população inicial; reparar é o padrão (Q18, Q9). 2. Colocar no arquivo só planos válidos e não dominados (Q20, Q22). 3. Contar os dominadores de cada plano da população (Q8, Q32). 4. Torneio para o pai, torneio para a mãe, cruzar (Q68), mutar, reparar ou penalizar (Q71) (Q8, Q10, Q68, Q11, Q9). 5. Já tem 100 filhos? Não: volta ao passo 4. 6. Os filhos substituem os pais; o arquivo recebe os válidos (Q21, Q20). 7. Algum critério de parada mandou parar (Q70; por padrão, 200 gerações, Q19)? Não: volta ao passo 3. Sim: fronteira de Pareto entregue ao gerente (Q20).">
</p>

Escolha de um plano da fronteira pelo limite de risco (Q33), no exemplo dos
slides:

<p align="center">
  <img src="diagramas/escolha-do-plano.png" width="80%" alt="Escolha do melhor plano. Fronteira do exemplo dos slides em pares (S, R), com a equipe de 6 h: nenhum (0, 0), C (2, 1), B (4, 2), B+C (6, 3) e A+C (8, 6); A (6, 5) é dominado por B+C. Com o limite de risco L = 4, cabem nenhum, C, B e B+C, e o escolhido é B+C (6, 3). Tabela: L &lt; 0 dá None, nenhum plano cabe; L = 0 dá nenhum; 1 dá C; 2 dá B; 3 a 5 dá B+C; 6 ou mais dá A+C. Cada plano da fronteira é escolhido por algum L: basta L igual ao risco dele.">
</p>

> [!TIP]
> A docstring de cada módulo cita a decisão que justifica o módulo, e cada
> função ou classe que implementa uma decisão específica também a cita (por
> exemplo, "Ver Q12"). Funções auxiliares, como formatar números ou ler
> arquivos, ficam cobertas pela docstring do módulo.

<details>
<summary><strong>Onde cada decisão aparece no código</strong></summary>

| Decisões                                     | Onde                                                                                                                                                                                   |
| -------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Q1 a Q6: tipos, símbolos e premissas         | `problem.Requirement`, `problem.Instance`, `problem.Instance.is_valid`                                                                                                                 |
| Q7: plano como vetor de bits                 | `problem.Plan`                                                                                                                                                                         |
| Q8: contagem de dominadores e torneio        | `pareto.dominator_counts`, `ga.TournamentSelection`                                                                                                                                    |
| Q9, Q12, Q71: reparo e penalidade            | `ga.ConstraintHandler`, `ga.RepairHandler`, `ga.PenaltyHandler`                                                                                                                        |
| Q10: cruzamento de um ponto                  | `ga.OnePointCrossover`                                                                                                                                                                 |
| Q11: mutação de um bit                       | `ga.BitFlipMutation`                                                                                                                                                                   |
| Q13: gabarito por força bruta até `n = 20`   | `references.exact_front`, `experiments/compare_with_exact.py`                                                                                                                          |
| Q14, Q15, Q16: instâncias com semente        | `instances/`, `experiments/generate_instances.py`                                                                                                                                      |
| Q18: população inicial                       | `ga.RandomInitializer`                                                                                                                                                                 |
| Q19, Q21: parada e substituição geracional   | `ga.GeneticAlgorithm`                                                                                                                                                                  |
| Q20, Q22: arquivo da fronteira               | `pareto.Archive`                                                                                                                                                                       |
| Q23 a Q31, Q42, Q56 a Q59, Q65: experimentos | `experiments/`, `results/`                                                                                                                                                             |
| Q32: dominância fraca                        | `pareto.dominates`                                                                                                                                                                     |
| Q33: escolha por limite de risco             | `pareto.best_within_risk`                                                                                                                                                              |
| Q34: tabela T5, a escolha do gerente         | `experiments/make_report.py` (`t5_choice`)                                                                                                                                             |
| Q35, Q44: React em JavaScript                | `app/web/src/` (arquivos `.jsx`, sem TypeScript)                                                                                                                                       |
| Q37: linha de comando parametrizada          | `cli.main` (`python -m knapsack_ga`)                                                                                                                                                   |
| Q39, Q46 a Q48: API da interface             | `app/api.py`, `app/server.py`                                                                                                                                                          |
| Q40, Q49 a Q52: telas e visual               | `app/web/src/`                                                                                                                                                                         |
| Q41: observar cada geração                   | `ga.GeneticAlgorithm.run(..., on_generation)`, `ga.run_ga`                                                                                                                             |
| Q43: arquivos da linha de comando e da API   | `cli.py`, `app/api.py`, `app/server.py`, `app/web/`                                                                                                                                    |
| Q45: oxlint e Prettier                       | `app/web/.oxlintrc.json`, `app/web/.prettierrc.json`, `npm run lint`                                                                                                                   |
| Q53 a Q55: validações e arquivo em escada    | `ga.GAConfig`, `instances.InstanceGenerator`, `pareto.Archive`                                                                                                                         |
| Q60: regra de dominância como parâmetro      | `ga.GAConfig.dominance`, `pareto.strongly_dominates`, `pareto.PairwiseArchive`                                                                                                         |
| Q61: experimento fraca × forte               | `experiments/compare_dominance.py`                                                                                                                                                     |
| Parametrização, Q62: números num lugar só    | `ga.GAConfig` (padrões), `experiments/settings.py`, `cli.py`                                                                                                                           |
| Q63: referência no gráfico da execução       | `app/api.py`, `app/server.py`, `FrontChart.jsx`, `ExecutionView.jsx`                                                                                                                   |
| Q64: plano como lista de requisitos          | `app/web/src/components/ExecutionView.jsx`                                                                                                                                             |
| Q66: teste de regressão                      | `tests/test_regression.py`                                                                                                                                                             |
| Q67: o GA como objeto com peças trocáveis    | `ga.GeneticAlgorithm`, `ga.GAResult`, as cinco peças de `ga/operators.py`                                                                                                              |
| Q68: taxa de cruzamento                      | `ga.OnePointCrossover.rate`, `ga.GAConfig.crossover_rate`, `--crossover`                                                                                                               |
| Q69: tamanho do torneio                      | `ga.TournamentSelection.size`, `ga.GAConfig.tournament_size`, `--tournament`                                                                                                           |
| Q70: critérios de parada                     | `ga/stopping.py`, `ga.GAConfig.stop_criteria`, `GAResult.stop_reason`                                                                                                                  |
| Q71: penalidade de inviáveis                 | `ga.ConstraintHandler`, `ga.PenaltyHandler`, `ga.GAConfig.penalty`, `--penalty`                                                                                                        |
| Q72: gerador programático e parametrizável   | `instances.GeneratorSpec`, `instances.InstanceGenerator`, `cli.py`                                                                                                                     |
| Q73: conjuntos de instâncias em JSONL        | `instances.InstanceRecord`, `instances.InstanceSet`, `instances.InstanceSetSpec`, `python -m knapsack_ga.instances`                                                                    |
| Q74: arcabouço de experimentos               | `experiment.ExperimentConfig`, `Setting`, `RunResult`, `run`, `run_all`, `references.RandomSearch`                                                                                     |
| Q75: proveniência e manifesto                | `experiment.GitState`, `experiment.Environment`, `experiment.Manifest`                                                                                                                 |
| Q76: limites e referências exatas            | `problem.satisfaction_upper_bound`, `problem.risk_lower_bound`, `references.max_satisfaction`, `references.exact_pairs`, `references.check_front`, `ga.SatisfactionGap`, `--bound-gap` |
| Q77: análise dos brutos e derivados          | `experiment.RawResults`, `experiment/analysis.py`, `metrics.py`, `figures.py`                                                                                                          |
| Q78: orçamento por requisito e sensibilidade | `ga/config.py` (`evaluations_per_requirement`, `for_size`), `configs/sensibilidade*.json`                                                                                              |
| Q79: cenários de horas e de ligação          | `configs/cenarios*.json`, `instances/cenarios-*.jsonl`, `experiment/figures.py` (`cenarios.png`)                                                                                       |
| Q80: parâmetros novos na tela Execução       | `app/api.py` (`RunParams`, `ga_config`), `RunForm.jsx`, `ExecutionView.jsx`                                                                                                            |
| Q81: reprodução rastreável da entrega        | `configs/base*.json`, `configs/dominancia.json`, `experiments/verify_base.py`                                                                                                          |
| Q82: planos suportados pelos pesos           | `pareto.lower_hull_mask`, `pareto.supported_plans`, `experiment/analysis.py` (`references_summary.csv`)                                                                                |
| Q83: pacote por funcionalidade               | `src/knapsack_ga/<pasta>/`, `context.md`, `tests/test_architecture.py`                                                                                                                 |
| Q84: dependências reproduzíveis              | `pyproject.toml`, `uv.lock`, `requirements*.txt`, `.python-version`, CI                                                                                                                |
| Q85: orçamento das instâncias grandes        | `configs/orcamento-grandes.json`, `configs/entrega-orcamento-grandes.json`                                                                                                             |
| Q86: hashes iguais em qualquer sistema       | `.gitattributes`, `newline="\n"` nas gravações, `tests/experiment/test_committed_results.py`                                                                                           |

</details>

## 3. Estrutura do repositório

```text
src/knapsack_ga/   uma pasta por funcionalidade (Q83): problem, instances,
                   pareto, ga, references e experiment; cli.py na raiz do pacote
tests/             uma pasta por funcionalidade, mais interface/ (API) e
                   delivery/ (scripts); test_architecture.py confere as regras
experiments/       settings, results_io, random_search, generate_instances,
                   run_experiments, compare_with_exact, make_report,
                   compare_dominance, verify_base
configs/           configurações do arcabouço (Q74): exemplo, reprodução da
                   entrega (Q81), sensibilidade (Q78), orçamento (Q85) e cenários (Q79)
instances/         18 JSONs da entrega e os JSONLs do arcabouço (Q73), com os
                   conjuntos de cada configuração
results/           tabelas e CSV; fronts/ e figures/ da entrega; raw/ e derived/ do arcabouço
app/               api.py e server.py (API em Python) e web/ (interface React)
.github/workflows/ ci.yml: roda o critério de pronto a cada push e pull request
dev-docs/          enunciado, descrição do tema, modelagem ([02]), estrutura ([03]),
                   plano de experimentos ([04]), arguição ([05]), interface ([06]),
                   escolha do plano ([07]), slides do checkpoint, diagramas/ e
                   capturas/ (telas da verificação no navegador)
dev-docs/aulas/    resumos das aulas usados como referencial
study/             páginas HTML de estudo; implementacao/ explica o código atual,
                   apresentacao/ explica as lâminas finais e treina a arguição
context.md         mapa do projeto para pessoas e agentes; o CLAUDE.md o importa
CLAUDE.md          instruções dadas à IA (Claude Code) neste projeto
.claude/           hooks do Claude Code que conferem o critério de pronto
pyproject.toml     pacote, faixas de dependências, grupo dev e ferramentas (Q84)
uv.lock            versões exatas, inclusive dependências indiretas (Q84)
requirements.txt   export com hashes, só dependências de execução (Q84)
requirements-dev.txt export com hashes, execução e desenvolvimento (Q84)
.python-version    Python 3.13 usado pelo uv e pela CI (Q84)
.gitattributes     bytes exatos de configs/, instances/ e results/ (Q86)
```

Cada pasta e cada arquivo estão explicados, para quem não programa, em
`dev-docs/[03] Estrutura do repositório.html`.

## 4. Instalação e checagens

Requer Python ≥ 3.12 e, para a interface, Node.js 20.19 ou mais novo na versão 20,
ou 22.12 ou mais novo (exigência do Vite).

```bash
# Com uv: instala o pacote e o grupo dev usando o lock (Q84).
uv sync --locked
```

```bash
uv run black --check . && uv run ruff check . && uv run complexipy && uv run pytest -q
cd app/web && npm ci && npm run lint && npm run build
```

Sem uv, use Python 3.13 (o pacote também aceita ≥ 3.12) e os requirements
exportados do lock, sem editar suas versões à mão:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
pip install -e . --no-deps
black --check . && ruff check . && complexipy && pytest -q
```

Para instalar só as dependências de execução, use `requirements.txt`.
O grupo `dev` é um grupo de dependências, não um extra do pacote (Q84).

Para atualizar versões, use `uv lock --upgrade` ou
`uv lock --upgrade-package <nome>`, exporte novamente e rode as checagens:

```bash
uv export --format requirements.txt --no-dev --no-emit-project --output-file requirements.txt
uv export --format requirements.txt --no-emit-project --output-file requirements-dev.txt
uv lock --check
```

Commite `pyproject.toml`, `uv.lock` e os dois requirements juntos. O lock trava
as versões das bibliotecas; `.python-version` seleciona a série 3.13 do Python,
sem fixar uma revisão de correção específica. Os alvos Black e Ruff continuam
`py312`, e `requires-python` continua `>=3.12`.

O workflow [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) roda essas mesmas
checagens no GitHub Actions a cada push na `master` e a cada pull request, em dois
jobs: Python 3.13 (`.python-version`), instalado pelo lock, e interface (Node 22).

## 5. Como rodar

Uma execução avulsa do GA, com os números que quiser (Q37):

```bash
python -m knapsack_ga --instance instances/n020_i0.json --max-risk 40
python -m knapsack_ga --n 50 --instance-seed 3 --generations 100 --seed 7
python -m knapsack_ga --n 20 --dominance strong   # regra forte (Q60)
```

Os parâmetros do GA da Q68 a Q71, um por comando. A saída termina com a linha
`Parada: geração G, <motivo>, A planos avaliados`:

```bash
python -m knapsack_ga --n 20 --crossover 0.8         # taxa de cruzamento (Q68)
python -m knapsack_ga --n 20 --tournament 3          # tamanho do torneio (Q69)
python -m knapsack_ga --n 20 --max-evaluations 5100  # orçamento de avaliações (Q70)
python -m knapsack_ga --n 20 --stagnation 30         # estagnação (Q70)
python -m knapsack_ga --n 20 --bound-gap 0.05        # limite de satisfação (Q76)
python -m knapsack_ga --n 20 --penalty 10            # penalidade de inviáveis (Q71)
```

Os padrões são taxa 1 (todo par é cruzado), torneio de 2 planos e só o limite
de gerações como critério de parada.

Para variar as horas disponíveis ou a ligação entre satisfação e risco (Q72),
use um parâmetro por comando:

```bash
python -m knapsack_ga --n 30 --capacity-ratio 0.3
python -m knapsack_ga --n 30 --risk-shift 1
```

Essas opções exigem `--n` e são recusadas com `--instance`. Os padrões são
fração 0,5 e desvio de −2 a 2. `GeneratorSpec` permite configurar as quatro
faixas e `max_attempts` (padrão 1000); `to_dict()` e `from_dict()` convertem a
especificação para objetos JSON e recusam chaves desconhecidas. O gerador
mantém a ordem dos sorteios e desiste com erro se nenhuma tentativa for válida.

Para gerar conjuntos de instâncias em JSONL (Q73), crie uma configuração JSON
com a seção abaixo (o conjunto `demo` é só uma demonstração, não é commitado):

```json
{
  "instance_sets": [
    {
      "name": "demo",
      "file": "instances/demo.jsonl",
      "sizes": [3, 5],
      "per_size": 2,
      "seed_offset": 0,
      "generator": {}
    }
  ]
}
```

```bash
python -m knapsack_ga.instances configs/demo.json
```

O caminho de saída é relativo à pasta onde o comando roda, não à pasta da
configuração. O comando imprime a contagem e o SHA-256; na segunda execução,
com os mesmos bytes, diz "já atualizado". Um arquivo diferente é recusado sem
sobrescrita. O JSONL é UTF-8 compacto, um registro por linha terminada em LF.
Os tamanhos são distintos e ordenados; `per_size` vai de 1 a 10, e a semente é
`seed_offset + 10*n + i`. `InstanceSet.load(path).verify()` regenera registros
com semente e especificação e detecta divergências. Registros feitos à mão
podem ter `seed` e `generator` nulos. Os 18 JSONs da entrega não mudam.

Para executar um experimento programático (Q74), comece pelo exemplo pequeno:

```bash
uv run python -m knapsack_ga.instances configs/exemplo.json
uv run python -m knapsack_ga.experiment configs/exemplo.json
```

O primeiro comando confere o JSONL versionado (n = 5 e 8). O segundo roda
16 combinações: duas instâncias, duas configurações, duas sementes e dois
algoritmos. Imprime o progresso e a pasta `results/raw/exemplo-<horário UTC>-<commit>/`,
com `config.json`, `runs.csv`, `fronts.jsonl`, `references.jsonl` e `manifest.json`.
Uma rodada existente nunca é sobrescrita; espere o segundo seguinte para repetir.
Os arquivos de conferência `exemplo-*` são ignorados pelo git.

A configuração aceita campos de `GAConfig`, incluindo parada e penalidade;
chaves desconhecidas são recusadas em todos os níveis. Cada variação muda um
único parâmetro, mantendo os demais na base. O random usa a mesma semente e
exatamente o orçamento consumido pelo GA pareado, inclusive se este parar antes.
Os brutos são gravados e descarregados após cada execução e nunca editados à mão;
o manifesto registra commit, ambiente, hashes e status da rodada (Q75); a análise
dos brutos (Q77) está logo abaixo. O formato completo está nas decisões Q74 e
Q75 da [04].
Por padrão, arquivos rastreados com mudanças não commitadas impedem a execução.
Para conferência local, use `--allow-dirty`; o nome da pasta termina em `-dirty`
e o manifesto registra essa condição. Com mudanças rastreadas, a pasta também
guarda `uncommitted.diff`, exatamente a saída de `git diff HEAD` (incluindo
alterações staged e unstaged), cujo SHA-256 entra em `outputs`.
Para resultados oficiais, commite antes de rodar; `--allow-dirty` serve à
conferência local.

Para analisar uma rodada completa (Q77), use a pasta que o executor imprimiu:

```bash
uv run python -m knapsack_ga.experiment.analysis results/raw/<execução>
```

O comando confere os hashes dos brutos e dos JSONLs antes de calcular as métricas.
Grava `analysis.csv`, `summary.csv`, `summary.md`, `paired.csv`, as figuras e um
manifesto em `results/derived/<execução>/`. Não roda o GA. A referência de comparação
é a exata gravada ou a união não dominada de todas as execuções da mesma instância
no mesmo conjunto. A taxa `exact_hit_rate` usa a DP exata em qualquer tamanho;
o cálculo é reutilizado entre sementes e configurações. `violations` deve ser zero.
Variações são comparadas com `padrão` usando a mesma instância, algoritmo e semente.
O derivado pode ser refeito; os arquivos brutos nunca são editados à mão.

Para conferir que o arcabouço reproduz a entrega (Q81), sem rodar busca nenhuma:

```bash
uv run python experiments/verify_base.py results/raw/base-20261029T034816Z-22e8c0c
```

O script compara os brutos com as fronteiras e as taxas de acerto de
`results/` e termina com
`9 exatas, 180 ga, 180 random idênticas; 360 taxas idênticas`.

Os experimentos da [`[04]`](<[04] Plano de experimentos.md>), em ordem
(cerca de 6 minutos no total):

```bash
python experiments/generate_instances.py   # 1. gera instances/
python experiments/run_experiments.py      # 2. GA, busca aleatória e força bruta; grava results/
python experiments/compare_with_exact.py   # 3. compara com a fronteira exata ou a melhor conhecida
python experiments/make_report.py          # 4. tabelas T1 a T5 e gráficos G1 a G4
python experiments/compare_dominance.py    # 5. extra: regra forte, tabela T6 e gráfico G5 (Q61)
```

A interface ([`[06]`](<[06] Interface.md>)), em http://127.0.0.1:8000:

```bash
cd app/web && npm ci && npm run build && cd ../..
python app/server.py
```

A tela Execução tem os parâmetros da linha de comando: a regra de dominância
(Q89), taxa de cruzamento, torneio,
os critérios de parada (gerações, orçamento de avaliações, estagnação e perto
do limite superior de satisfação), a penalidade dos inviáveis e, para a
instância sorteada, horas da equipe e desvio do risco (Q80). Ao lado da
geração, "Parada" mostra em que geração e por que o laço parou.

## 6. Resultados

Os números desta seção são reproduzidos pela execução `base-20261029T034816Z-22e8c0c`
(commit `22e8c0cdf20d68784e30ef860061e9ce05882f2d`), conferida por `experiments/verify_base.py`.
A reprodução conserva as fronteiras e taxas de acerto; os tempos dependem da máquina.

> Os números desta seção foram conferidos em 27/10/2026 com as tabelas
> regeradas na #18, numa máquina com Intel Core i7-1165G7 (2,80 GHz) e Python
> 3.13.9; os tempos (P4 e G3) são dessa máquina. O item P5 e a interpretação
> da dominância forte foram conferidos na mesma data com a T6 regerada na #19
> (`results/dominance.md`), que não depende do processador.

| Parâmetro               | Valor                                                           |
| ----------------------- | --------------------------------------------------------------- |
| População               | 100 planos                                                      |
| Gerações                | 200                                                             |
| Chance de mutação       | 50 % (um bit sorteado)                                          |
| Cruzamento              | sempre                                                          |
| Instâncias              | 3 por tamanho, para n = 10, 15, 20, 50, 100 e 200 (18 no total) |
| Execuções por instância | 10 do GA e 10 da busca aleatória, cada uma com uma semente      |
| Experimento extra       | GA com dominância forte nas 9 instâncias pequenas (Q60, Q61)    |

As tabelas completas estão em [`results/tabelas.md`](../results/tabelas.md) e os
gráficos em `results/figures/G1_*.png` a `G4_*.png`. Primeiro vêm os
resultados, só com números; depois, separada, a interpretação (Q30). Tudo vale
para as instâncias geradas.

- **P1:** taxa de acerto média do GA contra a fronteira exata: de 91,4 % a
  97,3 % com `n = 15` e de 81,7 % a 87,4 % com `n = 20`.
- **P2:** o GA teve taxa de acerto média maior que a da busca aleatória em todas
  as instâncias com `n ≥ 15`; com `n = 20`, 81,7 % a 87,4 % contra 16,5 % a
  20,6 %. O gatilho do elitismo (Q29) não disparou.
- **Controle (Q31):** com `n = 10`, a busca aleatória achou 100 % nas três
  instâncias; o GA achou 100 % em duas e 99,3 % em média na `n010_i1`, porque
  duas das 10 execuções perderam um ponto cada.
- **P4:** a força bruta levou cerca de 0,0025 s com `n = 10` e 4 s com
  `n = 20`; o GA levou em média de 0,5 s a 1,5 s por execução em todos os
  tamanhos.
- **T5:** em `n020_i0`, o plano escolhido sobre a execução mediana do GA foi o
  mesmo da fronteira exata nos três limites de risco.
- **P5 (Q61):** com a dominância forte, o arquivo do GA ficou de 2,2 a 2,8
  vezes maior que com a fraca nas 9 instâncias pequenas, com 33 a 90 planos por
  execução, em média, fora da fronteira exata; a taxa de acerto ficou dentro de
  2 pontos percentuais da fraca (T6 em [`results/dominance.md`](../results/dominance.md) e
  `results/figures/G5_dominancia.png`).

![Taxa de acerto por tamanho](../results/figures/G4_acerto.png)

### Interpretação

- **O GA aproveita o orçamento melhor que o sorteio (T4, G4).** Com o mesmo
  número de planos avaliados, a seleção por dominância favorece os planos perto
  da fronteira, e o cruzamento e a mutação exploram os vizinhos deles; o
  arquivo do GA fica mais perto da melhor fronteira que o da busca aleatória
  (G2). Por isso o gatilho do elitismo (Q29) não disparou.
- **A taxa de acerto cai com `n` porque o espaço cresce e o orçamento não
  (T2, T3).** De `n = 15` para `n = 20`, a quantidade de planos vai de cerca de
  33 mil para cerca de 1 milhão, e a fronteira exata, de 36 a 49 pontos para 57
  a 76, enquanto o GA continua avaliando 20.100 planos.
- **Nas instâncias grandes, a taxa é uma medida de concordância (T3).** A
  referência junta as 20 execuções da instância (Q24). Um arquivo de uma
  execução com `n = 200` tem de 167 a 290 planos, e a melhor conhecida, de 331
  a 369; então nenhuma execução sozinha chegaria perto de 100 %. O desvio-padrão
  alto com `n = 100` e `n = 200` (de 5 a 11 pontos) mostra que execuções com
  sementes diferentes chegam a partes diferentes da fronteira.
- **A melhor conhecida fica longe do ótimo nas instâncias grandes (Q76).** A
  programação dinâmica da mochila dá o maior `S` possível e a fronteira exata
  inteira em qualquer tamanho, fora do GA. Em nenhuma das 9 instâncias com
  `n >= 50` a melhor conhecida chega ao maior `S` (por exemplo, 692 contra 887
  na `n200_i0`). Contra a fronteira exata, o acerto médio do GA é de 41 % a
  48 % com `n = 50`, de 8 % a 24 % com `n = 100` e de 1 % a 4 % com `n = 200`,
  bem abaixo da T3, porque a T3 mede a concordância entre as execuções, e não a
  distância até o ótimo. Mesmo assim, os planos do GA ficam perto: para o mesmo
  risco, falta em média de 3 % a 8 % de satisfação. As duas tabelas estão na
  [`[04]`](<[04] Plano de experimentos.md>), seção "Limites e
  validação da fronteira".
- **O controle com `n = 10` (Q31) quase se confirmou.** A busca aleatória acha
  tudo porque 20.100 sorteios cobrem os poucos planos válidos; o GA concentra
  a busca e, em duas execuções da `n010_i1`, deixou passar um ponto. Isso não
  muda as conclusões de P1 e P2.
- **O tempo separa os dois métodos (G3).** A força bruta multiplica o tempo por
  cerca de 36,5 de `n = 15` para `n = 20`, perto do fator 2⁵ = 32 de planos a
  mais. O GA quase não muda (de 0,5 s com `n = 10` para 1,5 s com `n = 200`),
  porque o número de planos avaliados é fixo; o pouco que cresce vem das somas
  de `n` termos e do arquivo maior.
- **A escolha do gerente (T5) funcionou na instância mostrada.** Os três
  limites deram o mesmo plano sobre o GA e sobre a fronteira exata. Isso vale
  para `n020_i0`; em instâncias em que o GA perde pontos, a escolha pode cair
  num plano vizinho.
- **A dominância forte não compensa (T6, G5).** A interpretação completa está
  na [`[04]`](<[04] Plano de experimentos.md>), seção "Resultado da
  Q61": a forte não acha mais da fronteira e entrega dezenas de planos que um
  ponto da fronteira vence.

### Sensibilidade (Q78)

Nas instâncias de calibração (sementes a partir de 5000, separadas das 18 da
entrega), cada configuração muda um único parâmetro em relação à base de 20.100
avaliações. Acerto contra a fronteira exata, em média; a tabela completa, as
conferências e a interpretação estão na
[`[04]`](<[04] Plano de experimentos.md>), seção "Sensibilidade (Q78)".

| Configuração                   | `n = 15+20` | `n = 50` | `n = 100` |
| ------------------------------ | ----------- | -------- | --------- |
| padrão                         | 90,3 %      | 41,2 %   | 22,1 %    |
| cruzamento 0,6                 | 91,9 %      | 39,3 %   | 15,4 %    |
| população 50                   | 91,2 %      | 37,5 %   | 18,1 %    |
| mutação 0,9                    | 94,0 %      | 16,1 %   | 2,0 %     |
| mutação 0,1                    | 72,9 %      | 29,2 %   | 8,3 %     |
| torneio 5                      | 87,4 %      | 47,0 %   | 27,1 %    |
| orçamento 50.100               | 93,1 %      | 46,3 %   | 26,0 %    |
| 1.000 avaliações por requisito | 90,1 %      | 46,3 %   | 27,9 %    |
| penalidade 1                   | 90,4 %      | 41,5 %   | 21,0 %    |

- A mutação pesa mais que os outros parâmetros, e o melhor valor depende do
  tamanho: 0,9 é o melhor nas pequenas e o pior nas grandes.
- Mais orçamento ajuda, sobretudo nas grandes. O orçamento proporcional a `n`
  varia um pouco menos entre os tamanhos que o fixo.
- A penalidade empata com o reparo, que continua o padrão.
- O gatilho compara cada variação com a base só em `n = 15` e `n = 20` (60
  pares). Por isso o torneio 5, melhor com `n = 50` e `100`, não passou: perdeu
  37 dos 60 pares. Venceram mutação 0,9, cruzamento 0,6 e população 50, que
  foram para a #77; ela as rodou nas 18 instâncias da entrega: as três ficam abaixo da base em
  pelo menos um tamanho, então a parametrização da [02] fica (detalhes na
  [`[04]`](<[04] Plano de experimentos.md>), seção "Sensibilidade
  (Q78)").

![Sensibilidade à mutação, n = 10 a 20](../results/derived/sensibilidade-20261029T013304Z-a21c3a3/figures/sensibilidade_mutation_chance.png)
![Sensibilidade à mutação, n = 50 e 100](../results/derived/sensibilidade-grandes-20261029T014739Z-e6c59ae/figures/sensibilidade_mutation_chance.png)

### Orçamento das instâncias grandes (Q85)

Nas instâncias de calibração com `n = 50`, `100` e `200`, o orçamento de 1.000
avaliações por requisito (Q78) contra as 20.100 fixas, média de 30 execuções
por tamanho. Resultados completos, conferências e interpretação na
[`[04]`](<[04] Plano de experimentos.md>), seção "Orçamento das
instâncias grandes (Q85)".

| `n` | Avaliações       | Lacuna de satisfação | Acerto exato    | Tempo por execução |
| --- | ---------------- | -------------------- | --------------- | ------------------ |
| 50  | 20.100 → 50.100  | 17,8 % → 16,1 %      | 41,2 % → 46,3 % | 0,8 s → 2,2 s      |
| 100 | 20.100 → 100.100 | 23,6 % → 21,9 %      | 22,1 % → 27,9 % | 1,3 s → 9,7 s      |
| 200 | 20.100 → 200.100 | 29,1 % → 26,4 %      | 3,3 % → 21,7 %  | 2,2 s → 24,2 s     |

A variação venceu a base em 29, 30 e 30 dos 30 pares, sem nenhuma perda. Pelo
gatilho, a Q85 adota esse orçamento nos experimentos com `n ≥ 50`, e a #79
rodou a entrega com ele (abaixo). A tabela da seção 6 acima continua a da
entrega de 26/10.

![Acerto exato com o orçamento por requisito](../results/derived/orcamento-grandes-20261029T022854Z-2f18e93/figures/sensibilidade_evaluations_per_requirement.png)

### Entrega com o orçamento da Q85 (#79)

As 18 instâncias da entrega rodaram de novo pelo arcabouço, com GA e busca
aleatória de mesmo orçamento e 10 sementes por instância: `n ≤ 20` na
parametrização da [02] e `n ≥ 50` com 1.000 avaliações por requisito (Q85).
Com `n ≤ 20`, as 180 fronteiras são idênticas às de `results/fronts/`, então
P1, P2 e o controle acima continuam valendo. Com `n ≥ 50`, o acerto contra a
fronteira exata (média das 10 execuções) antes, na entrega de 26/10 com 20.100
avaliações (tabela da [`[04]`](<[04] Plano de experimentos.md>),
seção "Limites e validação da fronteira"), e depois, com o orçamento da Q85:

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

Os resultados de 26/10, nas tabelas acima e em `results/`, ficam como estão.
Os brutos e derivados novos estão em `results/raw/entrega-orcamento-*` e
`results/derived/entrega-orcamento-*`. As conferências e a interpretação estão
na [`[04]`](<[04] Plano de experimentos.md>), seção "Orçamento das
instâncias grandes (Q85)".

### Cenários (Q79)

GA e busca aleatória, com o mesmo orçamento e a parametrização da [02] (com as
1.000 avaliações por requisito da Q85 em `n ≥ 50`), rodaram em cinco cenários
que mudam um campo do gerador por vez: horas da equipe com 30 %, 50 % e 70 % do
esforço total (`horas30`, `horas50`, `horas70`) e ligação entre satisfação e
risco forte (`d` de -1 a 1, `ligacao1`) e fraca (`d` de -4 a 4, `ligacao4`).
São 3 instâncias por tamanho e 10 sementes. Acerto contra a fronteira exata,
média de 30 execuções por linha:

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

<p align="center">
  <img src="../results/derived/cenarios-20261029T051446Z-a106167/figures/cenarios.png" width="90%" alt="Acerto médio contra a fronteira exata do GA e da busca aleatória nos cinco cenários, com n = 10, 15 e 20.">
</p>

Nas instâncias geradas, o GA vence todos os pares com `n ≥ 20`, nos cinco
cenários (P10, P11), mas perde com `n = 15` e poucas horas, onde cabem poucos
requisitos e os sorteios cobrem quase tudo. Mais horas e ligação mais forte dão
fronteiras exatas maiores (P12). O orçamento da Q85 melhora o GA em todos os
cenários grandes. Em todos os cenários com `n ≥ 15`, a busca aleatória acha, na
maioria dos pares, um plano com mais satisfação que o maior do GA, como já
acontecia na entrega. Os resultados, a interpretação e as melhorias sugeridas
estão na [`[04]`](<[04] Plano de experimentos.md>), seção "Cenários
(Q79)".

## 7. Qualidade de código e uso de IA

Black, Ruff (E, F, I, N, D, B, UP, C90), complexipy e pytest configurados no
`pyproject.toml`. Os limites de complexidade são 10 por função, tanto para a
complexidade ciclomática (Ruff, regra `C901`) quanto para a cognitiva
(complexipy). Na interface, oxlint e Prettier, configurados em `app/web/`
(Q45).

### Declaração de uso de IA generativa

Declaração exigida pelo enunciado (Seção 2). Descreve apenas o que ocorreu.

**Ferramenta:** Claude Code (Anthropic), em sessões iniciadas por integrantes do
grupo.

**O que foi produzido ou alterado com auxílio de IA:**

- Primeira versão do código: todo o código em `src/knapsack_ga/`, `tests/` e
  `experiments/`, os arquivos de `instances/`, `results/` e `plots/`, o README e
  o roteiro de arguição; depois, uma refatoração (simplificação de
  `validation.py`, remoção de atributos sem uso e criação de
  `experiments/results_io.py`). Essa versão seguia a modelagem anterior do grupo
  e foi retirada da árvore em 14/10/2026. Ela continua no histórico do git.
- Versão atual (sessão de 14/10/2026): o esqueleto do pacote, dos testes e dos
  scripts (assinaturas e docstrings, sem lógica), gerado a partir das decisões
  Q1 a Q22 de `dev-docs/[02]`; a página `dev-docs/[03]`; e as correções deste
  README e do `CLAUDE.md`.
- Perguntas da arguição (`dev-docs/[05]`) e o parágrafo sobre os hooks neste
  README (14/10/2026): escritos com o Claude no claude.ai, a partir dos
  documentos do repositório.
- Plano de experimentos (`dev-docs/[04]`, 14/10/2026): escrito com o Claude
  Code a partir dos documentos do repositório, revisado e editado pelo grupo;
  as decisões Q23 a Q31 foram fechadas na revisão do PR #4.
- Dominância fraca, escolha por limite de risco e tabela T5 (Q32 a Q34,
  15/10/2026): decididas pelo grupo numa sessão com o Claude Code, a partir das
  anotações da aula de 13/10/2026; a IA propôs as opções e escreveu os textos,
  o esqueleto de `pareto.best_within_risk` e o resumo
  `dev-docs/aulas/[06] Modelagem multi-objetivo.md`.
- Implementação (sessão de 20/10/2026, com o Claude Code): o código de
  `src/knapsack_ga/`, os testes, os scripts de `experiments/`, a execução dos
  experimentos (`instances/` e `results/`), a API em `app/`, a interface em
  `app/web/` e a documentação das decisões novas. As decisões Q35 a Q45 foram
  tomadas pelo grupo nessa sessão, com opções propostas pela IA; as Q46 a Q59
  são escolhas de implementação propostas pela IA e aceitas pelo grupo.
- Dominância forte e fraca (Q60 e Q61, 20/10/2026): por sugestão do professor,
  o grupo decidiu testar as duas regras; a IA propôs as opções (escopo, onde a
  regra vale e como documentar), implementou a regra como parâmetro, o
  experimento extra, os testes e o documento `dev-docs/[07]` sobre a escolha do
  plano.
- Issues #10 a #19 (20/10/2026), #27 e #37 a #54 (27/10/2026): escritas em
  sessões com o Claude Code, para os integrantes executarem. As #10 a #19 e a
  #27 partiram de verificações do repositório; as #37 a #54, dos pedidos de
  27/10 e das Aulas 13 a 15, com os números citados conferidos por scripts
  descartáveis. As decisões Q63 e Q64 foram descritas nas issues #11 e #12 e
  implementadas por Camilla Borchhardt (PR #30) e Milena Castro (PR #21).
- Fechamento das issues #10 e #15 (27/10/2026): numa sessão com o Claude Code, a
  IA passou o roteiro da #10 no Chromium e no Firefox, corrigiu os três defeitos
  achados na interface e atualizou `study/implementacao/`, a página da
  `dev-docs/[02]`, a `dev-docs/[03]`, os comentários de cabeçalho dos HTML e os
  números deste README e das `dev-docs/[04]` e `[05]`.
- Organização de `results/` (Q65, 27/10/2026): proposta pela IA numa sessão com
  o Claude Code e aprovada por Amanda Dias; a IA moveu os arquivos para
  `fronts/` e `figures/`, atualizou os caminhos no código e nos documentos e
  rodou os cinco scripts de novo para conferir.
- Diagramas de `dev-docs/diagramas/` (27/10/2026): numa sessão com o Claude
  Code, a IA desenhou em SVG o modelo da Camada 1 e a escolha do plano,
  atualizou o fluxograma do algoritmo com os passos numerados e as decisões da
  `dev-docs/[02]` e exportou os três em PNG para a seção 2 deste README.
- Páginas de `study/apresentacao/` (27/10/2026): escritas numa sessão com o
  Claude Code; explicam as lâminas finais e treinam as perguntas da arguição.
- Pacote por funcionalidade (Q83, 27/10/2026): a pedido de Amanda Dias, numa
  sessão com o Claude Code, a IA moveu os módulos de `src/knapsack_ga/` e os
  testes para uma pasta por funcionalidade, sem mudar a lógica, e criou o
  `context.md` e o `tests/test_architecture.py` (PR #55).
- Revisão de consistência (28/10/2026, três sessões com o Claude Code): a IA
  comparou os documentos com o código e com as issues #37 a #54 e corrigiu
  listas de decisões, comentários, docstrings, a regra das docstrings no
  `CLAUDE.md`, a versão do Node.js na seção 4, o rodapé das issues e esta
  declaração.
- Testes de regressão e resumo das Aulas 13 a 15 (Q66, 28/10/2026, PR #56):
  a IA escreveu o `tests/test_regression.py`, o resumo
  `dev-docs/aulas/[07] Modelagem, implementação e avaliação.md`, a decisão
  Q66 e as atualizações dos documentos.
- GA orientado a objetos (Q67, 28/10/2026): a IA transformou as funções do GA
  em classes (`GeneticAlgorithm`, `GAResult` e as cinco peças), levou a
  avaliação e a validade para `Instance`, escreveu os testes novos e atualizou
  os documentos.
- Revisão de consistência e merge da #40 (28/10/2026, sessão com o Claude Code,
  a pedido de Amanda Dias): a IA comparou o código, os documentos e as issues;
  corrigiu o `context.md`, a Q73 da `dev-docs/[02]` (`.md` e `.html`), a ordem
  da tabela da seção 2, a regra de simplicidade citada neste README e na
  `dev-docs/[05]` e o trecho de `_offer` em `study/implementacao/02-pareto.html`;
  atualizou o acompanhamento da #37 e o texto da #40; conferiu o PR #65, de
  Rafaela Pacheco Nunes, e o mesclou; e comentou na #41 o caso do arquivo vazio
  no modo penalidade. Na mesma sessão, conferiu o PR #66, de Luiza Figueiredo,
  e o mesclou; depois, atualizou a Q41 na `dev-docs/[06]` e neste README,
  formatou a tabela da `dev-docs/[04]` com o Prettier e ajustou à Q80 e às
  contagens de testes as páginas 02, 05, 07 e 08 de `study/implementacao/`. Em
  seguida, conferiu o PR #67, de Milena Castro, e o mesclou; depois, moveu a
  anotação `int | float` de `Requirement` para `Evaluation`, devolveu a
  docstring completa do `RandomRepair`, simplificou a mensagem de erro do peso
  da penalidade, completou o passo 6 do laço na `dev-docs/[02]` (com o
  fluxograma exportado de novo em 3840 × 5804), citou a Q71 nas docstrings de
  `operators.py`, no comentário de `app/api.py`, na `dev-docs/[03]`, na
  `dev-docs/[06]` e nas páginas 04, 05 e 07 de `study/implementacao/`,
  atualizou as contagens de testes e marcou a #41 na #37.
- Revisão de consistência e merge da #46 (28/10/2026, sessão com o Claude Code,
  a pedido de Amanda Dias): a IA corrigiu as listas de decisões do `context.md`,
  deste README, da docstring de `ga/` e dos cartões da `dev-docs/[03]` (PR #68);
  conferiu os PRs #69 e #70, de Luiza Figueiredo, e não os mesclou, porque as
  issues deles dependiam de issues abertas (depois, a autora os mesclou: o #69
  com a #46 já mesclada e o #70 com a #44 ainda aberta); conferiu o PR #71, de
  Milena Castro, e o mesclou a pedido de Amanda Dias; depois, completou a #46:
  os testes de propriedade, das instâncias da entrega e de tempo polinomial
  pedidos na issue, o cálculo único da programação dinâmica em `check_front`, as
  docstrings do `bound_gap`, a Q76 com a complexidade e os achados na
  `dev-docs/[04]` (números conferidos de novo com as funções novas), a Q53 da
  `dev-docs/[02]`, os cartões da `dev-docs/[03]`, o `context.md` e as contagens
  de testes; e fez `GAConfig` e `PenaltyHandler` recusarem `nan` e peso de
  penalidade infinito, que a tela passou a alcançar; e completou a documentação
  dos dois PRs: as faixas da Q46 na `dev-docs/[06]`, a ordem das decisões na
  `dev-docs/[04]`, a linha de `experiment` no `context.md` e o formulário na
  `dev-docs/[03]` e em `study/implementacao/08-interface.html`.
- Revisão de consistência (29/10/2026, sessão com o Claude Code, a pedido de
  Amanda Dias): a IA comparou este README, o `context.md` e os `dev-docs/` com
  o código e os resultados; corrigiu neste README uma frase vencida sobre a
  análise, a lista de decisões da seção 2 e a tabela da sensibilidade, e
  atualizou as perguntas 15 e 20 da `dev-docs/[05]`. Numa segunda sessão no
  mesmo dia, a IA conferiu de novo os documentos, os diagramas e a contagem de
  testes; atualizou neste README o texto alternativo do fluxograma, as linhas
  de `configs/` e `instances/` da seção 3 e a ordem da tabela de decisões, e
  acrescentou à seção 5 o comando do `verify_base.py`. Os diagramas e as
  capturas continuaram iguais ao código, e não foram refeitos.
- A configuração inicial de black/ruff/pytest e o README inicial (anteriores a
  essas sessões) vieram do repositório e não foram escritos com a IA.
- Os prompts usados não estão arquivados neste repositório.

**Configuração da IA:** o arquivo `CLAUDE.md`, na raiz, contém as
instruções dadas ao Claude Code neste projeto: regras de simplicidade (YAGNI,
GA como objetos com peças trocáveis, Q67, semente fixa), convenções de código e o critério de pronto
(Black, Ruff, complexipy e pytest passando). Ele importa o
[`context.md`](../context.md), o mapa do projeto com o vocabulário do domínio e
uma seção por pasta do pacote (Q83).

**Hooks:** o arquivo `.claude/settings.json` configura
dois hooks do Claude Code, com os scripts em `.claude/hooks/`.
O `check_python.sh` roda depois de cada arquivo `.py` criado ou editado pela IA
e confere esse arquivo com Ruff, Black e complexipy; o `check_done.sh` roda
quando a IA vai encerrar uma resposta e, se há arquivo `.py` alterado desde o
último commit, confere o critério de pronto do `CLAUDE.md` (Black, Ruff,
complexipy e pytest). Nos dois, uma falha devolve o erro para a IA, que precisa
corrigir antes de seguir.

**Decisões feitas pelo grupo:**

- Tema, enunciado e uso de GA clássico com dominância (definidos pelo enunciado).
- As decisões de modelagem Q1 a Q22, registradas em `dev-docs/[02]` com o motivo
  de cada uma. A estrutura do esqueleto deriva delas.
- As decisões Q32 e Q33 (`dev-docs/[02]`) e Q34 (`dev-docs/[04]`), sobre
  dominância e escolha de um plano.
- As decisões Q35 a Q45 (`dev-docs/[06]` e Q42 em `dev-docs/[04]`), sobre a
  interface pedida pelo professor.
- As decisões Q60 (`dev-docs/[02]`) e Q61 (`dev-docs/[04]`), sobre testar as
  duas regras de dominância, a partir da sugestão do professor.

**Validação feita pelo grupo:** em 14/10/2026, Camilla Borchhardt rodou
`black --check .`, `ruff check .`, `complexipy` e `pytest -q` num clone limpo do
repositório, fora das sessões com a IA, e todos passaram (1 teste passou e 47
foram pulados, os do esqueleto). Até 20/10/2026, o grupo não fez outra revisão
formal do que a IA produziu.

**Validação feita nas sessões com a IA:** na versão atual, `black --check`,
`ruff check`, `complexipy` e `pytest` (4729 testes passando, nenhum pulado), e
`npm run lint` e `npm run build` na interface. A interface também foi
verificada no navegador (Chromium e Firefox, temas claro e escuro, largura de
celular e casos-limite), com o roteiro e os resultados em
[`dev-docs/[06]`](<[06] Interface.md>), seção "Verificação no
navegador".
