"""O arcabouço dos experimentos: de onde vem cada resultado.

Lê o commit, o ambiente e os hashes dos arquivos e monta o ``manifest.json``
de cada execução (Q75). A execução programática (``run`` e ``run_all``, Q74)
está em config.py e runner.py. Ver a seção desta pasta em ``context.md``.
"""

from knapsack_ga.experiment.config import ExperimentConfig, Setting
from knapsack_ga.experiment.figures import MUTED, STYLE, SURFACE, styled_axes
from knapsack_ga.experiment.metrics import compare
from knapsack_ga.experiment.provenance import (
    Environment,
    GitState,
    Manifest,
    execution_id,
    processor,
    sha256_bytes,
    sha256_file,
)
from knapsack_ga.experiment.runner import RunResult, run, run_all

__all__ = [
    "RawResults",
    "compare",
    "styled_axes",
    "STYLE",
    "SURFACE",
    "MUTED",
    "Setting",
    "ExperimentConfig",
    "RunResult",
    "run",
    "run_all",
    "sha256_bytes",
    "sha256_file",
    "processor",
    "GitState",
    "Environment",
    "Manifest",
    "execution_id",
]


def __getattr__(name: str):
    """Exporta RawResults sem pré-carregar o módulo usado com python -m. Ver Q77."""
    if name == "RawResults":
        from knapsack_ga.experiment.analysis import RawResults

        return RawResults
    raise AttributeError(f"{__name__} não exporta {name}")
