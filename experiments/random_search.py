"""Fachada da busca aleatória da entrega, agora em references. Ver Q25 e Q74."""

import random

from knapsack_ga.pareto import Archive
from knapsack_ga.problem import Instance
from knapsack_ga.references import RandomSearch


def random_search(instance: Instance, budget: int, rng: random.Random) -> Archive:
    """Chama a busca do pacote sem mudar o orçamento nem os sorteios. Ver Q25 e Q74."""
    return RandomSearch().run(instance, budget, rng)
