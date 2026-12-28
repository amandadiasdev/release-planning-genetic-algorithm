"""Testes dos critérios de parada, com ``GAState`` montado à mão (Q70)."""

from fractions import Fraction

from knapsack_ga.ga import (
    GAState,
    MaxEvaluations,
    MaxGenerations,
    SatisfactionGap,
    Stagnation,
    first_reached,
)


def state(generation: int, last_change: int = 0) -> GAState:
    """O estado do laço com população 10 depois de ``generation`` gerações."""
    return GAState(
        generation=generation,
        evaluations=10 * (generation + 1),
        population_size=10,
        last_change_generation=last_change,
        best_satisfaction=0,
    )


def test_max_generations_stops_at_the_limit():
    """Com limite 5, segue depois da geração 4 e para depois da 5 (Q19, Q70)."""
    criterion = MaxGenerations(5)
    assert [criterion.should_stop(state(g)) for g in (4, 5)] == [False, True]


def test_max_evaluations_stops_before_passing_the_budget():
    """Com 55 de orçamento, 50 avaliados param: mais 10 passariam (Q70)."""
    criterion = MaxEvaluations(55)
    assert [criterion.should_stop(state(g)) for g in (3, 4)] == [False, True]


def test_stagnation_stops_after_the_window():
    """Com janela 3 e mudança na geração 2, segue na 4 e para na 5 (Q70)."""
    criterion = Stagnation(3)
    stops = [criterion.should_stop(state(g, last_change=2)) for g in (4, 5)]
    assert stops == [False, True]


def test_satisfaction_gap_stops_at_the_configured_fraction():
    """A lacuna de satisfação para no limiar do limite superior (Q76)."""
    criterion = SatisfactionGap(0.25, Fraction(8))
    states = [GAState(0, 0, 1, 0, satisfaction) for satisfaction in (5, 6)]
    assert [criterion.should_stop(state) for state in states] == [False, True]


def test_first_reached_respects_order():
    """Quando dois critérios mandam parar juntos, vale o primeiro da lista (Q70)."""
    both = state(5, last_change=0)
    orders = ([MaxGenerations(5), Stagnation(1)], [Stagnation(1), MaxGenerations(5)])
    assert [first_reached(c, both) for c in orders] == ["generations", "stagnation"]
