"""O arquivo que guarda a fronteira encontrada, separado da população.

Este módulo guarda os planos não dominados num arquivo separado da população
(Q20, Q22): a escada da dominância fraca (Q55) e o arquivo geral, que serve à
regra forte (Q60). O ``update`` dos dois diz se o arquivo mudou (Q67).
"""

from bisect import bisect_left, bisect_right
from collections.abc import Iterable

from knapsack_ga.pareto.dominance import RULES, Rule
from knapsack_ga.problem import Evaluation, Plan


class Archive:
    """O arquivo: a fronteira de Pareto encontrada até agora (Q20).

    Ele vive separado da população, então nenhum plano bom achado no caminho
    se perde quando os filhos substituem os pais (Q21). Guarda um plano por
    par ``(S, R)``: o primeiro que aparecer fica, e cópias exatas nunca entram
    (Q22). A fronteira tem no máximo um plano por valor de ``S``; com as
    faixas da Q14, ``S`` vai de 0 a ``10 * n``, e o arquivo tem no máximo
    ``10 * n + 1`` planos. Outras faixas do gerador (Q72) mudam esse teto.

    Por dentro, a fronteira é uma escada (Q55): em ordem de risco crescente, a
    satisfação também cresce. Assim, a busca binária (``bisect``) acha em
    poucos passos quem domina um plano novo, sem compará-lo com todos. A
    escada só existe com a dominância fraca; para a forte, ver
    ``PairwiseArchive``.
    """

    def __init__(self) -> None:
        """Começa vazio; o laço o alimenta a cada geração."""
        self._risks: list[int] = []
        self._entries: list[tuple[Plan, Evaluation]] = []

    def update(self, candidates: Iterable[tuple[Plan, Evaluation]]) -> bool:
        """Oferece planos válidos ao arquivo.

        Entra quem não é dominado por ninguém do arquivo e não repete um par
        ``(S, R)`` já guardado. Quem já estava e passou a ser dominado sai.

        Args:
            candidates: Pares (plano, avaliação), todos válidos.

        Returns:
            ``True`` se algum plano entrou. Um plano só sai quando outro entra,
            então isso é o mesmo que "o arquivo mudou" (Q67).
        """
        changed = False
        for plan, evaluation in candidates:
            changed = self._offer(plan, evaluation) or changed
        return changed

    @property
    def plans(self) -> tuple[tuple[Plan, Evaluation], ...]:
        """Os planos não dominados com os dois objetivos de cada um: a saída.

        Vêm em ordem de risco crescente, que é também a de satisfação.
        """
        return tuple(self._entries)

    def _offer(self, plan: Plan, evaluation: Evaluation) -> bool:
        """Coloca um plano na escada, se ninguém dela o dominar nem empatar."""
        below = bisect_right(self._risks, evaluation.risk)
        if (
            below
            and self._entries[below - 1][1].satisfaction >= evaluation.satisfaction
        ):
            return False  # dominado, ou mesmo par (S, R): fica o primeiro (Q22)
        start = bisect_left(self._risks, evaluation.risk)
        end = start
        while (
            end < len(self._entries)
            and self._entries[end][1].satisfaction <= evaluation.satisfaction
        ):
            end += 1  # o plano novo domina este degrau
        self._risks[start:end] = [evaluation.risk]
        self._entries[start:end] = [(plan, evaluation)]
        return True


class PairwiseArchive:
    """Arquivo que serve a qualquer regra: compara o plano novo com todos (Q60).

    A escada do ``Archive`` só vale para a dominância fraca. Com a forte, dois
    planos com a mesma satisfação, ou com o mesmo risco, podem ficar os dois,
    e o conjunto guardado deixa de ser uma escada. Este arquivo faz o óbvio:
    um plano entra se nenhum guardado o domina pela regra, e tira os que ele
    domina. Custa uma comparação por plano guardado, o que basta para as
    instâncias pequenas do experimento (Q61). Como o ``Archive``, guarda um
    plano por par ``(S, R)``, o primeiro que aparecer (Q22).
    """

    def __init__(self, rule: Rule) -> None:
        """Começa vazio, com a regra que decide quem fica.

        Args:
            rule: A regra de dominância, como ``strongly_dominates``.
        """
        self._rule = rule
        self._entries: dict[tuple[int, int], tuple[Plan, Evaluation]] = {}

    def update(self, candidates: Iterable[tuple[Plan, Evaluation]]) -> bool:
        """Oferece planos válidos ao arquivo, como em ``Archive.update``.

        Args:
            candidates: Pares (plano, avaliação), todos válidos.

        Returns:
            ``True`` se algum plano entrou, isto é, se o arquivo mudou (Q67).
        """
        changed = False
        for plan, evaluation in candidates:
            changed = self._offer(plan, evaluation) or changed
        return changed

    @property
    def plans(self) -> tuple[tuple[Plan, Evaluation], ...]:
        """Os planos não dominados pela regra, em ordem de risco e satisfação."""
        entries = self._entries.values()
        return tuple(sorted(entries, key=lambda e: (e[1].risk, e[1].satisfaction)))

    def _offer(self, plan: Plan, evaluation: Evaluation) -> bool:
        """Guarda o plano se nenhum guardado o dominar nem repetir o seu par."""
        key = (evaluation.satisfaction, evaluation.risk)
        kept = [e for _, e in self._entries.values()]
        if key in self._entries or any(self._rule(e, evaluation) for e in kept):
            return False
        self._entries = {
            k: entry
            for k, entry in self._entries.items()
            if not self._rule(evaluation, entry[1])
        }
        self._entries[key] = (plan, evaluation)
        return True


# Qualquer dos dois arquivos: o GA e o gabarito só usam ``update`` e ``plans``.
AnyArchive = Archive | PairwiseArchive


def new_archive(dominance: str = "weak") -> AnyArchive:
    """O arquivo certo para a regra: a escada para a fraca, o geral para a forte.

    Args:
        dominance: ``"weak"`` (padrão, Q32) ou ``"strong"`` (Q60).

    Returns:
        Um arquivo vazio.

    Raises:
        KeyError: Se o nome da regra não estiver em ``RULES``.
    """
    if dominance == "weak":
        return Archive()
    return PairwiseArchive(RULES[dominance])
