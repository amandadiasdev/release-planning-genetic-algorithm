"""Mede a distância de cada execução até a fronteira de referência (Q23, Q24).

Para ``n = 10, 15, 20`` a referência é a fronteira exata da força bruta (Q13),
gravada por ``run_experiments.py`` em ``results/fronts/<instância>_exact.csv``
(Q57, Q65). Para ``n = 50, 100, 200`` a referência é a melhor fronteira
conhecida: os não dominados da união de todas as execuções da instância (Q24),
gravada em ``results/fronts/<instância>_best.csv``. Este script lê as fronteiras
do GA e da busca aleatória em ``results/fronts/`` e conta, por execução,
quantos pontos da referência foram achados, quantos foram perdidos e quantos
planos são dominados por um ponto da referência; a taxa de acerto é achados ÷
tamanho da referência. Pela Q29, o elitismo só seria testado se o GA não superasse a
busca aleatória.

Uso: ``python experiments/compare_with_exact.py``, depois dos experimentos.
"""

from collections import defaultdict
from collections.abc import Sequence

from knapsack_ga.experiment import compare
from knapsack_ga.pareto import Archive
from knapsack_ga.problem import Evaluation, Plan
from results_io import read_front, read_rows, write_front, write_rows
from settings import FRONTS_DIR, RESULTS_DIR

Front = Sequence[tuple[Plan, Evaluation]]

COMPARISON_HEADER = (
    "instance",
    "n",
    "algorithm",
    "run",
    "reference",
    "reference_size",
    "found",
    "missed",
    "dominated",
    "hit_rate",
)


def run_front(row: dict[str, str]) -> list[tuple[Plan, Evaluation]]:
    """Lê a fronteira gravada para uma linha de ``runs.csv``."""
    name = f"{row['instance']}_{row['algorithm']}_run{row['run']}.csv"
    return read_front(FRONTS_DIR / name)


def reference_for(instance: str, rows: list[dict[str, str]]) -> tuple[str, Front]:
    """A fronteira exata, se existir; senão, a melhor conhecida (Q23, Q24)."""
    exact = FRONTS_DIR / f"{instance}_exact.csv"
    if exact.exists():
        return "exact", read_front(exact)
    union = Archive()
    for row in rows:
        union.update(run_front(row))
    write_front(FRONTS_DIR / f"{instance}_best.csv", union.plans)
    return "best_known", union.plans


def main() -> None:
    """Grava ``results/comparison.csv`` com uma linha por execução."""
    by_instance = defaultdict(list)
    for row in read_rows(RESULTS_DIR / "runs.csv"):
        by_instance[row["instance"]].append(row)
    lines = []
    for instance, rows in by_instance.items():
        kind, reference = reference_for(instance, rows)
        for row in rows:
            counts = compare(reference, run_front(row))
            rate = counts["found"] / len(reference)
            lines.append(
                (instance, row["n"], row["algorithm"], row["run"], kind)
                + (len(reference), counts["found"], counts["missed"])
                + (counts["dominated"], rate)
            )
    write_rows(RESULTS_DIR / "comparison.csv", COMPARISON_HEADER, lines)


if __name__ == "__main__":
    main()
