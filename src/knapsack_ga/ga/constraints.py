"""Tratamento de planos inviáveis por reparo ou penalidade (Q9, Q12, Q71)."""

import math
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from knapsack_ga.problem import Evaluation, Instance, Plan


class ConstraintHandler(ABC):
    """Define como o GA trata planos que ultrapassam a capacidade (Q71)."""

    @abstractmethod
    def fix(self, instance: Instance, plan: Plan, rng: random.Random) -> Plan:
        """Trata um plano novo antes de ele entrar na população."""

    @abstractmethod
    def selection_evaluation(self, instance: Instance, plan: Plan) -> Evaluation:
        """Calcula os valores usados para selecionar pais."""


@dataclass(frozen=True)
class RandomRepair:
    """Reparo aleatório: tira requisitos sorteados até o plano caber (Q9, Q12)."""

    def repair(self, instance: Instance, plan: Plan, rng: random.Random) -> Plan:
        """Tira requisitos sorteados até o plano caber nas horas (Q9, Q12).

        Roda uma vez, depois da mutação, porque a mutação pode estourar as
        horas de novo (Q9). O sorteio não favorece nenhum dos dois objetivos;
        uma regra "esperta" puxaria a busca para um lado da fronteira (Q12).
        Plano que já cabe volta igual.

        Args:
            instance: Os requisitos e a capacidade.
            plan: O plano, válido ou não.
            rng: Gerador de números aleatórios com semente.

        Returns:
            Um plano válido.
        """
        bits = list(plan)
        effort = instance.evaluate(plan).effort
        while effort > instance.capacity:
            position = rng.choice([i for i, bit in enumerate(bits) if bit])
            bits[position] = 0
            effort -= instance.requirements[position].effort
        return tuple(bits)


@dataclass(frozen=True)
class RepairHandler(ConstraintHandler):
    """Mantém o comportamento padrão: repara todo plano inviável (Q9, Q12)."""

    repair: RandomRepair = field(default_factory=RandomRepair)

    def fix(self, instance: Instance, plan: Plan, rng: random.Random) -> Plan:
        """Repara o plano sem favorecer nenhum objetivo."""
        return self.repair.repair(instance, plan, rng)

    def selection_evaluation(self, instance: Instance, plan: Plan) -> Evaluation:
        """Devolve a avaliação original, pois a população fica válida."""
        return instance.evaluate(plan)


@dataclass(frozen=True)
class PenaltyHandler(ConstraintHandler):
    """Penaliza os objetivos conforme as horas excedentes (Q71)."""

    weight: float

    def __post_init__(self) -> None:
        """Recusa peso nulo, negativo, infinito ou ``nan``.

        Com peso infinito, um plano válido teria penalidade ``inf × 0``, que é
        ``nan``, e a seleção compararia valores sem ordem.
        """
        if not 0 < self.weight < math.inf:
            raise ValueError("o peso da penalidade precisa ser finito e maior que 0")

    def fix(self, instance: Instance, plan: Plan, rng: random.Random) -> Plan:
        """Mantém o plano sem reparar nem consumir sorteios."""
        return plan

    def selection_evaluation(self, instance: Instance, plan: Plan) -> Evaluation:
        """Piora satisfação e risco na proporção do excesso de horas."""
        evaluation = instance.evaluate(plan)
        excess = max(0, evaluation.effort - instance.capacity)
        penalty = self.weight * excess
        return Evaluation(
            evaluation.effort,
            evaluation.satisfaction - penalty,
            evaluation.risk + penalty,
        )
