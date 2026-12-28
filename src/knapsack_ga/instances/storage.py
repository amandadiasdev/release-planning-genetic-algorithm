"""Leitura e gravação das instâncias em JSON, com a semente de cada uma (Q16)."""

import json
from pathlib import Path

from knapsack_ga.problem import Instance, Requirement


def save_instance(instance: Instance, seed: int, path: Path) -> None:
    """Grava a instância e a sua semente em JSON, com LF em qualquer sistema (Q86).

    Args:
        instance: A instância gerada.
        seed: A semente usada, para recriar a instância depois (Q16).
        path: Caminho do arquivo ``.json``.
    """
    data = {
        "seed": seed,
        "capacity": instance.capacity,
        "requirements": [
            {"effort": r.effort, "satisfaction": r.satisfaction, "risk": r.risk}
            for r in instance.requirements
        ],
    }
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8", newline="\n")


def load_instance(path: Path) -> Instance:
    """Lê uma instância gravada por ``save_instance``.

    Args:
        path: Caminho do arquivo ``.json``.

    Returns:
        A instância gravada.
    """
    data = json.loads(path.read_text(encoding="utf-8"))
    requirements = tuple(Requirement(**r) for r in data["requirements"])
    return Instance(requirements, data["capacity"])
