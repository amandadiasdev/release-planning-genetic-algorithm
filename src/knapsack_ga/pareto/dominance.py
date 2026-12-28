"""Dominância de Pareto: as duas regras da aula e a contagem de dominadores.

Com dois objetivos não existe nota única. Um plano domina outro quando é igual
ou melhor nos dois objetivos e melhor em pelo menos um: a dominância fraca da
aula, também chamada dominância de Pareto (Q32). A dominância forte, melhor nos
dois, existe para o experimento que compara as duas regras (Q60). Este módulo
compara planos por dominância (Q8).
"""

from collections.abc import Callable, Sequence

from knapsack_ga.problem import Evaluation

# Uma regra de dominância: diz se a primeira avaliação domina a segunda.
Rule = Callable[[Evaluation, Evaluation], bool]


def dominates(a: Evaluation, b: Evaluation) -> bool:
    """Diz se o plano avaliado ``a`` domina ``b`` (dominância fraca, Q32).

    ``a`` domina ``b`` quando ``S(a) >= S(b)`` e ``R(a) <= R(b)``, com pelo
    menos uma desigualdade estrita. O sinal muda entre os dois porque a
    satisfação é maximizada e o risco é minimizado. Dois planos com o mesmo par
    ``(S, R)`` não se dominam. É a regra do GA; a forte, em
    ``strongly_dominates``, entra só para comparar as duas (Q60, Q89).

    Args:
        a: Avaliação do primeiro plano.
        b: Avaliação do segundo plano.

    Returns:
        ``True`` quando ``a`` domina ``b``.
    """
    not_worse = a.satisfaction >= b.satisfaction and a.risk <= b.risk
    better = a.satisfaction > b.satisfaction or a.risk < b.risk
    return not_worse and better


def strongly_dominates(a: Evaluation, b: Evaluation) -> bool:
    """Diz se ``a`` domina ``b`` pela dominância forte da aula (Q60).

    ``a`` domina ``b`` quando é melhor nos dois objetivos: ``S(a) > S(b)`` e
    ``R(a) < R(b)``. Um empate em qualquer objetivo já impede a dominância:
    B+C ``(6, 3)`` não domina A ``(6, 5)`` por esta regra, embora domine pela
    fraca. Toda dominância forte é também fraca; o contrário não vale.

    Args:
        a: Avaliação do primeiro plano.
        b: Avaliação do segundo plano.

    Returns:
        ``True`` quando ``a`` é melhor que ``b`` nos dois objetivos.
    """
    return a.satisfaction > b.satisfaction and a.risk < b.risk


# As duas regras da aula, pelo nome usado em ``GAConfig.dominance`` (Q60).
RULES: dict[str, Rule] = {"weak": dominates, "strong": strongly_dominates}


def dominator_counts(
    evaluations: Sequence[Evaluation], rule: Rule = dominates
) -> list[int]:
    """Conta, para cada plano, quantos outros da população o dominam (Q8).

    Esse número único por plano permite o torneio da aula: menos dominadores
    é melhor, e 0 significa não dominado dentro da população.

    Args:
        evaluations: As avaliações dos planos da população, na mesma ordem.
        rule: A regra de dominância; a fraca por padrão (Q32, Q60).

    Returns:
        Uma contagem por plano, na ordem de ``evaluations``.
    """
    return [sum(rule(other, e) for other in evaluations) for e in evaluations]
