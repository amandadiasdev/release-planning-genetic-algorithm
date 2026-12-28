"""Gerador com semente e parâmetros validados, sem mudar os padrões. Ver Q72.

Os esforços são sorteados antes das satisfações e dos desvios de risco,
preservando a sequência aleatória da entrega (Q14 a Q16).
"""

import math
import random
from dataclasses import asdict, dataclass, fields

from knapsack_ga.problem import Instance, Requirement


def validate_range(name: str, value: object, minimum: int | None = None) -> None:
    """Confere um par ordenado de inteiros e seu mínimo permitido. Ver Q72."""
    if not isinstance(value, tuple) or len(value) != 2:
        raise ValueError(f"{name} precisa ser um par de inteiros")
    if any(type(v) is not int for v in value):
        raise ValueError(f"{name} precisa ser um par de inteiros")
    if value[0] > value[1]:
        raise ValueError(f"{name}: mínimo não pode superar o máximo")
    if minimum is not None and value[0] < minimum:
        raise ValueError(f"{name}: mínimo precisa ser >= {minimum}")


@dataclass(frozen=True)
class GeneratorSpec:
    """Faixas e limite de tentativas do gerador de instâncias. Ver Q72.

    Attributes:
        effort_range: Horas por requisito, inclusive os extremos.
        satisfaction_range: Notas de satisfação, inclusive os extremos.
        risk_range: Limites para cortar o risco calculado.
        risk_shift_range: Desvio somado à satisfação para obter o risco.
        capacity_ratio: Fração da soma dos esforços disponível à equipe.
        max_attempts: Máximo de sorteios de uma lista de esforços.
    """

    effort_range: tuple[int, int] = (1, 20)
    satisfaction_range: tuple[int, int] = (1, 10)
    risk_range: tuple[int, int] = (1, 10)
    risk_shift_range: tuple[int, int] = (-2, 2)
    capacity_ratio: float = 0.5
    max_attempts: int = 1000

    def __post_init__(self) -> None:
        """Recusa faixas e limites inválidos antes de qualquer sorteio. Ver Q72."""
        for name in ("effort_range", "satisfaction_range", "risk_range"):
            validate_range(name, getattr(self, name), minimum=1)
        validate_range("risk_shift_range", self.risk_shift_range)
        if type(self.capacity_ratio) not in (int, float):
            raise ValueError("capacity_ratio precisa ser um número entre 0 e 1")
        if not 0 < self.capacity_ratio < 1:
            raise ValueError("capacity_ratio precisa estar entre 0 e 1, sem extremos")
        if type(self.max_attempts) is not int or self.max_attempts < 1:
            raise ValueError("max_attempts precisa ser um inteiro >= 1")

    def to_dict(self) -> dict:
        """Devolve os parâmetros com as faixas como listas para JSON. Ver Q72."""
        data = asdict(self)
        return {k: list(v) if isinstance(v, tuple) else v for k, v in data.items()}

    @classmethod
    def from_dict(cls, data: dict) -> "GeneratorSpec":
        """Preenche os padrões e recusa chaves desconhecidas. Ver Q72.

        Raises:
            ValueError: Se o objeto, suas chaves ou os parâmetros forem inválidos.
        """
        if not isinstance(data, dict):
            raise ValueError("gerador precisa ser um objeto")
        unknown = set(data) - {field.name for field in fields(cls)}
        if unknown:
            names = ", ".join(sorted(str(key) for key in unknown))
            raise ValueError(f"chave desconhecida no gerador: {names}")
        values = {k: tuple(v) if isinstance(v, list) else v for k, v in data.items()}
        return cls(**values)


class InstanceGenerator:
    """Sorteia instâncias respeitando Q5 e Q6, com tentativas limitadas. Ver Q72."""

    def __init__(self, spec: GeneratorSpec | None = None) -> None:
        """Usa os números da entrega quando não recebe uma especificação. Ver Q72."""
        self._spec = GeneratorSpec() if spec is None else spec

    @property
    def spec(self) -> GeneratorSpec:
        """Os parâmetros imutáveis usados em cada geração. Ver Q72."""
        return self._spec

    def generate(self, size: int, rng: random.Random) -> Instance:
        """Sorteia esforços, depois satisfação e desvio, nessa ordem. Ver Q72.

        Args:
            size: Número inteiro de requisitos, no mínimo 2 (Q54).
            rng: Gerador criado com a semente da instância (Q16).

        Raises:
            ValueError: Se o tamanho for inválido ou esgotar as tentativas.
        """
        if type(size) is not int or size < 2:
            raise ValueError("uma instância precisa de pelo menos 2 requisitos")
        efforts, capacity = self._draw_efforts(size, rng)
        requirements = []
        for effort in efforts:
            satisfaction = rng.randint(*self.spec.satisfaction_range)
            risk = satisfaction + rng.randint(*self.spec.risk_shift_range)
            risk = min(max(risk, self.spec.risk_range[0]), self.spec.risk_range[1])
            requirements.append(Requirement(effort, satisfaction, risk))
        return Instance(tuple(requirements), capacity)

    def _draw_efforts(self, size: int, rng: random.Random) -> tuple[list[int], int]:
        """Sorteia listas inteiras de esforços até uma respeitar Q5. Ver Q72."""
        for _ in range(self.spec.max_attempts):
            efforts = [rng.randint(*self.spec.effort_range) for _ in range(size)]
            capacity = math.floor(self.spec.capacity_ratio * sum(efforts))
            if max(efforts) <= capacity:
                return efforts, capacity
        raise ValueError(
            f"nenhuma instância válida em {self.spec.max_attempts} tentativas: "
            "aumente capacity_ratio ou o número de requisitos"
        )
