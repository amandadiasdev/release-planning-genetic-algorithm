"""Testes do laço completo (Q13, Q19, Q20, Q21, Q41, Q60, Q67, Q70, Q71, Q76, Q78)."""

import random

import pytest

from knapsack_ga.ga import GAConfig, GeneticAlgorithm, RandomInitializer, run_ga
from knapsack_ga.instances import InstanceGenerator
from knapsack_ga.pareto import Archive, dominates, strongly_dominates
from knapsack_ga.references import bounds, exact, exact_front

SMALL_CONFIG = GAConfig(population_size=20, generations=20, mutation_chance=0.5)
STRONG_CONFIG = GAConfig(population_size=20, generations=20, dominance="strong")
# População 10 e 5 gerações: 6 populações avaliadas, da 0 até a 5 (Q67).
RESULT_CONFIG = GAConfig(population_size=10, generations=5)
# População 4 e 2 gerações: 2 pares de pais e 4 filhos por geração (Q67).
TINY_CONFIG = GAConfig(population_size=4, generations=2)
# Orçamento de 55 planos com população 10: a geração 5 passaria do orçamento.
BUDGET_CONFIG = GAConfig(population_size=10, max_evaluations=55)
# Estagnação de 3 gerações, o resto da parametrização.
STAGNATION_CONFIG = GAConfig(stagnation=3)
BOUND_GAP_CONFIG = GAConfig(population_size=20, bound_gap=0)
# 10 avaliações por requisito com população 10: orçamento 10 + 10 · n (Q78).
PER_REQUIREMENT_CONFIG = GAConfig(population_size=10, evaluations_per_requirement=10)


def run(instance, seed: int = 1, config: GAConfig = SMALL_CONFIG, **kwargs):
    """Roda o GA com uma semente e devolve os planos do arquivo."""
    return run_ga(instance, config, random.Random(seed), **kwargs).plans


def run_result(instance, config: GAConfig = RESULT_CONFIG):
    """Roda o GA com a semente 1 e devolve o ``GAResult`` inteiro."""
    return GeneticAlgorithm(config).run(instance, random.Random(1))


class CountingCrossover:
    """Cruzamento de teste: conta as chamadas e devolve os próprios pais."""

    def __init__(self) -> None:
        """Começa sem nenhuma chamada."""
        self.calls = 0

    def cross(self, parent_a, parent_b, rng):
        """Conta a chamada e devolve os pais como filhos."""
        self.calls += 1
        return parent_a, parent_b


class CountingMutation:
    """Mutação de teste: conta as chamadas e devolve o plano sem mudar."""

    def __init__(self) -> None:
        """Começa sem nenhuma chamada."""
        self.calls = 0

    def mutate(self, plan, rng):
        """Conta a chamada e devolve o plano."""
        self.calls += 1
        return plan


def test_run_ga_returns_only_valid_plans(small_instance):
    """Todo plano do arquivo cabe em ``C`` (Q9)."""
    assert all(small_instance.is_valid(plan) for plan, _ in run(small_instance))


@pytest.mark.parametrize("size", [5, 8, 12])
@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("weight", [0.5, 1, 10])
def test_ga_with_penalty_returns_only_valid_plans(size, seed, weight):
    """Mesmo com penalidade, só planos válidos entram no arquivo (Q71)."""
    instance = InstanceGenerator().generate(size, random.Random(seed))
    config = GAConfig(population_size=20, generations=20, penalty=weight)
    plans = run_ga(instance, config, random.Random(1)).plans
    assert all(instance.is_valid(plan) for plan, _ in plans)


def test_penalty_keeps_infeasible_plans(small_instance):
    """Com peso baixo, alguma população contém plano inviável (Q71)."""
    result = GeneticAlgorithm(GAConfig(penalty=0.5)).run(
        small_instance, random.Random(1)
    )
    assert any(count > 0 for count in result.infeasible_counts)


