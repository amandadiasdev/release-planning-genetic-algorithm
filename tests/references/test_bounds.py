"""Testes das referências exatas e da conferência de fronteiras (Q76).

Primeiro as instâncias de 3 requisitos, com resposta conhecida; depois as
propriedades em instâncias sorteadas (``n`` de 2 a 12, sementes de 0 a 4, o
gerador padrão e um com ``capacity_ratio = 0.7``); por fim, as 18 instâncias
de ``instances/`` contra as fronteiras exatas de ``results/fronts/``.
"""

import csv
import random
from functools import cache
from pathlib import Path

import pytest

from knapsack_ga.instances import GeneratorSpec, InstanceGenerator, load_instance
from knapsack_ga.problem import (
    Evaluation,
    Instance,
    Requirement,
    satisfaction_upper_bound,
)
from knapsack_ga.references import (
    check_front,
    exact_front,
    exact_pairs,
    max_satisfaction,
)

ROOT = Path(__file__).resolve().parents[2]
COMMITTED = sorted(path.stem for path in (ROOT / "instances").glob("*.json"))
# As 9 instâncias com n <= 20, as únicas com fronteira exata gravada (Q13).
SMALL = [name for name in COMMITTED if int(name[1:4]) <= 20]
# Cada especificação muda um único campo em relação ao padrão.
SPECS = {
    "padrao": GeneratorSpec(),
    "capacidade_0_7": GeneratorSpec(capacity_ratio=0.7),
}
CASES = [
    (size, seed, spec) for spec in SPECS for size in range(2, 13) for seed in range(5)
]
CASE_IDS = [f"{spec}-n{size}-s{seed}" for size, seed, spec in CASES]


@cache
def generated(size: int, seed: int, spec: str) -> Instance:
    """A instância sorteada com a especificação e a semente do caso."""
    return InstanceGenerator(SPECS[spec]).generate(size, random.Random(seed))


@cache
def brute_force(size: int, seed: int, spec: str) -> list:
    """A fronteira exata da instância sorteada, pela força bruta (Q13)."""
    return exact_front(generated(size, seed, spec))


@cache
def committed(name: str) -> Instance:
    """Uma das 18 instâncias de ``instances/`` (Q42)."""
    return load_instance(ROOT / "instances" / f"{name}.json")


def pairs_of(front: list) -> list[tuple[int, int]]:
    """Os pares ``(S, R)`` de uma fronteira, na ordem dela."""
    return [(evaluation.satisfaction, evaluation.risk) for _, evaluation in front]


def exact_csv_pairs(name: str) -> list[tuple[int, int]]:
    """Os pares ``(S, R)`` de ``results/fronts/<nome>_exact.csv``, por risco."""
    path = ROOT / "results" / "fronts" / f"{name}_exact.csv"
    with path.open(encoding="utf-8", newline="") as file:
        rows = [
            (int(row["satisfaction"]), int(row["risk"])) for row in csv.DictReader(file)
        ]
    return sorted(rows, key=lambda pair: pair[1])


def test_small_instance_dp(small_instance):
    """Na instância pequena, a programação dinâmica dá o maior S, 8 (Q76)."""
    assert max_satisfaction(small_instance) == 8


def test_loose_instance_dp(loose_instance):
    """A programação dinâmica encontra o ótimo inteiro 6, abaixo de 22/3 (Q76)."""
    assert max_satisfaction(loose_instance) == 6


def test_loose_instance_dp_matches_brute_force(loose_instance):
    """O ótimo da programação dinâmica é o maior S da força bruta (Q76)."""
    assert max_satisfaction(loose_instance) == max(
        satisfaction for satisfaction, _ in pairs_of(exact_front(loose_instance))
    )


def test_exact_pairs_match_the_brute_force_front(small_instance):
    """A DP de dois recursos produz os pares do gabarito por força bruta (Q76)."""
    assert exact_pairs(small_instance) == pairs_of(exact_front(small_instance))


def test_check_front_accepts_the_exact_front(small_instance):
    """O validador aceita uma fronteira exata válida (Q76)."""
    assert check_front(small_instance, exact_front(small_instance)) == []


