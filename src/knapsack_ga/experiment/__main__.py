"""Executa o experimento de um arquivo de configuração. Ver Q74."""

import argparse
from pathlib import Path

from knapsack_ga.experiment import ExperimentConfig, run_all


def main() -> None:
    """Valida a configuração e imprime a pasta dos brutos. Ver Q74."""
    parser = argparse.ArgumentParser(
        prog="python -m knapsack_ga.experiment",
        description="Executa experimentos reproduzíveis (Q74)",
    )
    parser.add_argument("config", type=Path, help="configs/<nome>.json")
    parser.add_argument(
        "--allow-dirty",
        action="store_true",
        help="permite conferência com árvore suja, marcada no manifesto (Q75)",
    )
    args = parser.parse_args()
    try:
        config = ExperimentConfig.from_file(args.config)
        print(run_all(config, Path.cwd(), allow_dirty=args.allow_dirty))
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
