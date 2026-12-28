# Contexto do projeto

O mapa do projeto, para pessoas e agentes. Uma mudança costuma mexer numa pasta só: leia a seção dela em
"Funcionalidades" antes de abrir o código.

## O problema

Tema X05 (`dev-docs/[01] Descrição do Problema.md`): uma empresa de software
decide quais requisitos entram na próxima versão do produto. Cada requisito tem
um esforço em horas, uma satisfação esperada dos clientes e um risco técnico, e
os requisitos não dependem uns dos outros. É a Mochila 0/1 multiobjetivo:
maximizar a satisfação total e minimizar o risco total sem passar das horas da
equipe, com cada requisito no máximo uma vez. O algoritmo é um Algoritmo
Genético (GA) clássico com dominância de Pareto, e a saída é o conjunto de
planos não dominados, com os dois objetivos de cada um.

## Termos do domínio

Use estes nomes no código, nos testes e nos documentos:

- **Requirement** (requisito): um item com `effort` (horas), `satisfaction`
  (satisfação) e `risk` (risco).
- **Capacity** (capacidade): o total de horas da equipe.
- **Plan** (plano): um vetor de bits; o bit `i` igual a 1 quer dizer que o
  requisito `i` foi escolhido.
- **Feasible** (válido): o esforço total do plano é no máximo a capacidade.
- **Objectives** (objetivos): maximizar a satisfação total e minimizar o risco
  total.
- **Weak dominance** (dominância fraca): igual ou melhor nos dois objetivos e
  melhor em pelo menos um; é o nome do professor para a dominância de Pareto,
  implementada por `dominates` (Q32). **Strong dominance** (dominância forte,
  melhor nos dois) é `strongly_dominates`, usada só quando
  `GAConfig.dominance == "strong"`, no experimento que compara as duas regras
  (Q60, Q61) e na tela Execução, para comparar as duas numa instância (Q89).
- **Pareto front** (fronteira de Pareto): os planos válidos não dominados, cada
  um com os valores dos dois objetivos. É a saída do programa.
- **Risk limit** (limite de risco): a preferência `L` do gerente;
  `best_within_risk` devolve o plano da fronteira com a maior satisfação e
  risco no máximo `L`, ou `None` (Q33). O método está em
  `dev-docs/[07] Escolha do melhor plano.md`.

## Funcionalidades

O pacote `src/knapsack_ga/` é organizado por funcionalidade (Q83): cada pasta
junta tudo de uma funcionalidade. Os nomes listados em "API" são o `__all__` do
`__init__.py` da pasta. Os testes de cada pasta ficam em `tests/<pasta>/`.

### `problem/`

O problema: requisito, instância, plano, avaliação e validade (Camada 1 da
[02]). `model.py` traduz o modelo matemático para Python, com contas inteiras;
`Instance.evaluate` e `Instance.is_valid` avaliam e validam os planos (Q67).
`relaxation.py` dá os limites de satisfação e de risco pelas relaxações, em
tempo polinomial e com `Fraction` (Q76).

- API: `Requirement`, `Instance`, `Evaluation`, `Plan`,
  `satisfaction_upper_bound`, `risk_lower_bound`,
  `satisfaction_upper_bound_within_risk`.
- Decisões: Q1 a Q7, Q67, Q76. Testes: `tests/problem/`.

### `instances/`

Gera, lê e grava as instâncias, cada uma com a sua semente. `generator.py`
sorteia uma instância com `GeneratorSpec` e `InstanceGenerator`, mantendo os
padrões da entrega e limitando as tentativas (Q72); `storage.py` grava e lê o JSON.
`jsonl.py` representa registros, conjuntos e suas configurações (Q73).
`__main__.py` gera os JSONLs de `instance_sets`, sem sobrescrever conteúdo diferente.

- API: `GeneratorSpec`, `InstanceGenerator`, `save_instance`, `load_instance`,
  `InstanceRecord`, `InstanceSet`, `InstanceSetSpec`.
- Decisões: Q13 a Q16, Q54, Q72, Q73, Q86. Testes: `tests/instances/`.

### `pareto/`