def test_check_front_reports_capacity_violation():
    """O validador nomeia uma violação de capacidade (Q76)."""
    instance = Instance(
        (
            Requirement(3, 100, 100),
            Requirement(3, 1, 100),
            Requirement(5, 1000, 1),
        ),
        capacity=5,
    )
    plan = (1, 1, 0)
    assert check_front(instance, [(plan, instance.evaluate(plan))]) == ["capacidade"]


def test_check_front_reports_wrong_evaluation(small_instance):
    """O validador nomeia uma avaliação guardada incorreta (Q76)."""
    assert check_front(small_instance, [((1, 0, 0), Evaluation(3, 3, 2))]) == [
        "avaliação"
    ]


def test_check_front_reports_dominance(small_instance):
    """O validador nomeia dois pontos em relação de dominância (Q76)."""
    front = [
        ((0, 0, 1), small_instance.evaluate((0, 0, 1))),
        ((0, 1, 0), small_instance.evaluate((0, 1, 0))),
    ]
    assert check_front(small_instance, front) == ["domina"]


def test_check_front_reports_repeated_pair(small_instance):
    """O validador nomeia um par de objetivos repetido (Q76)."""
    evaluation = small_instance.evaluate((1, 0, 0))
    front = [((1, 0, 0), evaluation), ((1, 0, 0), evaluation)]
    assert check_front(small_instance, front) == ["repetido"]


@pytest.mark.parametrize(("size", "seed", "spec"), CASES, ids=CASE_IDS)
def test_dp_matches_brute_force(size, seed, spec):
    """A programação dinâmica dá o maior S da força bruta (Q76)."""
    best = max(
        satisfaction for satisfaction, _ in pairs_of(brute_force(size, seed, spec))
    )
    assert max_satisfaction(generated(size, seed, spec)) == best


@pytest.mark.parametrize(("size", "seed", "spec"), CASES, ids=CASE_IDS)
def test_upper_bound_not_below_dp(size, seed, spec):
    """A relaxação das horas nunca fica abaixo do ótimo inteiro (Q76)."""
    instance = generated(size, seed, spec)
    assert satisfaction_upper_bound(instance) >= max_satisfaction(instance)


@pytest.mark.parametrize(("size", "seed", "spec"), CASES, ids=CASE_IDS)
def test_exact_front_passes_check_front(size, seed, spec):
    """A fronteira da força bruta não viola nenhuma conferência (Q76)."""
    instance = generated(size, seed, spec)
    assert check_front(instance, brute_force(size, seed, spec)) == []


@pytest.mark.parametrize(("size", "seed", "spec"), CASES, ids=CASE_IDS)
def test_empty_plan_in_exact_front(size, seed, spec):
    """O plano vazio, (0, 0), está em toda fronteira exata (Q76)."""
    assert (0, 0) in pairs_of(brute_force(size, seed, spec))


@pytest.mark.parametrize(("size", "seed", "spec"), CASES, ids=CASE_IDS)
def test_exact_pairs_match_brute_force(size, seed, spec):
    """A DP em horas e risco dá os mesmos pares da força bruta (Q76)."""
    expected = pairs_of(brute_force(size, seed, spec))
    assert exact_pairs(generated(size, seed, spec)) == expected


@pytest.mark.parametrize("name", COMMITTED)
def test_committed_dp_not_above_upper_bound(name):
    """Nas 18 instâncias, o ótimo inteiro não passa da relaxação (Q76)."""
    instance = committed(name)
    assert max_satisfaction(instance) <= satisfaction_upper_bound(instance)


@pytest.mark.parametrize("name", SMALL)
def test_committed_small_dp_matches_exact_csv(name):
    """Nas 9 pequenas, o ótimo é o maior S da fronteira exata gravada (Q76)."""
    best = max(satisfaction for satisfaction, _ in exact_csv_pairs(name))
    assert max_satisfaction(committed(name)) == best


@pytest.mark.parametrize("name", SMALL)
def test_committed_small_exact_pairs_match_csv(name):
    """Nas 9 pequenas, os pares da DP são os da fronteira exata gravada (Q76)."""
    assert exact_pairs(committed(name)) == exact_csv_pairs(name)
