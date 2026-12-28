"""Escolha por limite de risco e planos suportados pelos pesos. Ver Q33 e Q82."""

from collections.abc import Sequence

from knapsack_ga.problem import Evaluation, Plan


def best_within_risk(
    front: Sequence[tuple[Plan, Evaluation]], max_risk: int
) -> tuple[Plan, Evaluation] | None:
    """Escolhe o plano da fronteira que o gerente pediu pelo limite de risco (Q33).

    A fronteira não tem um único melhor plano. O gerente diz quanto risco aceita,
    e a função devolve o plano de maior satisfação com ``R <= max_risk``. Na
    fronteira da regra fraca não há dois planos com a mesma satisfação (o de
    menor risco dominaria o outro), então a resposta é única. Na da regra
    forte (Q60) pode haver empate; vale o primeiro de ``front``, que em
    ``plans`` é o de menor risco. O método está explicado em
    ``dev-docs/[07] Escolha do melhor plano.md``.

    Args:
        front: Os planos não dominados com as avaliações, como em
            ``Archive.plans``.
        max_risk: O limite de risco ``L`` aceito pelo gerente.

    Returns:
        O par (plano, avaliação) escolhido, ou ``None`` quando nenhum plano
        cabe no limite.
    """
    fits = [entry for entry in front if entry[1].risk <= max_risk]
    return max(fits, key=lambda entry: entry[1].satisfaction, default=None)


def lower_hull_mask(points: Sequence[tuple[float, float]]) -> list[bool]:
    """Marca os vértices da cadeia convexa inferior de Andrew. Ver Q82.

    Args:
        points: Pares (x, y), ambos a minimizar, na ordem desejada da saída.

    Returns:
        Máscara na ordem original. Pontos colineares internos são descartados;
        coordenadas repetidas recebem a mesma marca geométrica.
    """
    hull = []
    for point in sorted(set(points)):
        while len(hull) >= 2 and _cross(hull[-2], hull[-1], point) <= 0:
            hull.pop()
        hull.append(point)
    vertices = set(hull)
    return [point in vertices for point in points]


def _cross(origin: tuple, first: tuple, second: tuple):
    """Produto vetorial com inteiros exatos quando a entrada é inteira. Ver Q82."""
    return (first[0] - origin[0]) * (second[1] - origin[1]) - (first[1] - origin[1]) * (
        second[0] - origin[0]
    )


def supported_plans(front: Sequence[tuple[Plan, Evaluation]]) -> list[bool]:
    """Marca os planos da fronteira que algum peso escolhe sozinho. Ver Q82.

    Args:
        front: Fronteira de Pareto com um plano por par (S, R), como Archive.plans.

    Returns:
        Máscara do fecho inferior dos pontos (-S, R), na ordem da fronteira.
        Um plano colinear interno só empata e não conta como suportado.
    """
    return lower_hull_mask([(-e.satisfaction, e.risk) for _, e in front])
