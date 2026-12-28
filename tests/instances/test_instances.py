"""Testes do gerador de instâncias (Q14 a Q16)."""

import json
import random

import pytest

from knapsack_ga.instances import (
    GeneratorSpec,
    InstanceGenerator,
    load_instance,
    save_instance,
)

SEEDS = range(30)


def instances(size: int = 20):
    """Uma instância por semente de ``SEEDS``."""
    return [InstanceGenerator().generate(size, random.Random(seed)) for seed in SEEDS]


def test_effort_and_satisfaction_within_ranges():
    """Esforço de 1 a 20 e satisfação de 1 a 10 (Q14)."""
    for instance in instances():
        for r in instance.requirements:
            assert 1 <= r.effort <= 20
            assert 1 <= r.satisfaction <= 10


def test_risk_stays_close_to_satisfaction():
    """``r_i`` fica entre ``s_i - 2`` e ``s_i + 2``, mantido de 1 a 10 (Q15)."""
    for instance in instances():
        for r in instance.requirements:
            assert abs(r.risk - r.satisfaction) <= 2
            assert 1 <= r.risk <= 10


def test_capacity_is_half_of_total_effort_rounded_down():
    """``C = floor(0,5 * soma(e_i))`` (Q14)."""
    for instance in instances():
        total = sum(r.effort for r in instance.requirements)
        assert instance.capacity == total // 2


def test_default_requirement_fits_alone():
    """Nenhum ``e_i`` passa de ``C``; se passar, sorteia de novo (Q14, Q5)."""
    for instance in instances(size=3):
        assert max(r.effort for r in instance.requirements) <= instance.capacity


def test_same_seed_gives_same_instance():
    """A mesma semente recria a mesma instância (Q16)."""
    assert InstanceGenerator().generate(
        15, random.Random(4)
    ) == InstanceGenerator().generate(15, random.Random(4))


def test_different_seeds_give_different_instances():
    """Sementes diferentes dão instâncias diferentes (Q16)."""
    assert InstanceGenerator().generate(
        15, random.Random(4)
    ) != InstanceGenerator().generate(15, random.Random(5))


def test_size_below_two_is_rejected():
    """Com um requisito só, ``C = floor(e/2) < e`` e a Q5 nunca valeria."""
    with pytest.raises(ValueError):
        InstanceGenerator().generate(1, random.Random(0))


def test_save_and_load_roundtrip(tmp_path):
    """Gravar e ler em JSON preserva requisitos, capacidade e semente (Q16)."""
    instance = InstanceGenerator().generate(10, random.Random(9))
    path = tmp_path / "n010_i0.json"
    save_instance(instance, seed=9, path=path)
    assert load_instance(path) == instance
    assert json.loads(path.read_text())["seed"] == 9


def test_default_spec_reproduces_committed_instance():
    """Os padrões mantêm a instância n010_i0 da entrega. Ver Q72."""
    from pathlib import Path

    path = Path(__file__).resolve().parents[2] / "instances" / "n010_i0.json"
    assert InstanceGenerator().generate(10, random.Random(100)) == load_instance(path)


@pytest.mark.parametrize(
    "values",
    [
        {"effort_range": (0, 5)},
        {"effort_range": (5, 1)},
        {"effort_range": (1,)},
        {"effort_range": (1, 2, 3)},
        {"effort_range": (1, 2.5)},
        {"effort_range": (True, 5)},
        {"effort_range": [1, 5]},
        {"satisfaction_range": (0, 3)},
        {"risk_range": (0, 10)},
        {"risk_shift_range": (2, -2)},
        {"risk_shift_range": (-2.5, 2)},
        {"capacity_ratio": 0},
        {"capacity_ratio": 1},
        {"capacity_ratio": 1.5},
        {"capacity_ratio": float("nan")},
        {"capacity_ratio": float("inf")},
        {"capacity_ratio": "0.5"},
        {"capacity_ratio": True},
        {"max_attempts": 0},
        {"max_attempts": 1.5},
        {"max_attempts": True},
    ],
)
def test_spec_rejects_invalid_values(values):
    """Cada caso altera só um campo da especificação padrão. Ver Q72."""
    with pytest.raises(ValueError):
        GeneratorSpec(**values)


