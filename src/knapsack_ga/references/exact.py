"""Gabarito por força bruta para as instâncias pequenas (Q13).

Com ``n <= 20`` existem no máximo ``2**20`` planos, cerca de 1 milhão, então
dá para olhar todos e obter a fronteira exata. Ela mede a distância do GA até
a resposta certa. Para ``n = 50, 100, 200`` a força bruta não alcança, e a
referência passa a ser a melhor fronteira conhecida (Q24).
"""

from itertools import product

from knapsack_ga.pareto import new_archive
from knapsack_ga.problem import Evaluation, Instance, Plan

# Maior tamanho aceito pela força bruta (Q13).
MAX_SIZE = 20


def exact_front(
    instance: Instance, dominance: str = "weak"
) -> tuple[tuple[Plan, Evaluation], ...]:
    """Enumera todos os planos válidos e devolve os não dominados.

    Segue a mesma regra do arquivo: um plano por par ``(S, R)`` (Q22), para
    que GA e gabarito sejam comparáveis ponto a ponto. Com a regra forte
    (Q60) o conjunto é maior, porque empates não eliminam ninguém, e a
    enumeração fica mais lenta: cada plano é comparado com todos os guardados.

    Args:
        instance: Uma instância com até ``MAX_SIZE`` requisitos.
        dominance: ``"weak"`` (padrão, Q32) ou ``"strong"`` (Q60).

    Returns:
        A fronteira exata, com a avaliação de cada plano.

    Raises:
        ValueError: Se a instância tiver mais de ``MAX_SIZE`` requisitos.
    """
    if instance.size > MAX_SIZE:
        raise ValueError(f"a força bruta aceita até {MAX_SIZE} requisitos (Q13)")
    archive = new_archive(dominance)
    for plan in product((0, 1), repeat=instance.size):  # ordem binária
        evaluation = instance.evaluate(plan)
        if evaluation.effort <= instance.capacity:
            archive.update([(plan, evaluation)])
    return archive.plans