Compara planos por dominância, guarda a fronteira encontrada num arquivo
separado da população e escolhe um plano dela pelo limite de risco.
`dominance.py` tem as duas regras e a contagem de dominadores, `archive.py` os
dois arquivos (o `update` deles diz se o arquivo mudou, Q67) e `decision.py` a
escolha do gerente. A Q82 identifica os vértices suportados pela soma
ponderada: `lower_hull_mask` aplica Andrew aos dois objetivos a minimizar,
e `supported_plans` converte os planos em (-S, R). Pontos colineares internos
não contam como suportados.

- API: `Rule`, `RULES`, `dominates`, `strongly_dominates`, `dominator_counts`,
  `Archive`, `PairwiseArchive`, `AnyArchive`, `new_archive`,
  `best_within_risk`, `lower_hull_mask`, `supported_plans`.
- Decisões: Q8, Q20, Q22, Q32, Q33, Q55, Q60, Q67, Q82. Testes: `tests/pareto/`.

### `ga/`

O algoritmo genético e os parâmetros dele, como objetos (Q67). `config.py`
guarda os números do GA e a regra de dominância. `algorithm.py` tem
`GeneticAlgorithm`, que recebe as peças no construtor e repete as gerações, o
`GAResult` que ele devolve e a fachada `run_ga`, que devolve só o arquivo.
`operators.py` tem as peças que mexem nos planos, uma classe imutável por
decisão (Camada 2 da [02]): `RandomInitializer`, `TournamentSelection` (com o
tamanho do torneio, Q69), `OnePointCrossover` (com a taxa de cruzamento, Q68),
`BitFlipMutation`. `constraints.py` tem `ConstraintHandler`, `RepairHandler`,
`PenaltyHandler` e `RandomRepair`: no padrão o reparo mantém a população válida;
com penalidade (Q71), só o arquivo filtra os planos válidos. `stopping.py` tem
os critérios de parada (Q70): `GAState`, a interface `StopCriterion`,
`MaxGenerations`, `MaxEvaluations`, `Stagnation`, `SatisfactionGap` (perto do
limite superior da relaxação, Q76) e `first_reached`;
`GAConfig.stop_criteria()` diz quais estão ligados, e `GeneticAlgorithm.run`
acrescenta o `SatisfactionGap` quando `bound_gap` existe. Com
`evaluations_per_requirement` (Q78), `GAConfig.for_size(n)` troca o orçamento
por `population_size + evaluations_per_requirement · n` antes do laço.

- API: `GAConfig`, `GeneticAlgorithm`, `GAResult`, `GenerationObserver`,
  `run_ga`, `RandomInitializer`, `TournamentSelection`, `OnePointCrossover`,
  `BitFlipMutation`, `ConstraintHandler`, `RepairHandler`, `PenaltyHandler`,
  `RandomRepair`, `GAState`, `StopCriterion`,
  `MaxGenerations`, `MaxEvaluations`, `Stagnation`, `SatisfactionGap`,
  `first_reached`.
- Decisões: Q8 a Q12, Q18, Q19, Q21, Q41, Q53, Q60, Q62, Q67 a Q71, Q76, Q78.
  Testes: `tests/ga/`, com as propriedades em várias instâncias e
  configurações em `tests/ga/test_ga_properties.py`.

### `references/`

As réguas do GA. `exact.py` enumera todos os planos de uma instância pequena
(até `MAX_SIZE = 20` requisitos) e devolve a fronteira exata, pela regra fraca
ou pela forte. `bounds.py` tem as programações dinâmicas, que dão o maior `S`
(`max_satisfaction`) e os pares da fronteira exata (`exact_pairs`) em qualquer
tamanho, e `check_front`, que confere validade, dominância e limites de uma
fronteira (Q76). `random_search.py` tem `RandomSearch`, a linha de base, com a
mesma inicialização reparada da população do GA e orçamento explícito (Q25,
Q74). O GA não importa esta pasta: a força bruta e as programações dinâmicas
são exponenciais ou pseudo-polinomiais.

- API: `exact_front`, `MAX_SIZE`, `max_satisfaction`, `exact_pairs`,
  `check_front`, `RandomSearch`.

- Decisões: Q13, Q22, Q25, Q60, Q74, Q76. Testes: `tests/references/`.

### `experiment/`