def test_from_dict_fills_defaults():
    """Chaves omitidas recebem os números da entrega. Ver Q72."""
    assert GeneratorSpec.from_dict({}) == GeneratorSpec()


def test_from_dict_fills_partial_defaults():
    """Um único campo informado preserva os outros padrões. Ver Q72."""
    assert GeneratorSpec.from_dict({"capacity_ratio": 0.7}) == GeneratorSpec(
        capacity_ratio=0.7
    )


def test_from_dict_rejects_unknown_keys():
    """Erro de digitação vira ValueError com o nome da chave. Ver Q72."""
    with pytest.raises(ValueError, match="chave desconhecida no gerador: capaciity"):
        GeneratorSpec.from_dict({"capaciity": 0.7})


@pytest.mark.parametrize("data", [None, [], "generator"])
def test_from_dict_rejects_non_objects(data):
    """Uma configuração precisa ser um objeto JSON. Ver Q72."""
    with pytest.raises(ValueError):
        GeneratorSpec.from_dict(data)


def test_spec_dict_roundtrip():
    """JSON preserva uma especificação com todos os campos personalizados. Ver Q72."""
    spec = GeneratorSpec((2, 30), (3, 20), (2, 15), (-3, 3), 0.7, 50)
    assert GeneratorSpec.from_dict(json.loads(json.dumps(spec.to_dict()))) == spec


@pytest.mark.parametrize(
    "name", ["effort_range", "satisfaction_range", "risk_range", "risk_shift_range"]
)
def test_spec_dict_ranges_are_lists(name):
    """Cada faixa vira uma lista pronta para JSON. Ver Q72."""
    assert isinstance(GeneratorSpec().to_dict()[name], list)


def test_spec_is_frozen():
    """Os parâmetros não mudam depois da construção. Ver Q72."""
    from dataclasses import FrozenInstanceError

    with pytest.raises(FrozenInstanceError):
        GeneratorSpec().capacity_ratio = 0.7


def test_generator_uses_given_spec():
    """O gerador expõe a especificação recebida. Ver Q72."""
    spec = GeneratorSpec(capacity_ratio=0.7)
    assert InstanceGenerator(spec).spec is spec


def test_generator_gives_up_after_max_attempts():
    """Dois requisitos não cabem individualmente com fração 0,3. Ver Q72."""
    spec = GeneratorSpec(capacity_ratio=0.3)
    with pytest.raises(ValueError, match="nenhuma instância válida em 1000 tentativas"):
        InstanceGenerator(spec).generate(2, random.Random(0))


def test_generator_draws_only_max_attempts():
    """Ao falhar, consome apenas os esforços das tentativas permitidas. Ver Q72."""
    spec = GeneratorSpec(capacity_ratio=0.3, max_attempts=3)
    actual = random.Random(0)
    expected = random.Random(0)
    with pytest.raises(ValueError):
        InstanceGenerator(spec).generate(2, actual)
    for _ in range(6):
        expected.randint(*spec.effort_range)
    assert actual.getstate() == expected.getstate()


SCENARIOS = [
    {},
    {"effort_range": (5, 50)},
    {"satisfaction_range": (1, 100)},
    {"capacity_ratio": 0.7},
    {"risk_shift_range": (-1, 1)},
    {"risk_shift_range": (-4, 4)},
    {"capacity_ratio": 0.3},
]
# Cada cenário muda um único campo. Os menores vêm antes dos maiores. Ver Q72.
GENERATOR_CASES = [
    (n, seed, values)
    for n in (5, 10, 30)
    for seed in range(5)
    for values in SCENARIOS
    if n >= 10 or values != {"capacity_ratio": 0.3}
]