def test_repair_has_no_infeasible_plans(small_instance):
    """O modo padrão repara toda população antes de selecioná-la (Q9, Q71)."""
    result = GeneticAlgorithm(GAConfig()).run(small_instance, random.Random(1))
    assert set(result.infeasible_counts) == {0}


@pytest.mark.parametrize("seed", range(5))
def test_ga_with_penalty_finds_small_front(small_instance, seed):
    """Com λ = 10, as cinco sementes alcançam a fronteira pequena (Q71)."""
    config = GAConfig(penalty=10.0)
    found = run_ga(small_instance, config, random.Random(seed)).plans
    exact = exact_front(small_instance)
    assert {(e.satisfaction, e.risk) for _, e in found} == {
        (e.satisfaction, e.risk) for _, e in exact
    }


def test_run_ga_returns_non_dominated_plans_without_repeated_pairs(small_instance):
    """Nenhum plano domina outro e cada ``(S, R)`` aparece uma vez (Q20, Q22)."""
    evaluations = [e for _, e in run(small_instance)]
    assert not any(dominates(a, b) for a in evaluations for b in evaluations)
    pairs = [(e.satisfaction, e.risk) for e in evaluations]
    assert len(pairs) == len(set(pairs))


def test_run_ga_finds_known_front_of_small_instance(small_instance):
    """Na instância pequena, o arquivo final é a fronteira de 4 planos (Q13)."""
    found = {(e.satisfaction, e.risk) for _, e in run(small_instance)}
    exact = {(e.satisfaction, e.risk) for _, e in exact_front(small_instance)}
    assert found == exact == {(0, 0), (3, 2), (5, 3), (8, 5)}


def test_run_ga_with_strong_rule_keeps_the_tie_on_slides_instance(slides_instance):
    """Pela fraca o arquivo tem 5 planos; pela forte, 6, com A (6, 5) (Q60)."""
    weak = {(e.satisfaction, e.risk) for _, e in run(slides_instance)}
    strong = {
        (e.satisfaction, e.risk) for _, e in run(slides_instance, config=STRONG_CONFIG)
    }
    assert weak == {(0, 0), (2, 1), (4, 2), (6, 3), (8, 6)}
    assert strong == weak | {(6, 5)}


def test_run_ga_with_strong_rule_returns_no_strongly_dominated_plan(small_instance):
    """Com a regra forte, nenhum plano do arquivo é melhor que outro nos dois (Q60)."""
    evaluations = [e for _, e in run(small_instance, config=STRONG_CONFIG)]
    assert not any(strongly_dominates(a, b) for a in evaluations for b in evaluations)


@pytest.mark.parametrize("size", [2, 7, 20])
def test_population_size_stays_constant(small_instance, size):
    """Os filhos substituem os pais um a um: a população não cresce (Q21)."""
    rng = random.Random(size)
    parents = RandomInitializer().create(small_instance, size, rng)
    ga = GeneticAlgorithm(GAConfig(population_size=size, generations=1))
    children = ga.next_generation(small_instance, parents, rng)
    assert len(children) == size
    assert all(small_instance.is_valid(child) for child in children)


def test_run_ga_stops_after_fixed_generations(small_instance):
    """Com ``generations = 0``, o arquivo vem só da população inicial (Q19)."""
    config = GAConfig(population_size=5, generations=0)
    population = RandomInitializer().create(small_instance, 5, random.Random(3))
    archive = Archive()
    archive.update((p, small_instance.evaluate(p)) for p in population)
    assert run(small_instance, seed=3, config=config) == archive.plans


def test_same_seed_gives_same_archive(small_instance):
    """Duas execuções com a mesma semente devolvem o mesmo arquivo (CLAUDE.md)."""
    assert run(small_instance, seed=8) == run(small_instance, seed=8)


