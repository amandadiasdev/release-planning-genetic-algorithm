"""Dominância de Pareto, o arquivo da fronteira e a escolha de um plano.

Compara planos pelas duas regras da aula (Q8, Q32, Q60), guarda os não
dominados fora da população (Q20, Q22, Q55), diz se o arquivo mudou (Q67) e
escolhe um plano pelo limite de risco (Q33) e identifica os vértices
suportados pela soma ponderada (Q82). Ver a seção desta pasta em
``context.md``.
"""

from knapsack_ga.pareto.archive import (
    AnyArchive,
    Archive,
    PairwiseArchive,
    new_archive,
)
from knapsack_ga.pareto.decision import (
    best_within_risk,
    lower_hull_mask,
    supported_plans,
)
from knapsack_ga.pareto.dominance import (
    RULES,
    Rule,
    dominates,
    dominator_counts,
    strongly_dominates,
)

__all__ = [
    "Rule",
    "RULES",
    "dominates",
    "strongly_dominates",
    "dominator_counts",
    "Archive",
    "PairwiseArchive",
    "AnyArchive",
    "new_archive",
    "best_within_risk",
    "lower_hull_mask",
    "supported_plans",
]