O arcabouço de experimentos configurados por JSON (Q74). `config.py` valida
`ExperimentConfig` e produz `Setting`: uma base mais variações de um parâmetro
por vez. Os JSONLs precisam coincidir com a especificação e suas sementes.
`runner.py` executa `run` e `run_all`, devolve `RunResult` e grava os brutos
incrementalmente, com flush após cada execução. O GA é seguido pelo random
com o mesmo orçamento efetivamente usado. `__main__.py` recebe `configs/<nome>.json`.

`provenance.py` lê o commit (`GitState`) e o ambiente (`Environment`), calcula
hashes e monta o `manifest.json` (`Manifest`, Q75). `run_all` usa `execution_id`
para nomear a pasta com horário e commit; recusa árvore suja por padrão.
`--allow-dirty` permite conferência local, marcada no manifesto e no nome,
com as alterações rastreadas salvas em `uncommitted.diff` e seu hash em outputs.
A quantidade de registros de cada conjunto usa a chave `instances`; os horários
do manifesto levam o fuso local e precisão de segundos.
O manifesto começa em running e só muda para complete ao terminar, com hashes,
contagens e duração. `processor` também é usado por `experiments/make_report.py`.

`analysis.py` lê brutos com `RawResults.load` e gera métricas, resumos e
comparações pareadas, sem rodar o GA (Q77). Confere hashes dos brutos e das
instâncias. O comando é `python -m knapsack_ga.experiment.analysis results/raw/<execução>`.
`metrics.py` tem `compare`; `figures.py` guarda o estilo comum dos gráficos.
`references_summary.csv` resume as referências exatas com tamanho, suportados
e não suportados (Q82), e entra nos hashes do manifesto derivado. Só as
pastas derivadas depois da Q82 (`base` e as quatro de `cenarios`) o têm; as
outras nove foram analisadas antes e continuam como estão. O estilo
e as figuras incluem pontos/medianas de sensibilidade ou as barras de cenários. A DP exata é
calculada uma vez por par conjunto/instância e reutilizada entre execuções.

- API: `RawResults`, `compare`, `styled_axes`, `STYLE`, `SURFACE`, `MUTED`,
  `Setting`, `ExperimentConfig`, `RunResult`, `run`, `run_all`,
  `sha256_bytes`, `sha256_file`, `processor`, `GitState`, `Environment`,
  `Manifest`, `execution_id`.
- Decisões: Q25, Q27, Q56, Q74, Q75, Q77, Q82, Q86. Testes: `tests/experiment/`; a
  fixture `git_repo`, em `tests/conftest.py`, cria um repositório de teste;
  `raw_folder` executa o exemplo nesse repositório para os testes da análise e da
  #51. `test_committed_results.py` confere os hashes das pastas versionadas de
  `results/raw/` e `results/derived/` (Q86).

### `cli.py`

A linha de comando (`python -m knapsack_ga`): roda uma execução avulsa com os
números que o usuário der e imprime a fronteira e o plano escolhido. Fica na
raiz do pacote, com `__init__.py` e `__main__.py`, porque junta várias
funcionalidades. Os padrões da execução avulsa ficam aqui, e a API os importa.

- Decisões: Q33, Q37, Q60, Q62, Q68 a Q72, Q76. Testes: `tests/test_cli.py`.

### `app/`

A interface. `api.py` monta as respostas (sem HTTP), `server.py` serve as
rotas e `web/` é o React, que só desenha o que o servidor devolve e nunca
reimplementa o GA (Q39).

- Decisões: Q35 a Q52 (menos Q42), Q63, Q64, Q80 e Q87 a Q89. Testes:
  `tests/interface/`.

### `experiments/`

`verify_base.py` confere fronteiras, referências exatas e taxas de acerto do
arcabouço contra os CSVs da entrega (Q81), sem executar buscas.

Os cinco scripts da entrega, rodados na ordem de 1 a 5, mais `settings.py` (os
números dos experimentos), `results_io.py` (fronteiras em CSV) e
`random_search.py` (fachada que chama `references.RandomSearch`, Q74). Eles leem `instances/` e gravam
`results/`.

- Decisões: Q23 a Q31, Q34, Q42, Q56 a Q59, Q61, Q65, Q66, Q74, Q77, Q81, Q84 e Q86. Testes:
  `tests/delivery/` e `tests/test_regression.py`, que confere que o código
  reproduz `instances/` e `results/fronts/` (Q66).

## Quem pode importar quem

