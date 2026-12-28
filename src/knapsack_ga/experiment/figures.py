"""Estilo da entrega e figuras dos derivados, sem executar o GA. Ver Q58 e Q77."""

import statistics
from collections import defaultdict
from pathlib import Path

from matplotlib.figure import Figure

# A mesma cor para a mesma entidade em todos os gráficos; o marcador também
# muda, então a cor nunca é a única pista.
STYLE = {
    "exact": {"color": "#2a78d6", "marker": "o", "label": "Fronteira exata"},
    "best_known": {"color": "#2a78d6", "marker": "o", "label": "Melhor conhecida"},
    "ga": {"color": "#eb6834", "marker": "x", "label": "GA (execução mediana)"},
    "random": {"color": "#1baf7a", "marker": "^", "label": "Busca aleatória (mediana)"},
}
SURFACE, INK, MUTED = "#fcfcfb", "#0b0b0b", "#52514e"


def styled_axes(ax, title: str) -> None:
    """Eixos discretos: grade clara, texto em tinta neutra."""
    ax.set_facecolor(SURFACE)
    ax.set_title(title, color=INK, fontsize=11)
    ax.grid(color="#e4e3df", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(colors=MUTED, labelsize=9)
    for spine in ax.spines.values():
        spine.set_color("#c9c8c2")


def _group(rows: list, keys: tuple) -> dict:
    """Agrupa as medidas que pertencem à mesma série visual. Ver Q77."""
    result = defaultdict(list)
    for row in rows:
        result[tuple(str(row[key]) for key in keys)].append(row)
    return result


def _save_analysis(figure: Figure, path: Path) -> Path:
    """Grava uma figura derivada com o mesmo estilo da entrega. Ver Q77."""
    figure.savefig(path, dpi=160, facecolor=SURFACE, bbox_inches="tight")
    figure.clear()
    return path


def _parameter_value(row: dict, parameter: str) -> str:
    """O valor do parâmetro numa linha, ou ``desligado``. Ver Q77 e Q78.

    O orçamento por requisito não tem coluna em ``runs.csv``: a coluna
    ``max_evaluations`` traz o orçamento já calculado para a instância, e a
    regra fica só no rótulo, como ``evaluations_per_requirement=1000``.
    """
    if parameter in row:
        return str(row[parameter]) or "desligado"
    _, _, value = row["setting"].partition("=")
    return value or "desligado"


def _parameter_labels(rows: list, parameter: str) -> dict:
    """Relaciona rótulos de configuração e valores, incluindo a base. Ver Q77."""
    labels = {}
    for row in rows:
        if row["algorithm"] == "ga":
            labels[row["setting"]] = _parameter_value(row, parameter)
    return labels


def _sensitivity(rows: list, parameter: str, folder: Path) -> Path:
    """Pontos individuais e medianas, com painel por conjunto e tamanho. Ver Q77."""
    selected = [
        row
        for row in rows
        if row["setting"] == "padrão" or row["setting"].startswith(parameter + "=")
    ]
    groups = _group(selected, ("set", "n"))
    columns = min(3, len(groups))
    height = (len(groups) + columns - 1) // columns
    fig = Figure(figsize=(4.2 * columns, 3.8 * height), facecolor=SURFACE)
    axes = list(fig.subplots(height, columns, squeeze=False).flat)
    for ax, (key, group) in zip(
        axes,
        sorted(groups.items(), key=lambda item: (item[0][0], int(item[0][1]))),
        strict=False,
    ):
        _sensitivity_panel(ax, group, parameter, f"{key[0]} · n={key[1]}")
    for ax in axes[len(groups) :]:
        ax.set_visible(False)
    fig.suptitle(f"Sensibilidade: {parameter}", color=INK)
    fig.tight_layout()
    return _save_analysis(fig, folder / f"sensibilidade_{parameter}.png")


def _sensitivity_panel(ax, rows: list, parameter: str, title: str) -> None:
    """Separa tamanhos sem misturar suas medianas na mesma curva. Ver Q77."""
    labels = _parameter_labels(rows, parameter)
    values = list(dict.fromkeys(labels.values()))
    positions = _positions(values)
    for key, group in sorted(_group(rows, ("set", "n", "algorithm")).items()):
        _sensitivity_series(ax, group, key, labels, positions)
    styled_axes(ax, title)
    ax.set_xticks([positions[value] for value in values], values)
    ax.set_xlabel(parameter, color=MUTED)
    ax.set_ylabel("Taxa de acerto exata", color=MUTED)
    ax.set_ylim(-0.03, 1.03)
    ax.legend(frameon=False, fontsize=7)


def _sensitivity_series(
    ax, rows: list, key: tuple, labels: dict, positions: dict
) -> None:
    """Desenha uma série; pontos são execuções e a linha é a mediana. Ver Q77."""
    style = STYLE[key[2]]
    points = defaultdict(list)
    for row in rows:
        points[positions[labels[row["setting"]]]].append(float(row["exact_hit_rate"]))
    for x, values in sorted(points.items()):
        ax.scatter([x] * len(values), values, s=15, color=style["color"], alpha=0.4)
    xs = sorted(points)
    medians = [statistics.median(points[x]) for x in xs]
    ax.plot(
        xs,
        medians,
        marker=style["marker"],
        color=style["color"],
        label=f"{key[0]} · n={key[1]} · {key[2]} (mediana)",
    )


def _scenarios(rows: list, folder: Path) -> Path:
    """Barras de média por conjunto/algoritmo, separadas por tamanho. Ver Q77."""
    sizes = sorted({int(row["n"]) for row in rows})
    sets = list(dict.fromkeys(row["set"] for row in rows))
    algorithms = list(dict.fromkeys(row["algorithm"] for row in rows))
    fig = Figure(figsize=(max(5, 4 * len(sizes)), 4), facecolor=SURFACE)
    axes = fig.subplots(1, len(sizes), squeeze=False)[0]
    for ax, size in zip(axes, sizes, strict=True):
        selected = [row for row in rows if int(row["n"]) == size]
        _scenario_bars(ax, selected, sets, algorithms)
        styled_axes(ax, f"Cenários · n={size} (média ± desvio)")
        # Nomes longos, como "horas30-grandes", se sobrepõem na horizontal.
        ax.set_xticks(range(len(sets)), sets, rotation=30, ha="right")
        ax.set_ylabel("Taxa de acerto exata", color=MUTED)
        ax.legend(frameon=False, fontsize=8)
    return _save_analysis(fig, folder / "cenarios.png")


def _scenario_bars(ax, rows: list, sets: list, algorithms: list) -> None:
    """Agrupa barras de cada conjunto, com desvio amostral. Ver Q26 e Q77."""
    groups = _group(rows, ("set", "algorithm"))
    width = 0.8 / len(algorithms)
    for index, algorithm in enumerate(algorithms):
        offset = (index - (len(algorithms) - 1) / 2) * width
        xs, means, deviations = _bar_values(groups, sets, algorithm, offset)
        ax.bar(
            xs,
            means,
            width=width,
            yerr=deviations,
            capsize=3,
            color=STYLE[algorithm]["color"],
            label=algorithm,
        )


def _bar_values(groups: dict, sets: list, algorithm: str, offset: float) -> tuple:
    """Prepara os valores de um algoritmo sem inventar grupos ausentes. Ver Q77."""
    xs, means, deviations = [], [], []
    for position, name in enumerate(sets):
        values = [float(row["exact_hit_rate"]) for row in groups[(name, algorithm)]]
        if values:
            xs.append(position + offset)
            means.append(statistics.mean(values))
            deviations.append(statistics.stdev(values) if len(values) > 1 else 0)
    return xs, means, deviations


def analysis_figures(rows: list, config: dict, folder: Path) -> list[Path]:
    """Escolhe figuras de sensibilidade ou de cenários. Ver Q77."""
    folder.mkdir(parents=True, exist_ok=True)
    variations = config.get("variations", {})
    if variations:
        return [_sensitivity(rows, parameter, folder) for parameter in variations]
    if len({row["set"] for row in rows}) > 1:
        return [_scenarios(rows, folder)]
    return []


def _positions(values: list) -> dict:
    """Mantém distâncias numéricas; valores nominais usam categorias. Ver Q77."""
    try:
        return {value: float(value) for value in values}
    except ValueError:
        return {value: index for index, value in enumerate(values)}
