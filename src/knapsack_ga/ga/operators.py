"""Camada 2 da modelagem: as peças do GA que mexem nos planos.

Cada classe é uma decisão da [02]: população inicial (Q18), seleção (Q8),
com o tamanho do torneio da Q69, cruzamento (Q10), com a taxa da Q68, e mutação
(Q11). O reparo e a penalidade ficam em ``constraints.py`` (Q71). Cada peça é
um objeto imutável que guarda os seus parâmetros, e o GA a recebe no construtor
(Q67). Todos os métodos recebem o gerador ``rng`` para que a mesma semente
repita a mesma execução.
"""

import random
from collections.abc import Sequence
from dataclasses import dataclass, field

from knapsack_ga.ga.constraints import ConstraintHandler, RepairHandler
from knapsack_ga.problem import Instance, Plan


@dataclass(frozen=True)
class RandomInitializer:
    """População inicial com densidade sorteada por plano (Q18).

    Attributes:
        handler: O tratamento aplicado a cada plano sorteado (Q9, Q71).
    """

    handler: ConstraintHandler = field(default_factory=RepairHandler)

    def create(self, instance: Instance, size: int, rng: random.Random) -> list[Plan]:
        """Sorteia a população inicial e trata cada plano (passo 1 do laço).

        Cada plano sorteia a sua própria chance ``p`` entre 0 e 1, e cada bit
        vale 1 com chance ``p`` (Q18). Com chance fixa de 50 %, quase todos os
        planos teriam metade dos requisitos; com ``p`` sorteado, a população
        começa espalhada pela fronteira toda.

        Args:
            instance: Os requisitos e a capacidade.
            size: Quantidade de planos.
            rng: Gerador de números aleatórios com semente.

        Returns:
            ``size`` planos, todos válidos no modo de reparo (Q9, Q71).
        """
        population = []
        for _ in range(size):
            chance = rng.random()
            plan = tuple(int(rng.random() < chance) for _ in range(instance.size))
            population.append(self.handler.fix(instance, plan, rng))
        return population


@dataclass(frozen=True)
class TournamentSelection:
    """Torneio: vence o plano com menos dominadores (Q8).

    Attributes:
        size: Quantos planos diferentes disputam cada torneio (2 na
            parametrização, Q69).
    """

    size: int = 2

    def __post_init__(self) -> None:
        """Recusa um torneio com menos de dois planos (Q69).

        Raises:
            ValueError: Se ``size < 2``.
        """
        if self.size < 2:
            raise ValueError("o torneio precisa de pelo menos 2 planos")

    def select(
        self, population: Sequence[Plan], counts: Sequence[int], rng: random.Random
    ) -> Plan:
        """Escolhe um pai por torneio entre ``size`` planos sorteados (Q8, Q69).

        Vence o que tem menos dominadores; empate é decidido por sorteio. É o
        torneio da aula com "menos dominadores" no lugar de "maior nota". Com
        ``size = 2``, os sorteios são os de antes da Q69: o empate usa um
        ``rng.random()``, e ``int(r * 2)`` vale 0 quando ``r < 0,5``.

        Args:
            population: Os planos da geração atual.
            counts: Quantos dominadores cada plano tem, na mesma ordem.
            rng: Gerador de números aleatórios com semente.

        Returns:
            O plano vencedor.
        """
        indices = rng.sample(range(len(population)), self.size)
        best = min(counts[i] for i in indices)
        tied = [i for i in indices if counts[i] == best]
        if len(tied) == 1:
            return population[tied[0]]
        return population[tied[int(rng.random() * len(tied))]]


@dataclass(frozen=True)
class OnePointCrossover:
    """Cruzamento de um ponto, com a taxa da Q68 (Q10).

    Attributes:
        rate: Chance de um par de pais ser cruzado (1, isto é, sempre, na
            parametrização, Q68).
    """

    rate: float = 1.0

    def __post_init__(self) -> None:
        """Recusa uma taxa fora de 0 a 1 (Q68).

        Raises:
            ValueError: Se ``rate`` estiver fora de 0 a 1.
        """
        if not 0 <= self.rate <= 1:
            raise ValueError("a taxa de cruzamento vai de 0 a 1")

    def cross(
        self, parent_a: Plan, parent_b: Plan, rng: random.Random
    ) -> tuple[Plan, Plan]:
        """Cruza dois pais num ponto de corte sorteado (Q10, Q68).

        O primeiro filho leva o começo de ``parent_a`` e o fim de ``parent_b``;
        o segundo, o contrário. Como cada vetor de bits é um plano diferente,
        os pedaços combinados continuam fazendo sentido (Q7). Com chance
        ``1 - rate``, os pais passam sem corte. Com ``rate = 1``, nenhum
        sorteio novo acontece, e o resultado é o de antes da Q68.

        Args:
            parent_a: Primeiro pai.
            parent_b: Segundo pai, com o mesmo tamanho.
            rng: Gerador de números aleatórios com semente.

        Returns:
            Os dois filhos.
        """
        if self.rate < 1 and rng.random() >= self.rate:
            return parent_a, parent_b
        cut = rng.randint(1, len(parent_a) - 1)  # cada filho leva algo de cada pai
        return (
            parent_a[:cut] + parent_b[cut:],
            parent_b[:cut] + parent_a[cut:],
        )


@dataclass(frozen=True)
class BitFlipMutation:
    """Mutação que inverte um único bit sorteado (Q11).

    Attributes:
        rate: Chance de a mutação acontecer em cada filho (50 % na
            parametrização).
    """

    rate: float = 0.5

    def __post_init__(self) -> None:
        """Recusa uma chance fora de 0 a 1.

        Raises:
            ValueError: Se ``rate`` estiver fora de 0 a 1.
        """
        if not 0 <= self.rate <= 1:
            raise ValueError("a chance de mutação vai de 0 a 1")

    def mutate(self, plan: Plan, rng: random.Random) -> Plan:
        """Com a chance ``rate``, inverte um único bit sorteado (Q11).

        É o "mudar o valor de um gene" da aula. Trocar dois bits de lugar
        nunca mudaria a quantidade de requisitos, e parte da fronteira ficaria
        fora de alcance.

        Args:
            plan: O plano a mutar.
            rng: Gerador de números aleatórios com semente.

        Returns:
            O plano com um bit invertido, ou igual ao original.
        """
        if rng.random() >= self.rate:
            return plan
        position = rng.randrange(len(plan))
        return plan[:position] + (1 - plan[position],) + plan[position + 1 :]
