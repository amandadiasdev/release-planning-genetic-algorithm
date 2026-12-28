"""As réguas do GA: fronteiras exatas e a conferência de fronteiras.

A força bruta enumera todos os planos de instâncias com até 20 requisitos
(Q13), guarda um plano por par ``(S, R)``, como o arquivo do GA (Q22), e
aceita a regra fraca ou a forte (Q60). As programações dinâmicas dão o maior
S e os pares da fronteira exata em qualquer tamanho, e ``check_front`` confere
validade, dominância e limites (Q76). O GA não importa esta pasta (Q83). Ver a
seção desta pasta em ``context.md``.
"""

from knapsack_ga.references.bounds import check_front, exact_pairs, max_satisfaction
from knapsack_ga.references.exact import MAX_SIZE, exact_front
from knapsack_ga.references.random_search import RandomSearch

__all__ = [
    "exact_front",
    "MAX_SIZE",
    "max_satisfaction",
    "exact_pairs",
    "check_front",
    "RandomSearch",
]
