"""Roda o GA e a busca aleatória nas 18 instâncias, 10 vezes cada (Q19, Q25).

Cada execução tem a sua semente (parametrização); a execução ``k`` da busca
aleatória usa a mesma semente da execução ``k`` do GA. Para cada uma, o script
grava a fronteira em ``results/fronts/<instância>_<algoritmo>_run<k>.csv``
(Q20, Q65) e acrescenta uma linha em ``results/runs.csv`` com o tamanho do
arquivo e o tempo medido só em volta do algoritmo (Q27). São 18 × 10 = 180
execuções de cada algoritmo, cada uma avaliando 100 + 200 × 100 = 20.100 planos.

Nas 9 instâncias pequenas, roda também a força bruta 3 vezes, só para medir o
tempo (Q27), e grava a fronteira exata em
``results/fronts/<instância>_exact.csv`` (Q57).

Uso: ``python experiments/run_experiments.py``, depois de gerar as instâncias.
"""

import random
import time
from collections.abc import Callable

from knapsack_ga.ga import GAConfig, run_ga
from knapsack_ga.instances import load_instance
from knapsack_ga.pareto import Archive
from knapsack_ga.problem import Instance
from knapsack_ga.references import exact_front
from random_search import random_search
from results_io import write_front, write_rows
from settings import (
    EXACT_TIMINGS,
    FRONTS_DIR,
    GA_CONFIG,
    INSTANCES_DIR,
    RANDOM_SEARCH_BUDGET,
    RESULTS_DIR,
    RUNS_PER_INSTANCE,
    SIZES_WITH_EXACT,
    all_instances,
    instance_name,
    run_seed,
)

RUNS_HEADER = ("instance", "n", "algorithm", "run", "seed", "archive_size", "seconds")
EXACT_HEADER = ("instance", "n", "exact_size", "measurement", "seconds")


def run_once(instance: Instance, config: GAConfig, seed: int) -> Archive:
    """Executa o GA uma vez, com a semente dada, e devolve o arquivo.

    Args:
        instance: A instância lida de ``instances/``.
        config: Os números do GA, de ``settings.GA_CONFIG``.
        seed: Semente da execução, de ``settings.run_seed``.

    Returns:
        O arquivo com a fronteira encontrada nessa execução.
    """
    return run_ga(instance, config, random.Random(seed))


def timed(algorithm: Callable[[], object]) -> tuple[object, float]:
    """Mede só a chamada do algoritmo, sem leitura e gravação (Q27)."""
    start = time.perf_counter()
    result = algorithm()
    return result, time.perf_counter() - start


def algorithms(instance: Instance) -> dict[str, Callable[[int], Archive]]:
    """GA e busca aleatória, cada um recebendo só a semente da execução."""
    return {
        "ga": lambda seed: run_once(instance, GA_CONFIG, seed),
        "random": lambda seed: random_search(
            instance, RANDOM_SEARCH_BUDGET, random.Random(seed)
        ),
    }


def run_instance(name: str, size: int, index: int) -> list[tuple]:
    """Roda as 10 execuções de cada algoritmo numa instância e grava as fronteiras.

    Returns:
        As linhas de ``runs.csv`` desta instância.
    """
    instance = load_instance(INSTANCES_DIR / f"{name}.json")
    rows = []
    for algorithm, solve in algorithms(instance).items():
        for run in range(RUNS_PER_INSTANCE):
            seed = run_seed(size, index, run)
            archive, seconds = timed(lambda solve=solve, seed=seed: solve(seed))
            write_front(FRONTS_DIR / f"{name}_{algorithm}_run{run}.csv", archive.plans)
            rows.append((name, size, algorithm, run, seed, len(archive.plans), seconds))
    return rows


def time_exact(name: str, size: int) -> list[tuple]:
    """Mede a força bruta 3 vezes e grava a fronteira exata (Q13, Q27).

    Returns:
        As linhas de ``exact_times.csv`` desta instância.
    """
    instance = load_instance(INSTANCES_DIR / f"{name}.json")
    rows = []
    for measurement in range(1, EXACT_TIMINGS + 1):
        front, seconds = timed(lambda: exact_front(instance))
        rows.append((name, size, len(front), measurement, seconds))
    write_front(FRONTS_DIR / f"{name}_exact.csv", front)
    return rows


def main() -> None:
    """Roda todas as execuções e grava os resultados em ``results/``."""
    FRONTS_DIR.mkdir(parents=True, exist_ok=True)
    runs, exact_times = [], []
    for size, index in all_instances():
        name = instance_name(size, index)
        runs += run_instance(name, size, index)
        if size in SIZES_WITH_EXACT:
            exact_times += time_exact(name, size)
        print(f"{name}: pronto")
    write_rows(RESULTS_DIR / "runs.csv", RUNS_HEADER, runs)
    write_rows(RESULTS_DIR / "exact_times.csv", EXACT_HEADER, exact_times)


if __name__ == "__main__":
    main()
