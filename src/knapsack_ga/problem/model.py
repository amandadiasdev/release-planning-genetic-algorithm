"""Camada 1 da modelagem: parâmetros, variável de decisão e objetivos.

Traduz o modelo matemático da [02] para Python, com os nomes do ``context.md``:
``Requirement`` (requisito), ``Instance`` (instância) e ``Plan`` (plano, o
vetor ``x``). Todas as contas usam inteiros (Q1, Q2). ``Instance`` também
avalia e valida os planos (Q67).
"""

from dataclasses import dataclass

# O vetor de decisão x como tupla de bits: 1 entra, 0 fica fora (Q7).
# A posição i da tupla guarda o requisito i + 1 do modelo, porque a lista do
# código começa em 0 (Q3).
Plan = tuple[int, ...]


@dataclass(frozen=True)
class Requirement:
    """Um requisito candidato à próxima versão do software.

    Attributes:
        effort: Esforço em horas, inteiro ``>= 1`` (Q1).
        satisfaction: Satisfação esperada dos clientes, inteiro ``>= 1`` (Q2).
        risk: Risco técnico, inteiro ``>= 1`` (Q2).
    """

    effort: int
    satisfaction: int
    risk: int

    def __post_init__(self) -> None:
        """Recusa valores que não sejam inteiros ``>= 1``.

        Horas cheias evitam erro de ponto flutuante (Q1), e nota 0 seria um
        caso estranho, como "sem risco nenhum" (Q2).

        Raises:
            ValueError: Se algum valor não for inteiro ou for menor que 1.
        """
        for name in ("effort", "satisfaction", "risk"):
            _require_positive_int(name, getattr(self, name))


@dataclass(frozen=True)
class Evaluation:
    """As três somas de um plano: horas usadas, satisfação e risco.

    ``satisfaction`` é ``S(x)``, a maximizar; ``risk`` é ``R(x)``, a minimizar;
    ``effort`` é a soma das horas, usada só na restrição. Os objetivos podem ser
    ``float`` apenas na avaliação penalizada usada na seleção (Q71);
    ``Instance.evaluate`` sempre devolve inteiros.

    Attributes:
        effort: ``soma(e_i * x_i)``.
        satisfaction: ``S(x) = soma(s_i * x_i)``.
        risk: ``R(x) = soma(r_i * x_i)``.
    """

    effort: int
    satisfaction: int | float
    risk: int | float


@dataclass(frozen=True)
class Instance:
    """Um caso do problema: a lista de requisitos e as horas da equipe.

    Attributes:
        requirements: Os ``n`` requisitos. A posição 0 guarda o requisito 1 do
            modelo (Q3).
        capacity: Horas disponíveis da equipe, ``C``, inteiro ``>= 1`` (Q1).
    """

    requirements: tuple[Requirement, ...]
    capacity: int

    def __post_init__(self) -> None:
        """Confere as premissas da modelagem.

        Todo requisito cabe sozinho, ``e_i <= C`` (Q5), e a lista inteira não
        cabe, ``soma(e_i) > C`` (Q6). Sem a Q6, a capacidade não teria papel.

        Raises:
            ValueError: Se ``capacity < 1`` ou se uma premissa falhar.
        """
        _require_positive_int("capacity", self.capacity)
        efforts = [r.effort for r in self.requirements]
        if not efforts or max(efforts) > self.capacity:
            raise ValueError("todo requisito precisa caber sozinho (Q5)")
        if sum(efforts) <= self.capacity:
            raise ValueError("a lista inteira não pode caber (Q6)")

    @property
    def size(self) -> int:
        """Quantidade ``n`` de requisitos, que é o tamanho de um plano (Q7)."""
        return len(self.requirements)

    def evaluate(self, plan: Plan) -> Evaluation:
        """Calcula as três somas de um plano.

        Args:
            plan: O vetor de bits, com ``size`` posições.

        Returns:
            As somas de esforço, satisfação e risco dos requisitos com bit 1.
        """
        chosen = [r for r, bit in zip(self.requirements, plan, strict=True) if bit]
        return Evaluation(
            effort=sum(r.effort for r in chosen),
            satisfaction=sum(r.satisfaction for r in chosen),
            risk=sum(r.risk for r in chosen),
        )

    def is_valid(self, plan: Plan) -> bool:
        """Diz se o plano cabe nas horas da equipe.

        A única restrição do modelo é ``soma(e_i * x_i) <= C``. O plano vazio é
        válido e sempre aparece na fronteira com ``(S, R) = (0, 0)`` (Q4).

        Args:
            plan: O vetor de bits.

        Returns:
            ``True`` quando o esforço do plano não passa da capacidade.
        """
        return self.evaluate(plan).effort <= self.capacity


def _require_positive_int(name: str, value: object) -> None:
    """Recusa o que não for um inteiro ``>= 1`` (Q1, Q2).

    ``bool`` é recusado de propósito: em Python, ``True`` também é ``int``.

    Raises:
        ValueError: Se ``value`` não for ``int`` ou for menor que 1.
    """
    if type(value) is not int or value < 1:
        raise ValueError(f"{name} precisa ser um inteiro >= 1, recebeu {value!r}")
