"""O problema: requisito, instância, plano, avaliação e validade (Q1 a Q7).

``Instance`` avalia e valida os planos (Q67). As relaxações contínuas dão
limites de satisfação e de risco em tempo polinomial (Q76).

Ver a seção desta pasta em ``context.md``.
"""

from knapsack_ga.problem.model import Evaluation, Instance, Plan, Requirement
from knapsack_ga.problem.relaxation import (
    risk_lower_bound,
    satisfaction_upper_bound,
    satisfaction_upper_bound_within_risk,
)

__all__ = [
    "Requirement",
    "Instance",
    "Evaluation",
    "Plan",
    "satisfaction_upper_bound",
    "risk_lower_bound",
    "satisfaction_upper_bound_within_risk",
]
