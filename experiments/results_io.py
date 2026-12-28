"""Leitura e gravação das fronteiras em CSV.

Cada execução grava o seu arquivo (Q20) com uma linha por plano: o vetor de
bits, o esforço, a satisfação e o risco. Os scripts de comparação e de
relatório leem esses CSV em vez de rodar o GA de novo.
"""

import csv
from collections.abc import Iterable, Sequence
from pathlib import Path

from knapsack_ga.problem import Evaluation, Plan

FRONT_HEADER = ("bits", "effort", "satisfaction", "risk")


def write_front(path: Path, plans: Iterable[tuple[Plan, Evaluation]]) -> None:
    """Grava uma fronteira em CSV, um plano por linha.

    Args:
        path: Caminho do arquivo ``.csv``.
        plans: Pares (plano, avaliação), como os do arquivo do GA.
    """
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(FRONT_HEADER)
        for plan, e in plans:
            bits = "".join(str(bit) for bit in plan)
            writer.writerow([bits, e.effort, e.satisfaction, e.risk])


def read_front(path: Path) -> list[tuple[Plan, Evaluation]]:
    """Lê uma fronteira gravada por ``write_front``.

    Args:
        path: Caminho do arquivo ``.csv``.

    Returns:
        Os pares (plano, avaliação) na ordem do arquivo.
    """
    with path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    return [
        (
            tuple(int(bit) for bit in row["bits"]),
            Evaluation(int(row["effort"]), int(row["satisfaction"]), int(row["risk"])),
        )
        for row in rows
    ]


def write_rows(path: Path, header: Sequence[str], rows: Iterable[Sequence]) -> None:
    """Grava uma tabela em CSV, como ``runs.csv`` ou ``comparison.csv``.

    Args:
        path: Caminho do arquivo ``.csv``.
        header: Os nomes das colunas.
        rows: Uma sequência de valores por linha, na ordem de ``header``.
    """
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(header)
        writer.writerows(rows)


def read_rows(path: Path) -> list[dict[str, str]]:
    """Lê uma tabela gravada por ``write_rows``, uma linha por dicionário.

    Args:
        path: Caminho do arquivo ``.csv``.

    Returns:
        As linhas, com os valores como texto.
    """
    with path.open(newline="", encoding="utf-8") as file:
        return list(csv.DictReader(file))