def test_on_generation_sees_every_generation(small_instance):
    """``on_generation`` recebe a geração 0 (inicial) e as seguintes (Q41)."""
    seen = []

    def record(generation, population, archive):
        seen.append((generation, len(population), len(archive.plans)))

    run(small_instance, on_generation=record)
    assert [g for g, _, _ in seen] == list(range(SMALL_CONFIG.generations + 1))
    assert {size for _, size, _ in seen} == {SMALL_CONFIG.population_size}
    assert seen[-1][2] == 4


def test_on_generation_does_not_change_the_result(small_instance):
    """Observar o laço não muda o sorteio: o arquivo sai igual (Q41)."""
    assert run(small_instance, on_generation=lambda *_: None) == run(small_instance)


def test_run_ga_facade_matches_genetic_algorithm(small_instance):
    """``run_ga`` devolve o mesmo arquivo que ``GeneticAlgorithm.run`` (Q67)."""
    facade = run_ga(small_instance, SMALL_CONFIG, random.Random(4)).plans
    result = GeneticAlgorithm(SMALL_CONFIG).run(small_instance, random.Random(4))
    assert facade == result.archive.plans


def test_ga_result_generations_run(small_instance):
    """Sem outro critério de parada, roda todas as gerações pedidas (Q19, Q67)."""
    assert run_result(small_instance).generations_run == 5


def test_ga_result_evaluations(small_instance):
    """10 planos avaliados na população inicial e em cada uma das 5 gerações."""
    assert run_result(small_instance).evaluations == 60


def test_ga_result_archive_sizes_length(small_instance):
    """Um tamanho de arquivo por geração, da 0 até a 5 (Q67)."""
    assert len(run_result(small_instance).archive_sizes) == 6


def test_ga_result_stop_reason(small_instance):
    """O laço para pelo limite de gerações (Q19, Q67)."""
    assert run_result(small_instance).stop_reason == "generations"


def test_ga_result_last_change_without_generations(small_instance):
    """Sem gerações, só a população inicial muda o arquivo: a última é a 0 (Q67)."""
    config = GAConfig(population_size=10, generations=0)
    assert run_result(small_instance, config).last_change_generation == 0


def test_injected_crossover_is_used(small_instance):
    """O cruzamento passado no construtor substitui o padrão (Q67)."""
    crossover = CountingCrossover()
    GeneticAlgorithm(TINY_CONFIG, crossover=crossover).run(
        small_instance, random.Random(1)
    )
    assert crossover.calls == 4


def test_injected_mutation_is_used(small_instance):
    """A mutação passada no construtor substitui a padrão (Q67)."""
    mutation = CountingMutation()
    GeneticAlgorithm(TINY_CONFIG, mutation=mutation).run(
        small_instance, random.Random(1)
    )
    assert mutation.calls == 8


def test_budget_generations_run(small_instance):
    """Com 10 planos por geração e 55 de orçamento, rodam 4 gerações (Q70)."""
    assert run_result(small_instance, BUDGET_CONFIG).generations_run == 4


def test_budget_evaluations(small_instance):
    """A população inicial e 4 gerações somam 50 planos avaliados (Q70)."""
    assert run_result(small_instance, BUDGET_CONFIG).evaluations == 50


def test_budget_stop_reason(small_instance):
    """O laço para pelo orçamento de avaliações (Q70)."""
    assert run_result(small_instance, BUDGET_CONFIG).stop_reason == "evaluations"


def test_for_size_sets_budget_per_requirement():
    """Com ``n = 3``, o orçamento é 10 + 10 · 3 = 40, e o campo desliga (Q78)."""
    config = PER_REQUIREMENT_CONFIG.for_size(3)
    assert (config.max_evaluations, config.evaluations_per_requirement) == (40, None)


def test_for_size_keeps_config_without_budget_per_requirement():
    """Sem orçamento por requisito, a configuração não muda (Q78)."""
    assert GAConfig().for_size(50) == GAConfig()


def test_budget_per_requirement_replaces_max_evaluations():
    """O orçamento por requisito substitui o fixo: 100 + 1.000 · 50 (Q78)."""
    config = GAConfig(max_evaluations=20100, evaluations_per_requirement=1000)
    assert config.for_size(50).max_evaluations == 50100


