"""Os números dos experimentos: instâncias, execuções, orçamento e caminhos.

Os números dos experimentos ficam aqui, fora dos scripts. Os números do GA
(população, gerações, chance de mutação) existem uma vez só, nos padrões de
``GAConfig``, e este módulo apenas os lê (Q62).
"""

from pathlib import Path

from knapsack_ga.ga import GAConfig

ROOT = Path(__file__).resolve().parent.parent
INSTANCES_DIR = ROOT / "instances"
RESULTS_DIR = ROOT / "results"
# Dentro de results/, as fronteiras (execuções e referências) ficam numa pasta e
# os gráficos noutra; as tabelas e os CSV de resumo ficam na raiz (Q65).
FRONTS_DIR = RESULTS_DIR / "fronts"
FIGURES_DIR = RESULTS_DIR / "figures"

# Tamanhos com gabarito da força bruta e tamanhos só com o GA (Q13).
SIZES_WITH_EXACT = (10, 15, 20)
SIZES_WITHOUT_EXACT = (50, 100, 200)
# Três instâncias por tamanho, cada uma com a sua semente: 18 no total (Q16).
INSTANCES_PER_SIZE = 3
# Dez execuções por instância, cada uma com a sua semente: 180 no total.
RUNS_PER_INSTANCE = 10
# A força bruta é medida 3 vezes por instância pequena, só para o tempo (Q27).
EXACT_TIMINGS = 3
# Os padrões de GAConfig são a parametrização da [02]: população 100, 200
# gerações, mutação com 50 % de chance, cruzamento sempre (Q62).
GA_CONFIG = GAConfig()
# Orçamento da busca aleatória: os mesmos planos que o GA avalia, população
# inicial mais uma população por geração, 100 + 200 × 100 = 20.100 (Q25).
RANDOM_SEARCH_BUDGET = GA_CONFIG.population_size * (GA_CONFIG.generations + 1)


def instance_name(size: int, index: int) -> str:
    """Nome de arquivo da instância ``index`` (0 a 2) do tamanho ``size``.

    Args:
        size: Quantidade de requisitos.
        index: Qual das três instâncias do tamanho.

    Returns:
        Um nome como ``n010_i0``, sem extensão.
    """
    return f"n{size:03d}_i{index}"


def instance_seed(size: int, index: int) -> int:
    """Semente que identifica a instância (Q16): ``10 * size + index`` (Q56).

    Args:
        size: Quantidade de requisitos.
        index: Qual das três instâncias do tamanho.

    Returns:
        Um inteiro diferente para cada par ``(size, index)``.
    """
    return size * 10 + index


def run_seed(size: int, index: int, run: int) -> int:
    """Semente da execução ``run`` (0 a 9) do GA numa instância (Q56).

    Args:
        size: Quantidade de requisitos da instância.
        index: Qual das três instâncias do tamanho.
        run: Número da execução.

    Returns:
        Um inteiro diferente para cada execução.
    """
    return instance_seed(size, index) * 100 + run


def all_instances() -> list[tuple[int, int]]:
    """Os 18 pares ``(size, index)`` dos experimentos, em ordem (Q13, Q16)."""
    sizes = SIZES_WITH_EXACT + SIZES_WITHOUT_EXACT
    return [(size, index) for size in sizes for index in range(INSTANCES_PER_SIZE)]
