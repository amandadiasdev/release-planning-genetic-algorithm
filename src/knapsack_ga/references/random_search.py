"""Busca aleatória com o mesmo sorteio da população inicial. Ver Q25 e Q74."""

import random
from dataclasses import dataclass, field

from knapsack_ga.ga import RandomInitializer
from knapsack_ga.pareto import Archive
from knapsack_ga.problem import Instance


@dataclass(frozen=True)
class RandomSearch:
    """Sorteia planos reparados e conserva os não dominados. Ver Q25 e Q74.

    Attributes:
        initializer: Sorteio e reparo dos planos, como na população inicial.
    """

    initializer: RandomInitializer = field(default_factory=RandomInitializer)

    def run(self, instance: Instance, budget: int, rng: random.Random) -> Archive:
        """Avalia exatamente ``budget`` planos com a semente recebida. Ver Q25.

        Args:
            instance: Requisitos e capacidade.
            budget: Quantidade não negativa de planos a sortear.
            rng: Gerador com a semente da execução correspondente do GA.

        Returns:
            Arquivo com a fronteira dos planos sorteados.

        Raises:
            ValueError: Se o orçamento não for um inteiro não negativo.
        """
        if type(budget) is not int or budget < 0:
            raise ValueError("budget precisa ser um inteiro não negativo")
        archive = Archive()
        plans = self.initializer.create(instance, budget, rng)
        archive.update((plan, instance.evaluate(plan)) for plan in plans)
        return archive
