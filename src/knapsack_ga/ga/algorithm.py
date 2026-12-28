"""O laço do algoritmo genético.

``GeneticAlgorithm`` recebe as peças no construtor e repete as gerações (Q67).
Cada geração segue os passos 3 a 6 da [02]: contar dominadores, formar os
filhos por torneio, cruzamento, mutação e tratamento de inviáveis, substituir os pais e
atualizar o arquivo. Antes de cada geração, o laço pergunta aos critérios de
parada de ``GAConfig`` se deve parar (Q70); por padrão, só o limite de
gerações está ligado, e o laço para depois de 200 (Q19).
A regra de dominância vem de ``GAConfig``, a fraca por padrão (Q32, Q60). Quem
quiser ver a dinâmica do laço, como a interface, passa ``on_generation`` (Q41).
"""

import random
from collections.abc import Callable
from dataclasses import dataclass

from knapsack_ga.ga.config import GAConfig
from knapsack_ga.ga.constraints import ConstraintHandler, PenaltyHandler, RepairHandler
from knapsack_ga.ga.operators import (
    BitFlipMutation,
    OnePointCrossover,
    RandomInitializer,
    TournamentSelection,
)
from knapsack_ga.ga.stopping import GAState, SatisfactionGap, first_reached
from knapsack_ga.pareto import RULES, AnyArchive, dominator_counts, new_archive
from knapsack_ga.problem import Evaluation, Instance, Plan, satisfaction_upper_bound

# Recebe o número da geração (0 é a população inicial), a população e o arquivo.
GenerationObserver = Callable[[int, list[Plan], AnyArchive], None]


@dataclass(frozen=True)
class GAResult:
    """O que uma execução do GA devolve: o arquivo e como o laço andou (Q67).

    Attributes:
        archive: O arquivo com a fronteira encontrada (Q20).
        generations_run: Gerações feitas depois da população inicial.
        evaluations: Planos avaliados, da população inicial até a última
            geração.
        last_change_generation: Última geração em que o arquivo mudou; 0 se
            só a população inicial o mudou.
        stop_reason: O ``name`` do critério que parou o laço (Q70):
            ``"generations"`` (Q19), ``"evaluations"``, ``"stagnation"`` ou
            ``"bound_gap"`` (Q76).
        archive_sizes: Tamanho do arquivo depois de cada geração, da 0 até a
            última.
        infeasible_counts: Planos inválidos em cada população, da inicial até
            a última (Q71).
    """

    archive: AnyArchive
    generations_run: int
    evaluations: int
    last_change_generation: int
    stop_reason: str
    archive_sizes: tuple[int, ...]
    infeasible_counts: tuple[int, ...]


