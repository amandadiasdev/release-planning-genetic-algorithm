"""Testes das relaxações contínuas de limites (Q76)."""

from fractions import Fraction

from knapsack_ga.problem import (
    risk_lower_bound,
    satisfaction_upper_bound,
    satisfaction_upper_bound_within_risk,
)


def test_satisfaction_upper_bound(small_instance):
    """Na instância pequena, a relaxação coincide com o maior S (Q76)."""
    assert satisfaction_upper_bound(small_instance) == 8


def test_risk_lower_bound_at_maximum_satisfaction(small_instance):
    """S = 8 exige risco contínuo mínimo 5 (Q76)."""
    assert risk_lower_bound(small_instance, 8) == 5


def test_risk_lower_bound_with_fraction(small_instance):
    """S = 4 usa parte do requisito de menor razão risco/satisfação (Q76)."""
    assert risk_lower_bound(small_instance, 4) == Fraction(12, 5)


def test_risk_lower_bound_above_total_is_none(small_instance):
    """Acima de Σs não há relaxação que alcance a satisfação (Q76)."""
    assert risk_lower_bound(small_instance, 13) is None


def test_risk_lower_bound_of_zero_satisfaction(small_instance):
    """Satisfação 0 não precisa de risco: o plano vazio basta (Q76)."""
    assert risk_lower_bound(small_instance, 0) == 0


def test_upper_bound_within_risk_uses_the_risk_relaxation(small_instance):
    """Com risco até 4, R3 inteiro e metade de R1 dão 13/2, abaixo de 8 (Q76)."""
    assert satisfaction_upper_bound_within_risk(small_instance, 4) == Fraction(13, 2)


def test_upper_bound_within_risk_uses_the_hours_relaxation(small_instance):
    """Com risco folgado, vale a relaxação das horas, 8 (Q76)."""
    assert satisfaction_upper_bound_within_risk(small_instance, 10) == 8


def test_loose_upper_bound(loose_instance):
    """A mochila contínua pode passar do ótimo 0/1 (Q76)."""
    assert satisfaction_upper_bound(loose_instance) == Fraction(22, 3)