| Funcionalidade                                       | Pode importar             |
| ---------------------------------------------------- | ------------------------- |
| `problem`                                            | nenhuma outra             |
| `instances`                                          | `problem`                 |
| `pareto`                                             | `problem`                 |
| `ga`                                                 | `problem`, `pareto`       |
| `references`                                         | `problem`, `pareto`, `ga` |
| `experiment`                                         | todas as anteriores       |
| `cli.py`, `app/`, `experiments/`, `study/`, `tests/` | todas                     |

A tabela evita ciclos e impede, pela própria estrutura, que o GA chame a força
bruta ou a programação dinâmica (regra do tempo polinomial, #46).

Fora da pasta de uma funcionalidade, só se importa do pacote dela:
`from knapsack_ga.ga import GAConfig`, nunca
`from knapsack_ga.ga.config import GAConfig`. Dentro da pasta, os módulos
importam uns aos outros pelo caminho completo
(`from knapsack_ga.pareto.dominance import dominates`).
`tests/test_architecture.py` confere a tabela, a regra de importação, a
docstring e o `__all__` de cada pasta e as seções deste arquivo.

## Onde estão as decisões

As decisões têm números Qnn. Uma decisão nova recebe o próximo número livre,
entra no documento do assunto e nesta tabela, e a docstring que a implementa
a cita ("Ver Q12").

| Documento                                  | Decisões                                                                             |
| ------------------------------------------ | ------------------------------------------------------------------------------------ |
| `dev-docs/[02] Modelagem do Problema.md`   | Q1 a Q22 (não há Q17), Q32, Q33, Q41, Q53 a Q55, Q60, Q62, Q67 a Q73, Q82, Q83 e Q85 |
| `dev-docs/[04] Plano de experimentos.md`   | Q23 a Q31, Q34, Q42, Q56 a Q59, Q61, Q65, Q66, Q74 a Q79, Q81, Q84 e Q86             |
| `dev-docs/[06] Interface.md`               | Q35 a Q52 (menos Q42; a Q41 resume a da [02]), Q63, Q64, Q80 e Q87 a Q89             |
| `dev-docs/[07] Escolha do melhor plano.md` | o método de escolha do gerente (Q33) e os planos suportados (Q82)                    |

Q67 a Q84 foram reservadas pelas issues #39 a #54, e a Q85 pela #58;
a tabela da #37 diz qual número cabe a cada issue e em que documento entra.
As Q67 (#39), Q68 a Q70 (#40), Q71 (#41), Q72 (#42), Q73 (#43), Q83 (#53) e Q85 (#58), mais a Q82 (#52), já
estão na [02]; as Q74 (#44), Q75 (#45), Q76 (#46), Q77 (#47), Q78 (#48), Q79 (#49), Q81 (#51) e Q84 (#54) estão na
[04]; a Q80 (#50) está na [06]. A Q86 (quebras de linha e hashes) veio da revisão
de 29/10/2026 e está na [04]; as Q87 e Q88 (registro da execução na interface)
e a Q89 (regra de dominância na tela Execução) estão na [06].

## Dados e resultados

- `instances/`: as 18 instâncias JSON dos experimentos, 3 por tamanho
  (`n = 10, 15, 20, 50, 100, 200`), cada uma com a sua semente (Q13, Q16,
  Q42). `python experiments/generate_instances.py` recria os mesmos arquivos.
- `results/` (Q65): na raiz, `tabelas.md`, `tabelas.json`, `dominance.md`,
  `dominance.json` e os CSV de resumo (`runs.csv`, `exact_times.csv`,
  `comparison.csv`, `dominance.csv`); `fronts/` guarda as 468 fronteiras (450
  execuções, 9 exatas e 9 melhores conhecidas) e `figures/` os gráficos G1 a
  G5. A interface lê esses arquivos.
- `configs/` (Q74): arquivos JSON com conjuntos, algoritmos, sementes, parâmetros
  e variações isoladas. `exemplo.json` executa 16 combinações em dois tamanhos.
- `instances/exemplo.jsonl` (Q73, Q74): duas instâncias versionadas, n = 5 e 8,
  geradas pela configuração de exemplo, separadas dos 18 JSONs da entrega.
- `results/raw/` (Q74): uma pasta por rodada, com horário UTC no nome, contendo
  `config.json` (bytes originais), `runs.csv`, `fronts.jsonl`, `references.jsonl`
  e `manifest.json` (Q75), com commit, ambiente e hashes.
  Resultados brutos nunca são editados à mão. `exemplo-*` fica fora do git.
  `.gitattributes` faz o Git guardar os bytes exatos de `configs/`,
  `instances/` e `results/`, sem trocar a quebra de linha (Q86).
- `results/derived/` (Q77): uma pasta por rodada bruta, com `analysis.csv`,
  `summary.csv`, `summary.md`, `paired.csv`, `figures/` e manifesto derivado.
  Pode ser refeita pela análise; os brutos ficam inalterados. `exemplo-*` é ignorado pelo git.
- `configs/sensibilidade-n10.json`, `sensibilidade.json` e
  `sensibilidade-grandes.json` (Q78): os degraus 1 a 3 da sensibilidade, com
  os conjuntos `instances/calibracao-n10.jsonl`, `calibracao.jsonl` e
  `calibracao-grandes.jsonl` (sementes a partir de 5000, longe das da entrega);
  os brutos e derivados de cada degrau estão em `results/raw/` e
  `results/derived/`.
- `configs/entrega-vencedores.json` (Q78): a base e as três variações que
  venceram o gatilho da sensibilidade, nas 18 instâncias da entrega
  (`instances/entrega-pequenas.jsonl` e `entrega-grandes.jsonl`, iguais aos
  JSONs de `instances/` pela regra de sementes da Q56).
- `configs/orcamento-grandes.json` (Q85): a base e o orçamento de 1.000
  avaliações por requisito com `n = 50`, `100` e `200`, no conjunto
  `instances/calibracao-grandes-200.jsonl`; as instâncias de `n = 50` e `100`
  são as mesmas de `calibracao-grandes.jsonl`.
- `configs/entrega-orcamento-pequenas.json` e `entrega-orcamento-grandes.json`
  (Q85): a entrega com o orçamento da Q85, GA e busca aleatória, nos conjuntos
  `instances/entrega-pequenas.jsonl` e `entrega-grandes.jsonl`, iguais aos 18
  JSONs de `instances/` pela regra de sementes da Q56.
- `configs/cenarios-n10.json`, `cenarios.json` e `cenarios-grandes.json`
  (Q79): GA e busca aleatória em cinco cenários do gerador (`horas30`,
  `horas50`, `horas70`, `ligacao1`, `ligacao4`), com os 15 conjuntos
  `instances/cenarios-*.jsonl` (`seed_offset` 10000); com `n ≥ 50`, o
  orçamento é o da Q85. Os brutos e derivados dos três degraus estão em
  `results/raw/` e `results/derived/`, mais uma rodada das grandes com 20.100
  avaliações, que serve de comparação.

A reprodução da entrega (Q81) usa `configs/base-n10.json`, `base.json` e
`dominancia.json`, com os conjuntos versionados `instances/base-n10.jsonl`,
`base.jsonl` e `base-pequenas.jsonl`. Sementes e instâncias coincidem com os
18 JSONs originais. As três rodadas têm brutos completos e derivados em
`results/raw/` e `results/derived/`, com árvore limpa e conferência pela Q81.

## Como rodar e testar

```bash
uv sync --locked
uv run black --check . && uv run ruff check . && uv run complexipy && uv run pytest -q
cd app/web && npm ci && npm run lint && npm run build
```

`pytest tests/<funcionalidade>` roda só os testes de uma pasta (por exemplo,
`pytest tests/ga`). As subpastas de `tests/` não têm `__init__.py`, então todo
arquivo de teste precisa de um nome único; uma fixture usada por mais de uma
pasta fica em `tests/conftest.py`. Os comandos da linha de comando, dos cinco
scripts e da interface estão na seção 5 do `README.md`.

As dependências são travadas em `uv.lock` e exportadas, com hashes, para
`requirements.txt` e `requirements-dev.txt` (Q84). Sem uv, crie um ambiente
com `python -m venv .venv`, ative-o e rode `pip install -r requirements-dev.txt`
e `pip install -e . --no-deps`. `.python-version` seleciona Python 3.13 para
uv e CI; o pacote continua compatível com Python ≥ 3.12. Mudanças de versões
usam `uv add` ou `uv lock`, com reexportação dos dois requirements no mesmo PR.
