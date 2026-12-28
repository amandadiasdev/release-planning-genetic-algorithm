"""Gerar, ler e gravar as instâncias do problema, cada uma com a sua semente.

Sorteia instâncias com as faixas da modelagem (Q13 a Q15), recusa menos de 2
requisitos (Q54) e limita as tentativas com faixas configuráveis (Q72).
Grava JSONs individuais (Q16) e conjuntos JSONL verificáveis (Q73).
Ver ``context.md``.
"""

from knapsack_ga.instances.generator import GeneratorSpec, InstanceGenerator
from knapsack_ga.instances.jsonl import InstanceRecord, InstanceSet, InstanceSetSpec
from knapsack_ga.instances.storage import load_instance, save_instance

__all__ = [
    "GeneratorSpec",
    "InstanceGenerator",
    "save_instance",
    "load_instance",
    "InstanceRecord",
    "InstanceSet",
    "InstanceSetSpec",
]