class GeneticAlgorithm:
    """O GA como objeto: os números de ``GAConfig`` e as peças trocáveis (Q67).

    A peça omitida no construtor é criada a partir de ``config``. Trocar uma
    peça, como num teste, não exige mexer no laço.

    Attributes:
        config: Os números do GA e a regra de dominância.
        initializer: Cria a população inicial (Q18).
        selection: Escolhe os pais (Q8).
        crossover: Cruza dois pais (Q10).
        mutation: Muta cada filho (Q11).
        handler: Repara ou penaliza planos que estouram as horas (Q71).
    """

    def __init__(
        self,
        config: GAConfig | None = None,
        *,
        initializer: RandomInitializer | None = None,
        selection: TournamentSelection | None = None,
        crossover: OnePointCrossover | None = None,
        mutation: BitFlipMutation | None = None,
        handler: ConstraintHandler | None = None,
    ) -> None:
        """Guarda os números e monta as peças que faltarem.

        Args:
            config: Os números do GA; ``GAConfig()`` se omitido.
            initializer: Peça da população inicial.
            selection: Peça de seleção.
            crossover: Peça de cruzamento.
            mutation: Peça de mutação; por padrão, com a chance de
                ``config.mutation_chance``.
            handler: Tratamento de inviáveis, usado também pela população inicial.
        """
        self.config = config or GAConfig()
        self.handler = handler or self._default_handler()
        self.initializer = initializer or RandomInitializer(self.handler)
        self.selection = selection or TournamentSelection(self.config.tournament_size)
        self.crossover = crossover or OnePointCrossover(self.config.crossover_rate)
        self.mutation = mutation or BitFlipMutation(self.config.mutation_chance)

    def _default_handler(self) -> ConstraintHandler:
        """Monta reparo ou penalidade a partir da configuração (Q71)."""
        if self.config.penalty is None:
            return RepairHandler()
        return PenaltyHandler(self.config.penalty)

    def run(
        self,
        instance: Instance,
        rng: random.Random,
        on_generation: GenerationObserver | None = None,
    ) -> GAResult:
        """Executa o laço completo da [02] e entrega o resultado (passos 1 a 7).

        Os filhos substituem os pais por inteiro, sem elitismo (Q21): o arquivo
        já protege a resposta, e elitismo com contagem de dominadores poderia
        encher a população de cópias. Pela Q29, o elitismo só seria testado se
        o GA não superasse a busca aleatória nas instâncias pequenas. O arquivo
        segue a regra de ``config.dominance`` (Q60).

        Antes de cada geração, inclusive a primeira depois da população
        inicial, o laço monta um ``GAState`` e para no primeiro critério de
        ``config.stop_criteria()`` que mandar parar (Q70). Com
        ``config.bound_gap``, o limite superior da relaxação é calculado uma
        vez, em tempo polinomial, e o critério ``SatisfactionGap`` entra no
        fim da lista (Q76). Os critérios não sorteiam nada, então os sorteios
        das gerações que rodam são os de sempre.

        Args:
            instance: Os requisitos e a capacidade.
            rng: Gerador de números aleatórios com semente; a semente
                identifica a execução.
            on_generation: Chamada no fim de cada geração, inclusive a 0, com
                a população e o arquivo (Q41). Os experimentos não a usam; a
                API usa para montar o histórico. Ela só observa: o sorteio não
                muda.

        Returns:
            O arquivo com a fronteira encontrada (Q20) e os números do laço.
        """
        config = self.config
        # O orçamento por requisito vira um número para esta instância (Q78).
        criteria = config.for_size(instance.size).stop_criteria()
        if config.bound_gap is not None:
            criteria.append(
                SatisfactionGap(config.bound_gap, satisfaction_upper_bound(instance))
            )
        population = self.initializer.create(instance, config.population_size, rng)
        archive = new_archive(config.dominance)
        generation, last_change, sizes, infeasible_counts = 0, 0, [], []
        while True:
            changed, plans, infeasible = self._update_archive(
                instance, population, archive
            )
            infeasible_counts.append(infeasible)
            if changed:
                last_change = generation
            sizes.append(len(plans))
            self._notify(on_generation, generation, population, archive)
            state = self._state(config, generation, last_change, plans)
            reason = first_reached(criteria, state)
            if reason is not None:
                break
            generation += 1
            population = self.next_generation(instance, population, rng)
        return GAResult(
            archive=archive,
            generations_run=generation,
            evaluations=state.evaluations,
            last_change_generation=last_change,
            stop_reason=reason,
            archive_sizes=tuple(sizes),
            infeasible_counts=tuple(infeasible_counts),
        )

    def _update_archive(
        self, instance: Instance, population: list[Plan], archive: AnyArchive
    ) -> tuple[bool, list[tuple[Plan, Evaluation]], int]:
        """Atualiza o arquivo somente com planos válidos e conta os demais (Q71)."""
        infeasible = sum(not instance.is_valid(plan) for plan in population)
        valid = (plan for plan in population if instance.is_valid(plan))
        changed = archive.update((plan, instance.evaluate(plan)) for plan in valid)
        return changed, archive.plans, infeasible

    def _notify(
        self,
        observer: GenerationObserver | None,
        generation: int,
        population: list[Plan],
        archive: AnyArchive,
    ) -> None:
        """Chama o observador opcional sem alterar os sorteios (Q41)."""
        if observer:
            observer(generation, population, archive)

    def _state(
        self,
        config: GAConfig,
        generation: int,
        last_change: int,
        plans: list[tuple[Plan, Evaluation]],
    ) -> GAState:
        """Resume a população atual para os critérios de parada (Q70)."""
        satisfactions = [evaluation.satisfaction for _, evaluation in plans]
        return GAState(
            generation=generation,
            evaluations=config.population_size * (generation + 1),
            population_size=config.population_size,
            last_change_generation=last_change,
            best_satisfaction=max(satisfactions, default=0),
        )

    def next_generation(
        self, instance: Instance, population: list[Plan], rng: random.Random
    ) -> list[Plan]:
        """Cria os filhos de uma geração (passos 3 a 5 do laço).

        Conta os dominadores de cada plano pela regra escolhida (Q8, Q60), faz
        um torneio para o pai e outro para a mãe, cruza (Q10), muta (Q11) e
        trata (Q71) cada filho, até ter tantos filhos quanto a população.

        Args:
            instance: Os requisitos e a capacidade.
            population: Os pais.
            rng: Gerador de números aleatórios com semente.

        Returns:
            Os filhos, em quantidade igual à de pais. No modo de reparo, todos
            são válidos; no de penalidade, podem permanecer inviáveis (Q71).
        """
        evaluations = [
            self.handler.selection_evaluation(instance, plan) for plan in population
        ]
        counts = dominator_counts(evaluations, RULES[self.config.dominance])
        children: list[Plan] = []
        while len(children) < len(population):
            dad = self.selection.select(population, counts, rng)
            mom = self.selection.select(population, counts, rng)
            for child in self.crossover.cross(dad, mom, rng):
                child = self.mutation.mutate(child, rng)
                children.append(self.handler.fix(instance, child, rng))
        return children[: len(population)]  # população ímpar: sobra um filho


def run_ga(
    instance: Instance,
    config: GAConfig,
    rng: random.Random,
    on_generation: GenerationObserver | None = None,
) -> AnyArchive:
    """Fachada de ``GeneticAlgorithm`` que devolve só o arquivo (Q67).

    A API, a linha de comando e os scripts dos experimentos só precisam da
    fronteira, então continuam chamando esta função.

    Args:
        instance: Os requisitos e a capacidade.
        config: Os números do GA.
        rng: Gerador de números aleatórios com semente.
        on_generation: Observador de cada geração (Q41).

    Returns:
        O arquivo com a fronteira encontrada (Q20).
    """
    return GeneticAlgorithm(config).run(instance, rng, on_generation).archive
