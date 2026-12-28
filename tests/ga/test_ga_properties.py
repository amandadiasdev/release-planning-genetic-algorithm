"""Propriedades do GA em várias instâncias e configurações (Q67 a Q71, Q76).

As instâncias vão de 2 a 12 requisitos, e cada configuração muda um único
campo de uma base pequena. Cada teste confere uma propriedade nos 240 pares
(instância, configuração), e o GA roda uma vez por par, com semente 0.
"""

import random
from dataclasses import replace
from functools import cache

import pytest

from knapsack_ga.ga import (
    GAConfig,
    GAResult,
    GeneticAlgorithm,
    MaxEvaluations,
    MaxGenerations,
    SatisfactionGap,
    Stagnation,
)
from knapsack_ga.instances import InstanceGenerator
from knapsack_ga.pareto import RULES, dominates
from knapsack_ga.problem import Instance
from knapsack_ga.references import check_front, exact_front

# 5 tamanhos × 4 sementes do gerador: 20 instâncias, da menor para a maior.
SIZES = (2, 3, 5, 8, 12)
SEEDS = range(4)
BASE = GAConfig(population_size=8, generations=8)
CONFIGS = {
    "base": BASE,
    "sem_mutacao": replace(BASE, mutation_chance=0.0),
    "mutacao_sempre": replace(BASE, mutation_chance=1.0),
    "sem_cruzamento": replace(BASE, crossover_rate=0.0),
    "cruzamento_metade": replace(BASE, crossover_rate=0.5),
    "torneio_3": replace(BASE, tournament_size=3),
    "torneio_8": replace(BASE, tournament_size=8),
    "orcamento_40": replace(BASE, max_evaluations=40),
    "estagnacao_2": replace(BASE, stagnation=2),
    "perto_do_limite": replace(BASE, bound_gap=0.05),
    "dominancia_forte": replace(BASE, dominance="strong"),
    "penalidade_1": replace(BASE, penalty=1.0),
    "orcamento_por_requisito": replace(BASE, evaluations_per_requirement=5),
}
INSTANCES = [(size, seed) for size in SIZES for seed in SEEDS]
PAIRS = [(size, seed, name) for size, seed in INSTANCES for name in CONFIGS]
PAIR_IDS = [f"n{size}-s{seed}-{name}" for size, seed, name in PAIRS]
INSTANCE_IDS = [f"n{size}-s{seed}" for size, seed in INSTANCES]
STOP_NAMES = {
    MaxGenerations.name,
    MaxEvaluations.name,
    SatisfactionGap.name,
    Stagnation.name,
}


@cache
def instance(size: int, seed: int) -> Instance:
    """A instância sorteada pelo gerador com os padrões da entrega (Q72)."""
    return InstanceGenerator().generate(size, random.Random(seed))


@cache
def result(size: int, seed: int, name: str) -> GAResult:
    """Roda o GA uma vez por par (instância, configuração), com semente 0."""
    config = CONFIGS[name]
    return GeneticAlgorithm(config).run(instance(size, seed), random.Random(0))


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_front_plans_are_valid(size, seed, name):
    """Todo plano do arquivo cabe nas horas da equipe (Q9)."""
    plans = result(size, seed, name).archive.plans
    assert all(instance(size, seed).is_valid(plan) for plan, _ in plans)


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_check_front_accepts_every_ga_front(size, seed, name):
    """O validador de referência aceita toda fronteira produzida pelo GA (Q76)."""
    run = result(size, seed, name)
    assert (
        check_front(instance(size, seed), run.archive.plans, CONFIGS[name].dominance)
        == []
    )


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_front_evaluations_match_recomputed(size, seed, name):
    """A avaliação guardada é igual à recalculada a partir do plano."""
    plans = result(size, seed, name).archive.plans
    assert all(instance(size, seed).evaluate(p) == e for p, e in plans)


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_front_is_mutually_non_dominated(size, seed, name):
    """Nenhum plano do arquivo domina outro pela regra da configuração (Q20, Q60)."""
    rule = RULES[CONFIGS[name].dominance]
    evaluations = [e for _, e in result(size, seed, name).archive.plans]
    assert not any(rule(a, b) for a in evaluations for b in evaluations)


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_front_has_no_repeated_pairs(size, seed, name):
    """Cada par ``(S, R)`` aparece uma vez no arquivo (Q22)."""
    pairs = [
        (e.satisfaction, e.risk) for _, e in result(size, seed, name).archive.plans
    ]
    assert len(pairs) == len(set(pairs))


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_ga_never_beats_exact_front(size, seed, name):
    """Nenhum plano do GA domina um ponto da fronteira exata (Q13)."""
    exact = [e for _, e in exact_front(instance(size, seed))]
    found = [e for _, e in result(size, seed, name).archive.plans]
    assert not any(dominates(f, x) for f in found for x in exact)


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_generations_run_within_limit(size, seed, name):
    """O laço nunca passa do máximo de gerações (Q19, Q70)."""
    assert result(size, seed, name).generations_run <= CONFIGS[name].generations


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_evaluations_follow_generations(size, seed, name):
    """Cada geração feita, mais a inicial, avalia uma população inteira (Q70)."""
    run = result(size, seed, name)
    population = CONFIGS[name].population_size
    assert run.evaluations == population * (run.generations_run + 1)


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_archive_sizes_cover_every_generation(size, seed, name):
    """Um tamanho de arquivo por geração, da 0 até a última (Q67)."""
    run = result(size, seed, name)
    assert len(run.archive_sizes) == run.generations_run + 1


@pytest.mark.parametrize(("size", "seed", "name"), PAIRS, ids=PAIR_IDS)
def test_stop_reason_is_known(size, seed, name):
    """O motivo da parada é o nome de um dos critérios (Q70)."""
    assert result(size, seed, name).stop_reason in STOP_NAMES


@pytest.mark.parametrize(("size", "seed"), INSTANCES, ids=INSTANCE_IDS)
def test_budget_is_respected(size, seed):
    """Com orçamento de 40, o GA nunca avalia mais que 40 planos (Q70)."""
    assert result(size, seed, "orcamento_40").evaluations <= 40


@pytest.mark.parametrize(("size", "seed"), INSTANCES, ids=INSTANCE_IDS)
def test_budget_per_requirement_is_respected(size, seed):
    """Com 5 avaliações por requisito, o GA avalia no máximo 8 + 5 · n (Q78)."""
    assert result(size, seed, "orcamento_por_requisito").evaluations <= 8 + 5 * size


@pytest.mark.parametrize(("size", "seed"), INSTANCES, ids=INSTANCE_IDS)
def test_stagnation_window_in_properties(size, seed):
    """Parando por estagnação, a última mudança ficou 2 gerações atrás (Q70)."""
    run = result(size, seed, "estagnacao_2")
    window = run.generations_run - run.last_change_generation
    assert run.stop_reason != "stagnation" or window == 2
