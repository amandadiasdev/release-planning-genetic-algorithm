"""Testes do gabarito por força bruta (Q13)."""

import pytest

from knapsack_ga.problem import Instance, Requirement
from knapsack_ga.references import MAX_SIZE, exact_front


def test_exact_front_matches_hand_computed_front(small_instance):
    """A força bruta acha os 4 planos da fronteira da instância pequena."""
    front = exact_front(small_instance)
    assert [(p, (e.satisfaction, e.risk)) for p, e in front] == [
        ((0, 0, 0), (0, 0)),
        ((1, 0, 0), (3, 2)),
        ((0, 0, 1), (5, 3)),
        ((1, 0, 1), (8, 5)),
    ]


def test_exact_front_has_one_plan_per_objective_pair():
    """Como o arquivo, o gabarito guarda um plano por ``(S, R)`` (Q22).

    R1 e R2 são iguais, então ``10`` e ``01`` dão o mesmo par; fica o primeiro
    na ordem binária, ``01``.
    """
    twins = Instance(
        (Requirement(2, 4, 3), Requirement(2, 4, 3), Requirement(3, 1, 1)),
        capacity=3,
    )
    front = exact_front(twins)
    pairs = [(e.satisfaction, e.risk) for _, e in front]
    assert len(pairs) == len(set(pairs))
    assert ((0, 1, 0), (4, 3)) in [(p, (e.satisfaction, e.risk)) for p, e in front]


def test_exact_front_rejects_instances_above_max_size():
    """Uma instância com 21 requisitos é recusada (Q13)."""
    requirements = tuple(Requirement(1, 1, 1) for _ in range(MAX_SIZE + 1))
    with pytest.raises(ValueError):
        exact_front(Instance(requirements, capacity=MAX_SIZE))


def test_exact_front_with_strong_rule_keeps_the_plan_tied_in_one_objective(
    slides_instance,
):
    """Pela forte, A ``100`` (6, 5) fica: B+C (6, 3) só empata na satisfação (Q60)."""
    weak = [(e.satisfaction, e.risk) for _, e in exact_front(slides_instance)]
    strong = [
        (e.satisfaction, e.risk) for _, e in exact_front(slides_instance, "strong")
    ]
    assert weak == [(0, 0), (2, 1), (4, 2), (6, 3), (8, 6)]
    assert strong == [(0, 0), (2, 1), (4, 2), (6, 3), (6, 5), (8, 6)]
