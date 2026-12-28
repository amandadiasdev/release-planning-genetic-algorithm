"""Experimento extra: o GA com dominância fraca e forte nas instâncias pequenas.

O professor sugeriu testar as duas regras da aula (Q60, Q61). Para cada
instância com gabarito (n = 10, 15 e 20) e cada uma das 10 sementes, o script
roda o GA com a regra forte e grava
``results/fronts/<instância>_ga_strong_run<k>.csv`` (Q65).
As execuções com a regra fraca são as de ``run_experiments.py``, já gravadas:
a mesma semente dá a mesma execução. Depois compara cada arquivo com a
fronteira exata de Pareto (Q23) e grava ``results/dominance.csv`` (uma linha
por execução e regra), a tabela T6 em ``results/dominance.md`` e em
``results/dominance.json`` (lida pela tela Resultados, Q40) e o gráfico G5, em
``results/figures/``.

Uso: ``python experiments/compare_dominance.py``, depois de ``run_experiments.py``.
"""

import json
import random
from dataclasses import replace
from pathlib import Path

from matplotlib.figure import Figure

from knapsack_ga.experiment import MUTED, SURFACE, compare, styled_axes
from knapsack_ga.ga import run_ga
from knapsack_ga.instances import load_instance
from make_report import (
    TableData,
    column,
    describe,
    grouped,
    median_run,
    save,
    table,
)
from results_io import read_front, read_rows, write_front, write_rows
from settings import (
    FRONTS_DIR,
    GA_CONFIG,
    INSTANCES_DIR,
    INSTANCES_PER_SIZE,
    RESULTS_DIR,
    RUNS_PER_INSTANCE,
    SIZES_WITH_EXACT,
    instance_name,
    run_seed,
)

RULE_NAMES = {"weak": "fraca", "strong": "forte"}
T6_TITLE = "Dominância fraca e forte nas instâncias pequenas"
HEADER = ("instance", "n", "rule", "run", "exact_size", "archive_size")
HEADER += ("found", "missed", "dominated", "hit_rate")
# O G5 mostra a execução mediana de cada regra na menor instância: com 24 pontos
# exatos os planos extras da forte ficam visíveis; com 76 (T5) eles se sobrepõem.
G5_INSTANCE = instance_name(10, 0)
STYLE = {
    "exact": {"color": "#2a78d6", "marker": "o", "label": "Fronteira exata (Pareto)"},
    "weak": {"color": "#eb6834", "marker": "x", "label": "GA, dominância fraca"},
    "strong": {"color": "#1baf7a", "marker": "+", "label": "GA, dominância forte"},
}


def small_instances() -> list[tuple[int, int]]:
    """Os 9 pares ``(size, index)`` com gabarito (Q13)."""
    return [(s, i) for s in SIZES_WITH_EXACT for i in range(INSTANCES_PER_SIZE)]


def front_file(name: str, rule: str, run: int) -> Path:
    """O CSV da execução: o do GA já gravado (fraca) ou o deste script (forte)."""
    algorithm = "ga" if rule == "weak" else "ga_strong"
    return FRONTS_DIR / f"{name}_{algorithm}_run{run}.csv"


def run_strong(name: str, size: int, index: int) -> None:
    """Roda as 10 execuções com a regra forte, mesmas sementes do GA (Q61)."""
    instance = load_instance(INSTANCES_DIR / f"{name}.json")
    config = replace(GA_CONFIG, dominance="strong")
    for run in range(RUNS_PER_INSTANCE):
        archive = run_ga(instance, config, random.Random(run_seed(size, index, run)))
        write_front(front_file(name, "strong", run), archive.plans)


def compare_runs(name: str, size: int) -> list[tuple]:
    """Uma linha de ``dominance.csv`` por regra e execução da instância (Q23, Q61)."""
    exact = read_front(FRONTS_DIR / f"{name}_exact.csv")
    rows = []
    for rule in RULE_NAMES:
        for run in range(RUNS_PER_INSTANCE):
            front = read_front(front_file(name, rule, run))
            counts = compare(exact, front)
            rows.append(
                (name, size, rule, run, len(exact), len(front))
                + tuple(counts[k] for k in ("found", "missed", "dominated"))
                + (counts["found"] / len(exact),)
            )
    return rows


