"""Tabelas e gráficos dos resultados (enunciado, seção 3.2; Q26 a Q34).

A entrega final pede resultados em gráficos e tabelas, com a análise separada
da interpretação (Q30). Este script lê ``results/`` e gera, sem rodar nenhum
algoritmo de novo, as tabelas T1 a T5 em ``results/tabelas.md`` (e em
``results/tabelas.json``, para a interface; Q58) e os gráficos G1 a G4 em
PNG, em ``results/figures/`` (Q65). Nos gráficos de fronteira, o risco fica no
eixo x e a satisfação no eixo y. Os gráficos são desenhados com ``matplotlib``,
como o G5 de ``compare_dominance.py``.

Uso: ``python experiments/make_report.py``, depois de ``compare_with_exact.py``.
"""

import json
import math
import platform
import statistics
from collections import defaultdict
from collections.abc import Sequence

from matplotlib.figure import Figure  # desenha e grava PNG sem abrir janela

from knapsack_ga.experiment import MUTED, STYLE, SURFACE, processor, styled_axes
from knapsack_ga.instances import load_instance
from knapsack_ga.pareto import best_within_risk
from results_io import read_front, read_rows
from settings import (
    FIGURES_DIR,
    FRONTS_DIR,
    INSTANCES_DIR,
    RESULTS_DIR,
    SIZES_WITH_EXACT,
    SIZES_WITHOUT_EXACT,
    all_instances,
    instance_name,
)

REFERENCE_NAMES = {"exact": "exata", "best_known": "melhor conhecida"}
# Uma tabela: o cabeçalho e as linhas, já formatadas como texto.
TableData = tuple[Sequence[str], list[Sequence]]
# Limites do gerente na T5: 25 %, 50 % e 75 % do maior risco da fronteira exata
# de n020_i0, a mesma instância do G1 (Q34, Q59).
T5_INSTANCE = instance_name(20, 0)
T5_FRACTIONS = (0.25, 0.5, 0.75)


def num(value: float, digits: int = 2) -> str:
    """Número com vírgula decimal, como no texto do relatório."""
    return f"{value:.{digits}f}".replace(".", ",")


def describe(values: Sequence[float], digits: int = 1, scale: float = 1) -> str:
    """Média ± desvio-padrão (mínimo a máximo) das 10 execuções (Q26)."""
    scaled = [v * scale for v in values]
    sd = statistics.stdev(scaled) if len(scaled) > 1 else 0.0
    mean = statistics.mean(scaled)
    low, high = min(scaled), max(scaled)
    spread = f"{num(low, digits)} a {num(high, digits)}"
    return f"{num(mean, digits)} ± {num(sd, digits)} ({spread})"


def table(header: Sequence[str], rows: Sequence[Sequence[str]]) -> str:
    """Uma tabela em Markdown."""
    lines = ["| " + " | ".join(header) + " |", "|" + " --- |" * len(header)]
    lines += ["| " + " | ".join(str(c) for c in row) + " |" for row in rows]
    return "\n".join(lines)


def grouped(rows: list[dict[str, str]], *keys: str) -> dict[tuple, list[dict]]:
    """Agrupa as linhas de um CSV pelas colunas dadas."""
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(row[k] for k in keys)].append(row)
    return groups


