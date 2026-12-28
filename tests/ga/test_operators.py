"""Testes das peças do GA (Q8 a Q12, Q18, Q67, Q68 e Q69)."""

import random

import pytest

from knapsack_ga.ga import (
    BitFlipMutation,
    GAConfig,
    OnePointCrossover,
    RandomInitializer,
    RandomRepair,
    TournamentSelection,
)
from knapsack_ga.problem import Instance, Requirement


def test_initial_population_has_requested_size(small_instance):
    """Pedir 20 planos devolve 20 planos (Q18)."""
    population = RandomInitializer().create(small_instance, 20, random.Random(1))
    assert len(population) == 20


def test_initial_population_contains_only_valid_plans(small_instance):
    """Todo plano inicial passa pelo reparo e cabe em ``C`` (passo 1 do laço)."""
    population = RandomInitializer().create(small_instance, 50, random.Random(2))
    assert all(small_instance.is_valid(plan) for plan in population)


def test_initial_population_spreads_over_densities():
    """Com ``p`` sorteado por plano, há planos quase vazios e quase cheios (Q18).

    Com 10 requisitos de 1 h e ``C = 9``, quase todo plano cabe. Com chance
    fixa de 50 %, só cerca de 5 % dos planos teriam até 2 requisitos; com ``p``
    sorteado, são perto de 27 %. O mesmo vale para 8 ou mais requisitos.
    """
    loose = Instance(tuple(Requirement(1, 1, 1) for _ in range(10)), capacity=9)
    population = RandomInitializer().create(loose, 400, random.Random(3))
    counts = [sum(p) for p in population]
    assert sum(c <= 2 for c in counts) > 0.15 * len(counts)
    assert sum(c >= 8 for c in counts) > 0.15 * len(counts)


def test_tournament_prefers_fewer_dominators():
    """Entre um plano com 0 dominadores e outro com 2, vence o de 0 (Q8)."""
    population = [(0, 1), (1, 0)]
    rng = random.Random(4)
    selection = TournamentSelection()
    assert {selection.select(population, [2, 0], rng) for _ in range(30)} == {(1, 0)}


def test_tournament_breaks_ties_at_random():
    """Com contagens iguais, os dois planos vencem em sorteios diferentes (Q8)."""
    population = [(0, 1), (1, 0)]
    rng = random.Random(5)
    selection = TournamentSelection()
    winners = {selection.select(population, [1, 1], rng) for _ in range(30)}
    assert winners == {(0, 1), (1, 0)}


def test_crossover_children_combine_prefix_and_suffix():
    """Cada filho começa como um pai e termina como o outro (Q10)."""
    a, b = (1,) * 8, (0,) * 8
    child_a, child_b = OnePointCrossover().cross(a, b, random.Random(6))
    cut = child_a.index(0)
    assert 1 <= cut <= 7
    assert child_a == a[:cut] + b[cut:]
    assert child_b == b[:cut] + a[cut:]


def test_crossover_happens_in_every_pair():
    """Não existe taxa de cruzamento: todo par de pais passa pelo corte."""
    a, b = (1,) * 8, (0,) * 8
    rng = random.Random(7)
    crossover = OnePointCrossover()
    for _ in range(50):
        child_a, _ = crossover.cross(a, b, rng)
        assert child_a not in (a, b)


def test_mutate_flips_exactly_one_bit_when_it_happens():
    """Com chance 1, o plano volta com um único bit invertido (Q11)."""
    plan = (0, 1, 0, 1, 1)
    mutated = BitFlipMutation(1.0).mutate(plan, random.Random(8))
    assert sum(x != y for x, y in zip(plan, mutated, strict=True)) == 1


def test_mutate_with_zero_chance_keeps_the_plan():
    """Com chance 0, o plano volta igual (Q11)."""
    plan = (0, 1, 0, 1, 1)
    assert BitFlipMutation(0.0).mutate(plan, random.Random(9)) == plan


@pytest.mark.parametrize("rate", [1.5, -0.1])
def test_mutation_rejects_rate_outside_zero_to_one(rate):
    """A chance de mutação vai de 0 a 1, como em ``GAConfig`` (Q11, Q53)."""
    with pytest.raises(ValueError, match="a chance de mutação vai de 0 a 1"):
        BitFlipMutation(rate)


def test_repair_only_removes_requirements(small_instance):
    """Nenhum bit 0 vira 1: o reparo só tira requisitos (Q12)."""
    repair = RandomRepair()
    for seed in range(20):
        repaired = repair.repair(small_instance, (1, 1, 1), random.Random(seed))
        assert all(r <= o for r, o in zip(repaired, (1, 1, 1), strict=True))


def test_repair_result_fits_capacity(small_instance):
    """``111`` (8 h) volta com no máximo 5 h (Q9)."""
    repair = RandomRepair()
    for seed in range(20):
        repaired = repair.repair(small_instance, (1, 1, 1), random.Random(seed))
        assert small_instance.is_valid(repaired)


def test_repair_keeps_valid_plan_unchanged(small_instance):
    """``101`` já cabe e volta igual (Q9)."""
    repaired = RandomRepair().repair(small_instance, (1, 0, 1), random.Random(10))
    assert repaired == (1, 0, 1)


def test_operators_repeat_with_the_same_seed(small_instance):
    """A mesma semente produz os mesmos sorteios (CLAUDE.md)."""

    def draw(seed: int):
        rng = random.Random(seed)
        population = RandomInitializer().create(small_instance, 10, rng)
        children = OnePointCrossover().cross(population[0], population[1], rng)
        return population, children, BitFlipMutation(0.5).mutate(children[0], rng)

    assert draw(11) == draw(11)


def test_crossover_rate_zero_returns_parents():
    """Com taxa 0, nenhum par é cruzado: os filhos são os pais (Q68)."""
    a, b = (1,) * 8, (0,) * 8
    assert OnePointCrossover(0.0).cross(a, b, random.Random(7)) == (a, b)


def test_crossover_rate_one_cuts_like_before():
    """Com taxa 1, o corte é o de ``rng.randint(1, n - 1)``, sem sorteio novo (Q68)."""
    a, b = (1,) * 8, (0,) * 8
    cut = random.Random(7).randint(1, len(a) - 1)
    children = OnePointCrossover(1.0).cross(a, b, random.Random(7))
    assert children == (a[:cut] + b[cut:], b[:cut] + a[cut:])


def test_crossover_rate_frequency():
    """Com taxa 0,3, cerca de 30 % dos pares são cruzados (Q68).

    Com pais complementares, todo corte muda os filhos, então cada cruzamento
    aparece na saída.
    """
    a, b = (0,) * 10, (1,) * 10
    crossover, rng = OnePointCrossover(0.3), random.Random(12)
    crossed = sum(crossover.cross(a, b, rng) != (a, b) for _ in range(2000))
    assert 0.25 <= crossed / 2000 <= 0.35


def test_tournament_of_whole_population_picks_fewest_dominators():
    """Com o torneio do tamanho da população, vence o único mínimo (Q69)."""
    population = [(0, 0), (0, 1), (1, 0), (1, 1)]
    selection = TournamentSelection(size=len(population))
    winner = selection.select(population, [3, 1, 0, 2], random.Random(13))
    assert winner == (1, 0)


@pytest.mark.parametrize(
    "make",
    [lambda: TournamentSelection(1), lambda: GAConfig(tournament_size=101)],
    ids=["size_1", "maior_que_a_populacao"],
)
def test_tournament_rejects_invalid_size(make):
    """O torneio vai de 2 planos até a população inteira (Q69)."""
    with pytest.raises(ValueError):
        make()
