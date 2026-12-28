# Planejamento de releases com algoritmo genético

![Capa com a tela inicial da interface](dev-docs/capturas/capa.png)

[![CI](https://github.com/amandadiasdev/release-planning-genetic-algorithm/actions/workflows/ci.yml/badge.svg)](https://github.com/amandadiasdev/release-planning-genetic-algorithm/actions/workflows/ci.yml)

**Trabalho de disciplina** de Teoria da Computação, na Unipampa, Campus Alegrete, 2026. Feito em grupo de cinco estudantes.

Uma empresa de software precisa escolher quais requisitos entram na próxima versão. Cada requisito tem um esforço em horas, uma satisfação esperada dos clientes e um risco técnico, e a equipe tem um total fixo de horas. O programa resolve essa escolha como uma Mochila 0/1 com dois objetivos, que são maximizar a satisfação e minimizar o risco.

A saída é a fronteira de Pareto, o conjunto de planos em que nenhum é melhor que outro nos dois objetivos ao mesmo tempo. O gerente informa quanto risco aceita e recebe o plano de maior satisfação dentro desse limite.

## Resultados

Foram 18 instâncias, de 10 a 200 requisitos, com 10 execuções do algoritmo genético (GA) e 10 da busca aleatória em cada uma. Os dois métodos avaliam o mesmo número de planos.

- Com 20 requisitos, o GA achou de 81,7 % a 87,4 % da fronteira exata, contra 16,5 % a 20,6 % da busca aleatória.
- Com 50 requisitos ou mais, o GA fica longe da fronteira exata. O acerto médio cai para 1 % a 4 % com 200 requisitos.
- Para o mesmo risco, falta aos planos do GA nas instâncias grandes de 3 % a 8 % de satisfação, em média.

![Taxa de acerto do GA e da busca aleatória por tamanho da instância](results/figures/G4_acerto.png)

As tabelas completas estão em [`results/tabelas.md`](results/tabelas.md).

## Como o algoritmo funciona

<p align="center">
  <img src="dev-docs/diagramas/fluxo-do-algoritmo.png" width="70%" alt="Laço do algoritmo genético: sortear a população, contar dominadores, selecionar por torneio, cruzar, mutar, reparar e guardar os planos não dominados">
</p>

## Como rodar

Requer Python 3.12 ou mais novo, [uv](https://docs.astral.sh/uv/) e, para a interface, Node.js 22.12 ou mais novo.

Uma execução pelo terminal:

```bash
uv sync --locked
uv run python -m knapsack_ga --instance instances/n020_i0.json --max-risk 40
```

A interface no navegador, com a API em Python e as telas em React:

```bash
cd app/web && npm ci && npm run build && cd ../..
uv run python app/server.py
```

Testes e checagens:

```bash
uv run black --check . && uv run ruff check . && uv run complexipy && uv run pytest -q
```

## Estrutura

| Pasta                      | Conteúdo                                                                                                 |
| -------------------------- | -------------------------------------------------------------------------------------------------------- |
| `src/knapsack_ga/`         | O pacote, com uma pasta por funcionalidade                                                               |
| `tests/`                   | Testes do pacote, da API e dos scripts                                                                   |
| `app/`                     | API em Python e interface em React                                                                       |
| `experiments/`, `configs/` | Scripts e configurações dos experimentos                                                                 |
| `instances/`, `results/`   | Instâncias geradas, dados brutos, tabelas e gráficos                                                     |
| `dev-docs/`                | Modelagem, plano de experimentos, slides e o [relatório completo](<dev-docs/[08] Relatório completo.md>) |

## Uso de IA

O código teve auxílio do Claude Code, e o grupo tomou as decisões de modelagem. A declaração detalhada está no [relatório completo](<dev-docs/[08] Relatório completo.md>), seção 7.

## Equipe

| Nome               | GitHub                                             |
| ------------------ | -------------------------------------------------- |
| Amanda Dias        | [@amandadiasdev](https://github.com/amandadiasdev) |
| Camilla Borchhardt | [@camillabdt](https://github.com/camillabdt)       |
| Luiza Figueiredo   | [@Luizavfig](https://github.com/Luizavfig)         |
| Milena Castro      | [@MilenaCastroo](https://github.com/MilenaCastroo) |
| Rafaela Nunes      | [@rafaelapnunes](https://github.com/rafaelapnunes) |

Professor: Paulo Silas Severo de Souza.

## Sobre este repositório

Esta é a cópia pública do repositório privado do grupo. Ela traz o código final, sem o histórico de commits, sem o material da disciplina e sem as páginas de estudo.
