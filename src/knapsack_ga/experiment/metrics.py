"""Comparação de fronteiras e resumos estatísticos, sem executar o GA. Ver Q23 e Q77."""

from collections.abc import Sequence

from knapsack_ga.pareto import dominates
from knapsack_ga.problem import Evaluation, Plan

Front = Sequence[tuple[Plan, Evaluation]]


def compare(reference: Front, found: Front) -> dict[str, int]:
    """Compara o arquivo de uma execução com a referência pelos pares ``(S, R)``.

    Args:
        reference: A fronteira exata (Q23) ou a melhor conhecida (Q24).
        found: O arquivo de uma execução do GA ou da busca aleatória.

    Returns:
        ``found``, ``missed`` e ``dominated``.
    """
    reference_pairs = {(e.satisfaction, e.risk) for _, e in reference}
    found_pairs = {(e.satisfaction, e.risk) for _, e in found}
    hits = len(reference_pairs & found_pairs)
    dominated = sum(any(dominates(r, e) for _, r in reference) for _, e in found)
    return {
        "found": hits,
        "missed": len(reference_pairs) - hits,
        "dominated": dominated,
    }