@pytest.fixture(params=GENERATOR_CASES)
def generated_case(request):
    """Uma instância e sua especificação para conferir cada propriedade. Ver Q72."""
    n, seed, values = request.param
    spec = GeneratorSpec(**values)
    return spec, InstanceGenerator(spec).generate(n, random.Random(seed))


@pytest.mark.parametrize("attribute", ["effort", "satisfaction", "risk"])
def test_values_within_ranges(generated_case, attribute):
    """Cada valor respeita a faixa configurada, inclusive os extremos. Ver Q72."""
    spec, instance = generated_case
    low, high = getattr(spec, f"{attribute}_range")
    assert all(low <= getattr(r, attribute) <= high for r in instance.requirements)


def test_capacity_follows_ratio(generated_case):
    """A fração é aplicada à soma dos esforços, arredondada para baixo. Ver Q72."""
    import math

    spec, instance = generated_case
    total = sum(r.effort for r in instance.requirements)
    assert instance.capacity == math.floor(spec.capacity_ratio * total)


def test_every_requirement_fits_alone(generated_case):
    """Todo requisito cabe sozinho em cada cenário válido (Q5). Ver Q72."""
    _, instance = generated_case
    assert all(r.effort <= instance.capacity for r in instance.requirements)


def test_whole_list_does_not_fit(generated_case):
    """A soma dos esforços supera a capacidade em cada cenário (Q6). Ver Q72."""
    _, instance = generated_case
    assert sum(r.effort for r in instance.requirements) > instance.capacity


def test_risk_follows_satisfaction(generated_case):
    """O desvio está no intervalo, exceto pelo corte nos limites do risco. Ver Q72."""
    spec, instance = generated_case
    low, high = spec.risk_range
    for requirement in instance.requirements:
        minimum = min(
            high, max(low, requirement.satisfaction + spec.risk_shift_range[0])
        )
        maximum = min(
            high, max(low, requirement.satisfaction + spec.risk_shift_range[1])
        )
        assert minimum <= requirement.risk <= maximum


@pytest.mark.parametrize("n", [10, 15, 20])
@pytest.mark.parametrize("seed", range(20))
def test_capacity_ratio_keeps_requirements(n, seed):
    """Nos 60 casos previstos a primeira lista serve às duas frações. Ver Q72."""
    smaller = InstanceGenerator(GeneratorSpec(capacity_ratio=0.3))
    larger = InstanceGenerator(GeneratorSpec(capacity_ratio=0.7))
    assert (
        smaller.generate(n, random.Random(seed)).requirements
        == larger.generate(n, random.Random(seed)).requirements
    )


@pytest.mark.parametrize("n", [10, 15, 20])
@pytest.mark.parametrize("seed", range(20))
def test_capacity_ratio_changes_capacity(n, seed):
    """As frações alteram a capacidade nos mesmos 60 casos. Ver Q72."""
    smaller = InstanceGenerator(GeneratorSpec(capacity_ratio=0.3))
    larger = InstanceGenerator(GeneratorSpec(capacity_ratio=0.7))
    assert (
        smaller.generate(n, random.Random(seed)).capacity
        != larger.generate(n, random.Random(seed)).capacity
    )


@pytest.mark.parametrize("n", [5, 10, 30])
@pytest.mark.parametrize("seed", range(5))
def test_risk_shift_keeps_efforts(n, seed):
    """Os esforços são sorteados antes dos desvios de risco. Ver Q72."""
    narrow = InstanceGenerator(GeneratorSpec(risk_shift_range=(-1, 1)))
    wide = InstanceGenerator(GeneratorSpec(risk_shift_range=(-4, 4)))
    first = narrow.generate(n, random.Random(seed))
    second = wide.generate(n, random.Random(seed))
    assert [r.effort for r in first.requirements] == [
        r.effort for r in second.requirements
    ]
