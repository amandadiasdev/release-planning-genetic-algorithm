"""Gera as 18 instâncias dos experimentos em ``instances/`` (Q13 a Q16).

Para cada tamanho de ``settings`` e cada um dos três índices, cria o gerador
com a semente da instância, sorteia a instância com
``knapsack_ga.instances.InstanceGenerator`` e grava o JSON com a semente.

Uso: ``python experiments/generate_instances.py``.
"""

import random

from knapsack_ga.instances import InstanceGenerator, save_instance
from settings import INSTANCES_DIR, all_instances, instance_name, instance_seed


def main() -> None:
    """Sorteia e grava as 18 instâncias, uma por par (tamanho, índice)."""
    INSTANCES_DIR.mkdir(exist_ok=True)
    for size, index in all_instances():
        seed = instance_seed(size, index)
        instance = InstanceGenerator().generate(size, random.Random(seed))
        path = INSTANCES_DIR / f"{instance_name(size, index)}.json"
        save_instance(instance, seed, path)
        print(f"{path.name}: n = {size}, C = {instance.capacity}")


if __name__ == "__main__":
    main()