def test_budget_per_requirement_evaluations(small_instance):
    """Com ``n = 3``, o GA avalia 40 planos, em 3 gerações (Q78)."""
    result = run_result(small_instance, PER_REQUIREMENT_CONFIG)
    assert (result.evaluations, result.generations_run) == (40, 3)


def test_budget_per_requirement_stop_reason(small_instance):
    """O laço para pelo orçamento calculado para a instância (Q78)."""
    result = run_result(small_instance, PER_REQUIREMENT_CONFIG)
    assert result.stop_reason == "evaluations"


def test_stagnation_stop_reason(small_instance):
    """Na instância pequena, o arquivo para de mudar e o laço para (Q70)."""
    assert run_result(small_instance, STAGNATION_CONFIG).stop_reason == "stagnation"


def test_stagnation_window(small_instance):
    """O laço para 3 gerações depois da última mudança do arquivo (Q70)."""
    result = run_result(small_instance, STAGNATION_CONFIG)
    assert result.generations_run == result.last_change_generation + 3


def test_bound_gap_stop_reason(small_instance):
    """Com lacuna zero, o laço para pelo critério ``bound_gap`` (Q76)."""
    result = run_result(small_instance, BOUND_GAP_CONFIG)
    assert result.stop_reason == "bound_gap"


def test_bound_gap_reaches_upper_bound(small_instance):
    """Com lacuna zero, o arquivo chega a S = 8, o limite da relaxação (Q76)."""
    result = run_result(small_instance, BOUND_GAP_CONFIG)
    assert max(e.satisfaction for _, e in result.archive.plans) == 8


@pytest.mark.parametrize(
    "field",
    [
        {"bound_gap": 0.05},
        {"stagnation": 5},
        {"max_evaluations": 5100},
        {"penalty": 10.0},
    ],
)
def test_ga_stays_polynomial(small_instance, monkeypatch, field):
    """O GA roda até o fim sem chamar força bruta nem DP (Q76).

    As três referências passam a dar erro se chamadas; cada caso muda um único
    campo da configuração padrão.
    """

    def forbidden(*args, **kwargs):
        raise AssertionError("o GA chamou uma referência exata")

    monkeypatch.setattr(bounds, "max_satisfaction", forbidden)
    monkeypatch.setattr(bounds, "exact_pairs", forbidden)
    monkeypatch.setattr(exact, "exact_front", forbidden)
    result = GeneticAlgorithm(GAConfig(**field)).run(small_instance, random.Random(0))
    assert result.archive.plans


@pytest.mark.parametrize(
    "values",
    [
        {"population_size": 1},
        {"generations": -1},
        {"mutation_chance": 1.5},
        {"mutation_chance": -0.1},
        {"dominance": "medium"},
        {"crossover_rate": 1.5},
        {"crossover_rate": -0.1},
        {"tournament_size": 1},
        {"tournament_size": 101},
        {"max_evaluations": 99},
        {"stagnation": 0},
        {"bound_gap": -0.1},
        {"bound_gap": 1.1},
        {"penalty": 0},
        {"penalty": -1},
        {"penalty": float("inf")},
        {"penalty": float("nan")},
        {"bound_gap": float("nan")},
        {"mutation_chance": float("nan")},
        {"generations": float("nan")},
        {"evaluations_per_requirement": 0},
    ],
    ids=str,
)
def test_config_rejects_impossible_values(values):
    """Recusa população, gerações, taxas, regra, torneio e parada impossíveis.

    População ``>= 2``, gerações ``>= 0``, chance e taxa de cruzamento de 0 a 1,
    regra conhecida (Q60), torneio de 2 até a população (Q69), orçamento de
    pelo menos uma população e estagnação ``>= 1`` (Q70).
    """
    with pytest.raises(ValueError):
        GAConfig(**values)
