"""Limites e referências exatas, fora do laço do GA (Q76)."""

from knapsack_ga.pareto import RULES
from knapsack_ga.problem import (
    Evaluation,
    Instance,
    Plan,
    risk_lower_bound,
    satisfaction_upper_bound_within_risk,
)


def max_satisfaction(instance: Instance) -> int:
    """Calcula a maior satisfação válida por programação dinâmica 0/1. Ver Q76."""
    best = [0] * (instance.capacity + 1)
    for requirement in instance.requirements:
        for capacity in range(instance.capacity, requirement.effort - 1, -1):
            best[capacity] = max(
                best[capacity],
                best[capacity - requirement.effort] + requirement.satisfaction,
            )
    return best[-1]


def exact_pairs(instance: Instance) -> list[tuple[int, int]]:
    """Calcula os pares da fronteira exata por horas e risco. Ver Q76."""
    max_risk = sum(requirement.risk for requirement in instance.requirements)
    best = [[0] * (max_risk + 1) for _ in range(instance.capacity + 1)]
    for requirement in instance.requirements:
        _offer_requirement(best, instance.capacity, max_risk, requirement)
    return _front_pairs(best[-1])


def check_front(
    instance: Instance,
    front: list[tuple[Plan, Evaluation]],
    rule: str = "weak",
) -> list[str]:
    """Lista violações de validade, dominância e limites de uma fronteira. Ver Q76."""
    pairs: set[tuple[int | float, int | float]] = set()
    maximum = max_satisfaction(instance)
    violations = [
        violation
        for plan, evaluation in front
        for violation in _entry_violations(instance, plan, evaluation, pairs, maximum)
    ]
    if _has_dominance([evaluation for _, evaluation in front], rule):
        violations.append("domina")
    return violations


def _offer_requirement(
    best: list[list[int]], capacity_limit: int, risk_limit: int, requirement
) -> None:
    """Oferece um requisito à tabela bidimensional. Ver Q76."""
    for capacity in range(capacity_limit, requirement.effort - 1, -1):
        for risk in range(risk_limit, requirement.risk - 1, -1):
            best[capacity][risk] = max(
                best[capacity][risk],
                best[capacity - requirement.effort][risk - requirement.risk]
                + requirement.satisfaction,
            )


def _front_pairs(by_risk: list[int]) -> list[tuple[int, int]]:
    """Conserva apenas os aumentos de satisfação em risco crescente. Ver Q76."""
    pairs = [(0, 0)]
    highest = 0
    for risk, satisfaction in enumerate(by_risk[1:], 1):
        if satisfaction > highest:
            pairs.append((satisfaction, risk))
            highest = satisfaction
    return pairs


def _entry_violations(
    instance: Instance,
    plan: Plan,
    evaluation: Evaluation,
    pairs: set[tuple[int | float, int | float]],
    maximum: int,
) -> list[str]:
    """Confere um ponto da fronteira contra o modelo e seus limites. Ver Q76.

    ``maximum`` é a maior satisfação exata, calculada uma vez por fronteira.
    """
    violations = _plan_violations(instance, plan, evaluation, pairs)
    violations.extend(_bound_violations(instance, evaluation, maximum))
    return violations


def _plan_violations(
    instance: Instance,
    plan: Plan,
    evaluation: Evaluation,
    pairs: set[tuple[int | float, int | float]],
) -> list[str]:
    """Confere formato, capacidade, avaliação e repetidos. Ver Q76."""
    violations: list[str] = []
    if len(plan) != instance.size or any(bit not in (0, 1) for bit in plan):
        violations.append("plano inválido")
    if not instance.is_valid(plan):
        violations.append("capacidade")
    if evaluation != instance.evaluate(plan):
        violations.append("avaliação")
    pair = (evaluation.satisfaction, evaluation.risk)
    if pair in pairs:
        violations.append("repetido")
    pairs.add(pair)
    return violations


def _bound_violations(
    instance: Instance, evaluation: Evaluation, maximum: int
) -> list[str]:
    """Confere um ponto contra os limites de satisfação e risco. Ver Q76."""
    violations: list[str] = []
    if evaluation.satisfaction > maximum:
        violations.append("satisfação acima do máximo")
    if evaluation.satisfaction > satisfaction_upper_bound_within_risk(
        instance, evaluation.risk
    ):
        violations.append("satisfação acima do limite")
    lower = risk_lower_bound(instance, evaluation.satisfaction)
    if lower is not None and evaluation.risk < lower:
        violations.append("risco abaixo do limite")
    return violations


def _has_dominance(evaluations: list[Evaluation], rule: str) -> bool:
    """Diz se algum par da fronteira viola a regra de dominância. Ver Q76."""
    dominates = RULES[rule]
    return any(
        dominates(first, second)
        for first in evaluations
        for second in evaluations
        if first is not second
    )
