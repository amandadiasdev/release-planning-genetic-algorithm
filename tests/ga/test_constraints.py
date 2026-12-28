"""Testes do reparo e da penalidade de planos inviáveis (Q71)."""

import random

import pytest

from knapsack_ga.ga import PenaltyHandler


def test_penalty_lowers_satisfaction(small_instance):
    """Com excesso 3 e λ = 2, satisfação 12 cai para 6 (Q71)."""
    evaluation = PenaltyHandler(2).selection_evaluation(small_instance, (1, 1, 1))
    assert evaluation.satisfaction == 6


def test_penalty_raises_risk(small_instance):
    """Com excesso 3 e λ = 2, risco 10 sobe para 16 (Q71)."""
    evaluation = PenaltyHandler(2).selection_evaluation(small_instance, (1, 1, 1))
    assert evaluation.risk == 16


def test_penalty_keeps_valid_plan(small_instance):
    """Plano que cabe não recebe nenhuma penalidade (Q71)."""
    plan = (1, 0, 0)
    assert PenaltyHandler(2).selection_evaluation(
        small_instance, plan
    ) == small_instance.evaluate(plan)


def test_penalty_fix_keeps_plan_and_draws_nothing(small_instance):
    """A penalidade preserva o plano e não consome o gerador aleatório (Q71)."""
    rng = random.Random(7)
    state = rng.getstate()
    assert PenaltyHandler(2).fix(small_instance, (1, 1, 1), rng) == (1, 1, 1)
    assert rng.getstate() == state


@pytest.mark.parametrize("weight", [0, -1, float("inf"), float("nan")])
def test_penalty_weight_must_be_positive(weight):
    """Peso nulo, negativo, infinito ou ``nan`` não representa penalidade (Q71)."""
    with pytest.raises(ValueError):
        PenaltyHandler(weight)
