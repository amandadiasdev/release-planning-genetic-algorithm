"""Os parâmetros do algoritmo genético e a regra de dominância.

Os números são os da parametrização da [02] e existem só aqui, nos padrões
de ``GAConfig`` (Q62). A regra de dominância é um parâmetro, a fraca por
padrão (Q32, Q60). A taxa de cruzamento (Q68), o tamanho do torneio (Q69) e os
critérios de parada (Q70, Q76) também são parâmetros; nos padrões, o GA é o
da parametrização.
"""

import math
from dataclasses import dataclass, replace

from knapsack_ga.ga.stopping import (
    MaxEvaluations,
    MaxGenerations,
    Stagnation,
    StopCriterion,
)
from knapsack_ga.pareto import RULES


@dataclass(frozen=True)
class GAConfig:
    """Os números do GA, fixados na parametrização da [02], e a regra de dominância.

    Os campos novos entram no fim da classe, porque a API e a linha de comando
    já criaram ``GAConfig`` pela posição dos argumentos.

    Attributes:
        population_size: Planos por geração (100).
        generations: Máximo de gerações (200). Sem os outros critérios, é o
            número fixo da Q19.
        mutation_chance: Chance de a mutação acontecer em cada filho (0,5).
        dominance: Regra usada na contagem de dominadores e no arquivo:
            ``"weak"`` (padrão, Q32) ou ``"strong"``, só para comparar as duas,
            no experimento e na tela Execução (Q60, Q89).
        crossover_rate: Chance de um par de pais ser cruzado (1, Q68).
        tournament_size: Planos em cada torneio (2, Q69).
        max_evaluations: Orçamento de planos avaliados; ``None`` desliga
            (Q70).
        stagnation: Gerações seguidas sem o arquivo mudar que fazem o laço
            parar; ``None`` desliga (Q70).
        penalty: Peso da penalidade de planos inviáveis; ``None`` usa reparo
            (Q71).
        bound_gap: Fração de 0 a 1: o laço para quando a maior satisfação do
            arquivo fica a essa fração do limite superior da relaxação;
            ``None`` desliga (Q76).
        evaluations_per_requirement: Avaliações por requisito no orçamento
            proporcional a ``n``; quando definido, substitui
            ``max_evaluations`` por ``population_size +
            evaluations_per_requirement · n`` em ``for_size``; ``None``
            desliga (Q78).
    """

    population_size: int = 100
    generations: int = 200
    mutation_chance: float = 0.5
    dominance: str = "weak"
    crossover_rate: float = 1.0
    tournament_size: int = 2
    max_evaluations: int | None = None
    stagnation: int | None = None
    penalty: float | None = None
    bound_gap: float | None = None
    evaluations_per_requirement: int | None = None

    def __post_init__(self) -> None:
        """Recusa números com que o laço não funciona (Q53).

        O torneio sorteia planos diferentes, então a população precisa de pelo
        menos 2, e o torneio, de 2 até a população inteira (Q69). O orçamento
        precisa caber pelo menos a população inicial (Q70). A interface deixa o
        usuário digitar esses números (Q37).

        Raises:
            ValueError: Se ``population_size < 2``, ``generations < 0``,
                ``mutation_chance`` ou ``crossover_rate`` estiverem fora de 0
                a 1, ``dominance`` não for uma regra conhecida,
                ``tournament_size`` estiver fora de 2 a ``population_size``,
                ``max_evaluations`` for menor que ``population_size`` ou
                ``stagnation`` for menor que 1, ``penalty`` não for um número
                finito maior que 0, ``bound_gap`` estiver fora de 0 a 1,
                ``evaluations_per_requirement`` for menor que 1 ou um número
                for ``nan``.
        """
        if self.population_size < 2:
            raise ValueError("a população precisa de pelo menos 2 planos")
        _check_range("o número de gerações", self.generations, 0)
        if not 0 <= self.mutation_chance <= 1:
            raise ValueError("a chance de mutação vai de 0 a 1")
        if self.dominance not in RULES:
            raise ValueError(f"a regra de dominância é uma de {sorted(RULES)}")
        _check_range("a taxa de cruzamento", self.crossover_rate, 0, 1)
        _check_range(
            "o tamanho do torneio", self.tournament_size, 2, self.population_size
        )
        if self.max_evaluations is not None:
            _check_range(
                "o orçamento de avaliações",
                self.max_evaluations,
                self.population_size,
            )
        if self.stagnation is not None:
            _check_range("a estagnação", self.stagnation, 1)
        if self.penalty is not None and not 0 < self.penalty < math.inf:
            raise ValueError(
                "o peso da penalidade precisa ser finito e maior que 0, "
                f"recebeu {self.penalty!r}"
            )
        if self.bound_gap is not None:
            _check_range("a lacuna do limite", self.bound_gap, 0, 1)
        if self.evaluations_per_requirement is not None:
            _check_range(
                "as avaliações por requisito", self.evaluations_per_requirement, 1
            )

    def for_size(self, n: int) -> "GAConfig":
        """Os números do GA para uma instância de ``n`` requisitos (Q78).

        O texto-aula das Aulas 13 a 15 (seção 6.1) dá a cada instância um
        orçamento proporcional ao tamanho. Não sorteia nada, então os padrões
        continuam dando as fronteiras de sempre.

        Args:
            n: Requisitos da instância.

        Returns:
            A própria configuração, sem ``evaluations_per_requirement``; com
            ele, uma cópia com ``max_evaluations = population_size +
            evaluations_per_requirement · n`` e o campo desligado.
        """
        if self.evaluations_per_requirement is None:
            return self
        return replace(
            self,
            max_evaluations=self.population_size + self.evaluations_per_requirement * n,
            evaluations_per_requirement=None,
        )

    def stop_criteria(self) -> list[StopCriterion]:
        """Os critérios de parada ligados, na ordem de prioridade (Q70).

        Quando dois mandam parar juntos, vale o primeiro da lista.

        Returns:
            ``MaxGenerations(generations)``, depois ``MaxEvaluations`` e
            ``Stagnation``, se estiverem ligados.
        """
        criteria: list[StopCriterion] = [MaxGenerations(self.generations)]
        if self.max_evaluations is not None:
            criteria.append(MaxEvaluations(self.max_evaluations))
        if self.stagnation is not None:
            criteria.append(Stagnation(self.stagnation))
        return criteria


def _check_range(
    name: str, value: float, low: float, high: float | None = None
) -> None:
    """Recusa ``value`` fora de ``low`` a ``high`` (Q53).

    Args:
        name: O nome do parâmetro, para a mensagem.
        value: O valor recebido.
        low: O menor valor aceito.
        high: O maior valor aceito; ``None`` não limita por cima.

    Raises:
        ValueError: Se ``value`` estiver fora da faixa.
    """
    # Escrita como "não está na faixa" para recusar também ``nan``, que falha
    # em toda comparação.
    if not (low <= value and (high is None or value <= high)):
        limit = f"de {low} a {high}" if high is not None else f"a partir de {low}"
        raise ValueError(f"{name} vai {limit}, recebeu {value!r}")
