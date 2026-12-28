"""Testes da camada 1: requisito, instância, plano e avaliação (Q1 a Q7, Q67)."""

import pytest

from knapsack_ga.problem import Evaluation, Instance, Requirement


@pytest.mark.parametrize(
    "values", [(0, 1, 1), (1, 0, 1), (1, 1, 0), (-3, 1, 1)], ids=str
)
def test_requirement_rejects_values_below_one(values):
    """Esforço, satisfação e risco menores que 1 são recusados (Q1, Q2)."""
    with pytest.raises(ValueError):
        Requirement(*values)


@pytest.mark.parametrize(
    "values", [(2.5, 1, 1), (1, 1.0, 1), (1, 1, "3"), (True, 1, 1)], ids=str
)
def test_requirement_rejects_non_integers(values):
    """Valores com casas decimais, como 2.5 h, são recusados (Q1)."""
    with pytest.raises(ValueError):
        Requirement(*values)


def test_instance_rejects_requirement_that_does_not_fit_alone():
    """Um requisito com ``e_i > C`` quebra a premissa Q5."""
    with pytest.raises(ValueError):
        Instance((Requirement(6, 1, 1), Requirement(1, 1, 1)), capacity=5)


def test_instance_rejects_list_that_fits_entirely():
    """Se ``soma(e_i) <= C``, a capacidade não tem papel: premissa Q6."""
    with pytest.raises(ValueError):
        Instance((Requirement(2, 1, 1), Requirement(3, 1, 1)), capacity=5)


def test_instance_rejects_capacity_below_one():
    """A capacidade também é um inteiro ``>= 1`` (Q1)."""
    with pytest.raises(ValueError):
        Instance((Requirement(1, 1, 1),), capacity=0)


def test_size_is_the_number_of_requirements(small_instance):
    """``size`` vale 3 na instância pequena, o tamanho de um plano (Q7)."""
    assert small_instance.size == 3


def test_evaluate_sums_only_selected_requirements(small_instance):
    """``101`` soma R1 e R3: esforço 5, satisfação 8, risco 5."""
    assert small_instance.evaluate((1, 0, 1)) == Evaluation(5, 8, 5)


def test_empty_plan_is_valid(small_instance):
    """``000`` cabe sempre e vale ``(S, R) = (0, 0)`` (Q4)."""
    assert small_instance.is_valid((0, 0, 0))
    assert small_instance.evaluate((0, 0, 0)) == Evaluation(0, 0, 0)


def test_plan_over_capacity_is_invalid(small_instance):
    """``011`` usa 6 h, mais que ``C = 5``, então não é válido."""
    assert not small_instance.is_valid((0, 1, 1))


def test_plan_at_capacity_is_valid(small_instance):
    """``101`` usa 5 h, igual a ``C``: o ``<=`` aceita o limite exato."""
    assert small_instance.is_valid((1, 0, 1))
