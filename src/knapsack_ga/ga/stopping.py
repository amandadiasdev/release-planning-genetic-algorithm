"""Os critérios de parada do GA (Q70, Q76).

Antes de cada geração, o laço monta um ``GAState`` e pergunta aos critérios se
deve parar. Cada critério é uma classe com a mesma interface, então um
critério novo não exige mexer no laço (princípio aberto/fechado). Nenhum
critério sorteia nada: ligar ou desligar um deles não muda os sorteios das
gerações que rodam.
"""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass
from fractions import Fraction
from typing import ClassVar


@dataclass(frozen=True)
class GAState:
    """Como o laço está antes da próxima geração (Q70).

    Attributes:
        generation: Gerações já feitas; 0 é só a população inicial.
        evaluations: Planos avaliados até agora.
        population_size: Planos avaliados por geração.
        last_change_generation: Última geração em que o arquivo mudou.
        best_satisfaction: Maior satisfação ``S`` do arquivo, usada por
            ``SatisfactionGap`` (Q76).
    """

    generation: int
    evaluations: int
    population_size: int
    last_change_generation: int
    best_satisfaction: int


class StopCriterion(ABC):
    """Um critério de parada: olha o estado e diz se o laço para (Q70).

    Attributes:
        name: O nome do critério, que vira ``GAResult.stop_reason``.
    """

    name: ClassVar[str]

    @abstractmethod
    def should_stop(self, state: GAState) -> bool:
        """Diz se o laço deve parar antes da próxima geração.

        Args:
            state: O estado do laço depois da última geração feita.

        Returns:
            ``True`` se o laço deve parar.
        """


@dataclass(frozen=True)
class MaxGenerations(StopCriterion):
    """Para depois de ``limit`` gerações: o critério da Q19 (Q70).

    Attributes:
        limit: O máximo de gerações (200 na parametrização).
    """

    limit: int
    name: ClassVar[str] = "generations"

    def should_stop(self, state: GAState) -> bool:
        """Para quando o laço já fez ``limit`` gerações."""
        return state.generation >= self.limit


@dataclass(frozen=True)
class MaxEvaluations(StopCriterion):
    """Para antes de uma geração que passaria do orçamento (Q70).

    O texto-aula das Aulas 13 a 15 (seção 4.2) conta o orçamento em planos
    avaliados, que não dependem da máquina.

    Attributes:
        limit: O máximo de planos avaliados.
    """

    limit: int
    name: ClassVar[str] = "evaluations"

    def should_stop(self, state: GAState) -> bool:
        """Para quando mais uma geração passaria de ``limit`` avaliações."""
        return state.evaluations + state.population_size > self.limit


@dataclass(frozen=True)
class Stagnation(StopCriterion):
    """Para quando o arquivo passa ``generations`` gerações sem mudar (Q70).

    Com dois objetivos não há uma nota única, então "melhorar" quer dizer "o
    arquivo de Pareto mudou".

    Attributes:
        generations: Quantas gerações seguidas sem mudança fazem o laço parar.
    """

    generations: int
    name: ClassVar[str] = "stagnation"

    def should_stop(self, state: GAState) -> bool:
        """Para quando a última mudança ficou ``generations`` gerações atrás."""
        return state.generation - state.last_change_generation >= self.generations


@dataclass(frozen=True)
class SatisfactionGap(StopCriterion):
    """Para perto do limite superior contínuo de satisfação (Q76)."""

    gap: float
    bound: Fraction
    name: ClassVar[str] = "bound_gap"

    def should_stop(self, state: GAState) -> bool:
        """Para quando falta no máximo ``gap`` da satisfação limitada."""
        return (self.bound - state.best_satisfaction) / self.bound <= self.gap


def first_reached(criteria: Sequence[StopCriterion], state: GAState) -> str | None:
    """O nome do primeiro critério da lista que manda parar (Q70).

    Quando dois mandam parar juntos, vale o primeiro da lista.

    Args:
        criteria: Os critérios, na ordem de ``GAConfig.stop_criteria``.
        state: O estado do laço depois da última geração feita.

    Returns:
        O ``name`` do critério, ou ``None`` se nenhum manda parar.
    """
    for criterion in criteria:
        if criterion.should_stop(state):
            return criterion.name
    return None
