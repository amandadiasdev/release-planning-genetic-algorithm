"""O algoritmo genético: os parâmetros, o laço das gerações e os operadores.

Guarda os números do GA e a regra de dominância (Q53, Q60, Q62), repete as
gerações trocando os pais pelos filhos (Q19, Q21), deixa observar cada geração
(Q41) e mexe nos planos com população inicial, torneio, cruzamento, mutação e
reparo (Q8 a Q12, Q18). O GA é um objeto que recebe essas peças no
construtor (Q67). A taxa de cruzamento (Q68), o tamanho do torneio (Q69) e os
critérios de parada (Q70) são parâmetros. Os planos inviáveis são reparados
ou, com penalidade, ficam na população e perdem na seleção (Q71). O laço
pode parar perto do limite superior da relaxação (Q76). Ver a seção desta
pasta em ``context.md``.
"""

from knapsack_ga.ga.algorithm import (
    GAResult,
    GenerationObserver,
    GeneticAlgorithm,
    run_ga,
)
from knapsack_ga.ga.config import GAConfig
from knapsack_ga.ga.constraints import (
    ConstraintHandler,
    PenaltyHandler,
    RandomRepair,
    RepairHandler,
)
from knapsack_ga.ga.operators import (
    BitFlipMutation,
    OnePointCrossover,
    RandomInitializer,
    TournamentSelection,
)
from knapsack_ga.ga.stopping import (
    GAState,
    MaxEvaluations,
    MaxGenerations,
    SatisfactionGap,
    Stagnation,
    StopCriterion,
    first_reached,
)

__all__ = [
    "GAConfig",
    "GeneticAlgorithm",
    "GAResult",
    "GenerationObserver",
    "run_ga",
    "RandomInitializer",
    "TournamentSelection",
    "OnePointCrossover",
    "BitFlipMutation",
    "RandomRepair",
    "ConstraintHandler",
    "RepairHandler",
    "PenaltyHandler",
    "GAState",
    "StopCriterion",
    "MaxGenerations",
    "SatisfactionGap",
    "MaxEvaluations",
    "Stagnation",
    "first_reached",
]