def median_run(rows: list[dict[str, str]]) -> dict[str, str]:
    """A execução mediana: a 5ª menor taxa de acerto; empate, menor número (Q28)."""
    ordered = sorted(rows, key=lambda r: (float(r["hit_rate"]), int(r["run"])))
    return ordered[(len(ordered) - 1) // 2]


def column(rows: list[dict[str, str]], name: str) -> list[float]:
    """Os valores de uma coluna como números."""
    return [float(r[name]) for r in rows]


def front_of(instance: str, algorithm: str, run: str | None = None) -> list:
    """Lê a fronteira gravada de uma execução ou de uma referência."""
    suffix = f"_run{run}" if run is not None else ""
    return read_front(FRONTS_DIR / f"{instance}_{algorithm}{suffix}.csv")


def t1_instances() -> TableData:
    """T1: as 18 instâncias, com ``n``, soma dos esforços, ``C`` e semente."""
    rows = []
    for size, index in all_instances():
        name = instance_name(size, index)
        path = INSTANCES_DIR / f"{name}.json"
        instance = load_instance(path)
        seed = json.loads(path.read_text(encoding="utf-8"))["seed"]
        total = sum(r.effort for r in instance.requirements)
        rows.append((name, size, total, instance.capacity, seed))
    return ("Instância", "n", "Σ eᵢ", "C", "Semente"), rows


def counts_cells(rows: list[dict[str, str]]) -> list[str]:
    """Achados, perdidos, dominados e taxa de acerto, resumidos (Q23, Q26)."""
    cells = [describe(column(rows, k)) for k in ("found", "missed", "dominated")]
    return [*cells, describe(column(rows, "hit_rate"), scale=100) + " %"]


def t2_small(comparison, runs, exact_times) -> TableData:
    """T2: instâncias pequenas, contra a fronteira exata (P1, P3, P4)."""
    seconds = grouped(runs, "instance", "algorithm")
    exact = grouped(exact_times, "instance")
    rows = []
    for (name, algorithm), group in grouped(
        comparison, "instance", "algorithm"
    ).items():
        if algorithm != "ga" or int(group[0]["n"]) not in SIZES_WITH_EXACT:
            continue
        ga_time = describe(column(seconds[(name, "ga")], "seconds"), digits=2)
        bf_time = describe(column(exact[(name,)], "seconds"), digits=2)
        rows.append(
            (name, group[0]["reference_size"], *counts_cells(group), ga_time, bf_time)
        )
    header = ("Instância", "Fronteira exata", "Achados", "Perdidos", "Dominados")
    header += ("Taxa de acerto", "Tempo do GA (s)", "Força bruta (s)")
    return header, rows


def t3_large(comparison, runs) -> TableData:
    """T3: instâncias grandes, contra a melhor fronteira conhecida (P3, P4)."""
    by_run = grouped(runs, "instance", "algorithm")
    rows = []
    for (name, algorithm), group in grouped(
        comparison, "instance", "algorithm"
    ).items():
        if algorithm != "ga" or int(group[0]["n"]) not in SIZES_WITHOUT_EXACT:
            continue
        sizes = describe(column(by_run[(name, "ga")], "archive_size"))
        ga_time = describe(column(by_run[(name, "ga")], "seconds"), digits=2)
        rows.append(
            (name, group[0]["reference_size"], *counts_cells(group), sizes, ga_time)
        )
    header = ("Instância", "Melhor conhecida", "Achados", "Perdidos", "Dominados")
    header += ("Taxa de acerto", "Planos no arquivo", "Tempo do GA (s)")
    return header, rows


def t4_baseline(comparison) -> TableData:
    """T4: taxa de acerto do GA e da busca aleatória em cada instância (P2)."""
    groups = grouped(comparison, "instance", "algorithm")
    rows = []
    for size, index in all_instances():
        name = instance_name(size, index)
        cells = [
            describe(column(groups[(name, alg)], "hit_rate"), scale=100) + " %"
            for alg in ("ga", "random")
        ]
        reference = REFERENCE_NAMES[groups[(name, "ga")][0]["reference"]]
        rows.append((name, reference, *cells))
    return ("Instância", "Referência", "GA", "Busca aleatória"), rows


def pair(entry) -> str:
    """O par ``(S, R)`` de um plano, ou "nenhum" (Q33)."""
    if entry is None:
        return "nenhum"
    return f"({entry[1].satisfaction}, {entry[1].risk})"


def t5_choice(comparison) -> TableData:
    """T5: o plano que o gerente recebe para cada limite de risco (Q33, Q34)."""
    exact = front_of(T5_INSTANCE, "exact")
    ga_rows = grouped(comparison, "instance", "algorithm")[(T5_INSTANCE, "ga")]
    ga = front_of(T5_INSTANCE, "ga", median_run(ga_rows)["run"])
    top = max(e.risk for _, e in exact)
    rows = []
    for fraction in T5_FRACTIONS:
        limit = math.floor(fraction * top)
        chosen = (best_within_risk(ga, limit), best_within_risk(exact, limit))
        same = "sim" if pair(chosen[0]) == pair(chosen[1]) else "não"
        rows.append((f"{limit} ({num(fraction * 100, 0)} %)", *map(pair, chosen), same))
    header = ("Limite L", "Plano no GA (S, R)", "Plano exato (S, R)", "Iguais?")
    return header, rows


def q29_check(comparison) -> str:
    """Gatilho do elitismo (Q29): o GA supera a busca aleatória em n = 15 e 20?

    ``n = 10`` fica de fora porque é o caso de controle (Q31).
    """
    groups = grouped(comparison, "instance", "algorithm")
    lines = []
    for size, index in all_instances():
        if size not in (15, 20):
            continue
        name = instance_name(size, index)
        ga = statistics.mean(column(groups[(name, "ga")], "hit_rate"))
        rand = statistics.mean(column(groups[(name, "random")], "hit_rate"))
        verdict = "supera" if ga > rand else "NÃO supera"
        rates = f"GA {num(ga * 100, 1)} %, busca {num(rand * 100, 1)} %"
        lines.append(f"- {name}: {rates}: {verdict}")
    triggered = any("NÃO" in line for line in lines)
    status = (
        "disparado: rodar a variante com elitismo" if triggered else "não disparado"
    )
    return "\n".join([f"Gatilho da Q29: **{status}**.", "", *lines])


def scatter_front(ax, front: list, kind: str) -> None:
    """Desenha uma fronteira: risco no eixo x, satisfação no eixo y."""
    style = STYLE[kind]
    risks = [e.risk for _, e in front]
    sats = [e.satisfaction for _, e in front]
    if style["marker"] == "o":  # círculo vazado: os outros pontos aparecem dentro
        colors = {"facecolors": "none", "edgecolors": style["color"], "s": 36}
    else:
        colors = {"c": style["color"], "s": 30}
    ax.scatter(
        risks,
        sats,
        marker=style["marker"],
        linewidths=1.4,
        label=style["label"],
        **colors,
    )


def save(fig, name: str) -> None:
    """Grava o PNG em ``results/figures/`` (Q65) e fecha a figura."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES_DIR / name, dpi=160, facecolor=SURFACE, bbox_inches="tight")


def fronts_figure(comparison, sizes, kinds, name: str) -> None:
    """G1 e G2: a instância ``i0`` de cada tamanho, fronteiras sobrepostas (Q59)."""
    groups = grouped(comparison, "instance", "algorithm")
    fig = Figure(figsize=(4.2 * len(sizes), 3.8), facecolor=SURFACE)
    axes = fig.subplots(1, len(sizes))
    for ax, size in zip(axes, sizes, strict=True):
        instance = instance_name(size, 0)
        reference = groups[(instance, "ga")][0]["reference"]
        scatter_front(
            ax,
            front_of(instance, "exact" if reference == "exact" else "best"),
            reference,
        )
        for kind in kinds:
            scatter_front(
                ax,
                front_of(instance, kind, median_run(groups[(instance, kind)])["run"]),
                kind,
            )
        styled_axes(ax, f"{instance} (n = {size})")
        ax.set_xlabel("Risco total R", color=MUTED)
    axes[0].set_ylabel("Satisfação total S", color=MUTED)
    axes[-1].legend(frameon=False, fontsize=8, loc="lower right")
    save(fig, name)


def g3_times(runs, exact_times) -> None:
    """G3: tempo médio por execução em função de ``n``, em escala log (P4)."""
    ga = grouped([r for r in runs if r["algorithm"] == "ga"], "n")
    brute = grouped(exact_times, "n")
    fig = Figure(figsize=(5.6, 3.8), facecolor=SURFACE)
    ax = fig.subplots()
    for kind, groups in (("ga", ga), ("exact", brute)):
        sizes = sorted(int(n) for (n,) in groups)
        means = [statistics.mean(column(groups[(str(n),)], "seconds")) for n in sizes]
        label = "GA" if kind == "ga" else "Força bruta"
        style = STYLE[kind]
        ax.plot(
            sizes,
            means,
            color=style["color"],
            marker=style["marker"],
            linewidth=2,
            label=label,
        )
    ax.set_yscale("log")
    styled_axes(ax, "Tempo médio por execução")
    ax.set_xlabel("Requisitos n", color=MUTED)
    ax.set_ylabel("Segundos (escala log)", color=MUTED)
    ax.legend(frameon=False, fontsize=9)
    save(fig, "G3_tempo.png")


def g4_hit_rates(comparison) -> None:
    """G4: taxa de acerto das 10 execuções por tamanho, GA ao lado da busca (P2, P3)."""
    groups = grouped(comparison, "n", "algorithm")
    sizes = sorted({int(n) for n, _ in groups})
    fig = Figure(figsize=(7.2, 3.8), facecolor=SURFACE)
    ax = fig.subplots()
    for offset, kind in ((-0.18, "ga"), (0.18, "random")):
        data = [
            [100 * v for v in column(groups[(str(n), kind)], "hit_rate")] for n in sizes
        ]
        color = STYLE[kind]["color"]
        ax.boxplot(
            data,
            positions=[i + offset for i in range(len(sizes))],
            widths=0.3,
            patch_artist=True,
            boxprops={"facecolor": "none", "edgecolor": color, "linewidth": 1.6},
            medianprops={"color": color, "linewidth": 2},
            whiskerprops={"color": color},
            capprops={"color": color},
            flierprops={"markeredgecolor": color, "marker": STYLE[kind]["marker"]},
        )
        ax.plot(
            [],
            [],
            color=color,
            marker=STYLE[kind]["marker"],
            label="GA" if kind == "ga" else "Busca aleatória",
        )
    ax.set_xticks(range(len(sizes)), [str(n) for n in sizes])
    styled_axes(ax, "Taxa de acerto das execuções (%)")
    ax.set_xlabel("Requisitos n", color=MUTED)
    ax.set_ylabel("Taxa de acerto (%)", color=MUTED)
    ax.legend(frameon=False, fontsize=9)
    save(fig, "G4_acerto.png")


def tables(comparison, runs, exact_times) -> list[tuple[str, str, TableData]]:
    """T1 a T5, cada uma com o número, o título e os dados."""
    return [
        ("T1", "Instâncias", t1_instances()),
        (
            "T2",
            "Instâncias pequenas: GA contra a fronteira exata",
            t2_small(comparison, runs, exact_times),
        ),
        (
            "T3",
            "Instâncias grandes: GA contra a melhor fronteira conhecida",
            t3_large(comparison, runs),
        ),
        ("T4", "GA e busca aleatória", t4_baseline(comparison)),
        ("T5", f"Escolha do gerente em {T5_INSTANCE}", t5_choice(comparison)),
    ]


def report_text(all_tables, elitism: str) -> str:
    """O conteúdo de ``tabelas.md``: ambiente, T1 a T5 e o gatilho da Q29."""
    sections = [
        "# Tabelas dos experimentos",
        f"Gerado por `experiments/make_report.py`. Processador: {processor()}. "
        f"Python {platform.python_version()} (Q27).",
    ]
    sections += [
        f"## {key}. {title}\n\n{table(*data)}" for key, title, data in all_tables
    ]
    sections.append("## Gatilho do elitismo\n\n" + elitism)
    return "\n\n".join(sections) + "\n"


def report_json(all_tables, elitism: str) -> str:
    """O conteúdo de ``tabelas.json``, lido pela tela Resultados da interface (Q40)."""
    data = {
        "environment": {
            "processor": processor(),
            "python": platform.python_version(),
        },
        "tables": [
            {"id": key, "title": title, "header": list(header), "rows": rows}
            for key, title, (header, rows) in all_tables
        ],
        "elitism": elitism,
    }
    return json.dumps(data, ensure_ascii=False, indent=2, default=str) + "\n"


def main() -> None:
    """Gera as tabelas (com LF, Q86) e os gráficos de todas as instâncias."""
    comparison = read_rows(RESULTS_DIR / "comparison.csv")
    runs = read_rows(RESULTS_DIR / "runs.csv")
    exact_times = read_rows(RESULTS_DIR / "exact_times.csv")
    all_tables = tables(comparison, runs, exact_times)
    elitism = q29_check(comparison)
    for name, text in (
        ("tabelas.md", report_text(all_tables, elitism)),
        ("tabelas.json", report_json(all_tables, elitism)),
    ):
        (RESULTS_DIR / name).write_text(text, encoding="utf-8", newline="\n")
    fronts_figure(comparison, SIZES_WITH_EXACT, ("ga",), "G1_fronteiras_pequenas.png")
    fronts_figure(
        comparison, SIZES_WITHOUT_EXACT, ("ga", "random"), "G2_fronteiras_grandes.png"
    )
    g3_times(runs, exact_times)
    g4_hit_rates(comparison)


if __name__ == "__main__":
    main()
