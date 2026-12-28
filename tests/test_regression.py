"""Testes de regressão: o código reproduz as instâncias e as fronteiras commitadas.

Lê ``instances/`` e ``results/fronts/`` e confere que, com os valores padrão,
o gerador, o GA (pelas duas regras de dominância) e a busca aleatória produzem
exatamente os mesmos arquivos. Só uma decisão nova pode mudar esses arquivos;
se um destes testes falhar, a mudança alterou resultados da entrega (Ver Q66).
"""

import random

import pytest

from knapsack_ga.ga import GAConfig, RandomInitializer, run_ga
from knapsack_ga.instances import InstanceGenerator, load_instance
from knapsack_ga.problem import Instance
from random_search import random_search
from results_io import read_front
from settings import (
    FRONTS_DIR,
    INSTANCES_DIR,
    RANDOM_SEARCH_BUDGET,
    all_instances,
    instance_name,
    instance_seed,
    run_seed,
)

# (tamanho, índice, execução): um caso por tamanho com gabarito e um sem,
# cada um com uma instância e uma execução diferentes.
CASES = [(10, 0, 0), (15, 1, 3), (20, 2, 9), (50, 0, 5)]
# A regra forte só rodou nas instâncias com gabarito (Q61).
STRONG_CASES = CASES[:3]


def committed_instance(size: int, index: int) -> Instance:
    """A instância gravada em ``instances/`` para o par ``(size, index)``."""
    return load_instance(INSTANCES_DIR / f"{instance_name(size, index)}.json")


def committed_front(size: int, index: int, algorithm: str, run: int) -> list:
    """A fronteira gravada em ``results/fronts/`` para uma execução."""
    name = instance_name(size, index)
    return read_front(FRONTS_DIR / f"{name}_{algorithm}_run{run}.csv")


def test_committed_instances_are_reproducible():
    """O gerador recria as 18 instâncias de ``instances/`` com as sementes (Q16)."""
    for size, index in all_instances():
        rng = random.Random(instance_seed(size, index))
        generated = InstanceGenerator().generate(size, rng)
        assert generated == committed_instance(size, index), instance_name(size, index)


@pytest.mark.parametrize(("size", "index", "run"), CASES)
def test_ga_reproduces_committed_front(size, index, run):
    """O GA com ``GAConfig()`` devolve a fronteira gravada da execução."""
    instance = committed_instance(size, index)
    archive = run_ga(instance, GAConfig(), random.Random(run_seed(size, index, run)))
    assert list(archive.plans) == committed_front(size, index, "ga", run)


@pytest.mark.parametrize(("size", "index", "run"), STRONG_CASES)
def test_strong_rule_reproduces_committed_front(size, index, run):
    """O GA com a regra forte devolve a fronteira gravada da execução (Q61)."""
    instance = committed_instance(size, index)
    config = GAConfig(dominance="strong")
    archive = run_ga(instance, config, random.Random(run_seed(size, index, run)))
    assert list(archive.plans) == committed_front(size, index, "ga_strong", run)


@pytest.mark.parametrize(("size", "index", "run"), CASES)
def test_random_search_reproduces_committed_front(size, index, run):
    """A busca aleatória devolve a fronteira gravada da execução (Q25)."""
    instance = committed_instance(size, index)
    rng = random.Random(run_seed(size, index, run))
    archive = random_search(instance, RANDOM_SEARCH_BUDGET, rng)
    assert list(archive.plans) == committed_front(size, index, "random", run)


def test_random_search_starts_from_the_ga_initial_population():
    """Com a mesma semente, os primeiros planos sorteados são iguais.

    A busca aleatória sorteia o orçamento inteiro numa chamada só; os primeiros
    planos são a população inicial do GA, então os dois partem do mesmo ponto.
    Os dois tamanhos vêm de ``GAConfig`` e de ``settings`` (Q62).
    """
    instance = committed_instance(20, 0)
    size = GAConfig().population_size
    initializer = RandomInitializer()
    ga_start = initializer.create(instance, size, random.Random(5))
    search = initializer.create(instance, RANDOM_SEARCH_BUDGET, random.Random(5))
    assert ga_start == search[:size]