def t6_data(rows: list[dict[str, str]]) -> TableData:
    """T6: por instância e regra, tamanho do arquivo, achados, fora e taxa (Q61).

    "Fora da fronteira" são os planos do arquivo dominados por um ponto exato:
    pela fraca eles só aparecem quando o GA errou; pela forte, também quando
    um empate protegeu um plano que a fraca descartaria.
    """
    groups = grouped(rows, "instance", "rule")
    lines = []
    for size, index in small_instances():
        name = instance_name(size, index)
        for rule, label in RULE_NAMES.items():
            group = groups[(name, rule)]
            cells = [describe(column(group, k)) for k in ("archive_size", "found")]
            cells.append(describe(column(group, "dominated")))
            cells.append(describe(column(group, "hit_rate"), scale=100) + " %")
            lines.append((name, label, group[0]["exact_size"], *cells))
    header = ("Instância", "Regra", "Fronteira exata", "Planos no arquivo")
    header += ("Achados", "Fora da fronteira", "Taxa de acerto")
    return header, lines


def t6(rows: list[dict[str, str]]) -> str:
    """A T6 em Markdown, para ``dominance.md`` (Q61)."""
    return table(*t6_data(rows))


def t6_json(rows: list[dict[str, str]]) -> str:
    """A T6 no formato de ``tabelas.json``, para a tela Resultados (Q40, Q61)."""
    header, lines = t6_data(rows)
    data = {
        "tables": [
            {"id": "T6", "title": T6_TITLE, "header": list(header), "rows": lines}
        ]
    }
    return json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n"


def g5(rows: list[dict[str, str]]) -> None:
    """G5: fronteira exata e a execução mediana de cada regra, sobrepostas (Q61)."""
    groups = grouped(rows, "instance", "rule")
    fig = Figure(figsize=(5.6, 4.2), facecolor=SURFACE)
    ax = fig.subplots()
    fronts = {"exact": read_front(FRONTS_DIR / f"{G5_INSTANCE}_exact.csv")}
    for rule in RULE_NAMES:
        run = int(median_run(groups[(G5_INSTANCE, rule)])["run"])
        fronts[rule] = read_front(front_file(G5_INSTANCE, rule, run))
    for kind, front in fronts.items():
        style = STYLE[kind]
        hollow = {"facecolors": "none", "edgecolors": style["color"], "s": 40}
        colors = hollow if kind == "exact" else {"c": style["color"], "s": 34}
        risks, sats = [e.risk for _, e in front], [e.satisfaction for _, e in front]
        ax.scatter(risks, sats, marker=style["marker"], label=style["label"], **colors)
    n = G5_INSTANCE[1:4].lstrip("0")
    styled_axes(ax, f"{G5_INSTANCE} (n = {n}): fraca e forte")
    ax.set_xlabel("Risco total R", color=MUTED)
    ax.set_ylabel("Satisfação total S", color=MUTED)
    ax.legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, "G5_dominancia.png")


def write_report() -> None:
    """Grava a T6 (Markdown e JSON, com LF) e o G5 de ``dominance.csv`` (Q61, Q86)."""
    rows = read_rows(RESULTS_DIR / "dominance.csv")
    text = f"# T6. {T6_TITLE} (Q61)\n\n"
    text += "Gerado por `experiments/compare_dominance.py`.\n\n" + t6(rows) + "\n"
    (RESULTS_DIR / "dominance.md").write_text(text, encoding="utf-8", newline="\n")
    (RESULTS_DIR / "dominance.json").write_text(
        t6_json(rows), encoding="utf-8", newline="\n"
    )
    g5(rows)


def main() -> None:
    """Roda a regra forte, compara as duas com o gabarito e grava T6 e G5."""
    rows = []
    for size, index in small_instances():
        name = instance_name(size, index)
        run_strong(name, size, index)
        rows += compare_runs(name, size)
        print(f"{name}: pronto")
    write_rows(RESULTS_DIR / "dominance.csv", HEADER, rows)
    write_report()


if __name__ == "__main__":
    main()
