"""Relaxações contínuas para limites polinomiais usados pelo GA (Q76)."""

from fractions import Fraction

from knapsack_ga.problem.model import Instance


def satisfaction_upper_bound(instance: Instance) -> Fraction:
    """Dá o limite superior de satisfação pela mochila contínua. Ver Q76."""
    requirements = sorted(
        instance.requirements,
        key=lambda requirement: Fraction(requirement.satisfaction, requirement.effort),
        reverse=True,
    )
    return _fill(requirements, instance.capacity, "effort", "satisfaction")


def risk_lower_bound(instance: Instance, satisfaction: int) -> Fraction | None:
    """Dá o menor risco contínuo para alcançar a satisfação pedida. Ver Q76."""
    if satisfaction <= 0:
        return Fraction()
    if satisfaction > sum(item.satisfaction for item in instance.requirements):
        return None
    requirements = sorted(
        instance.requirements,
        key=lambda requirement: Fraction(requirement.risk, requirement.satisfaction),
    )
    return _fill(requirements, satisfaction, "satisfaction", "risk")


def satisfaction_upper_bound_within_risk(instance: Instance, max_risk: int) -> Fraction:
    """Limita satisfação por horas e por risco, usando a menor relaxação. Ver Q76."""
    by_effort = satisfaction_upper_bound(instance)
    requirements = sorted(
        instance.requirements,
        key=lambda requirement: Fraction(requirement.satisfaction, requirement.risk),
        reverse=True,
    )
    by_risk = _fill(requirements, max(0, max_risk), "risk", "satisfaction")
    return min(by_effort, by_risk)


def _fill(requirements, budget: int, cost: str, value: str) -> Fraction:
    """Enche ``budget`` continuamente, fracionando no último requisito. Ver Q76."""
    total = Fraction()
    remaining = budget
    for requirement in requirements:
        item_cost = getattr(requirement, cost)
        if remaining >= item_cost:
            total += getattr(requirement, value)
            remaining -= item_cost
            continue
        if remaining:
            total += Fraction(remaining * getattr(requirement, value), item_cost)
        break
    return total
