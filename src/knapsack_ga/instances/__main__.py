"""Gera conjuntos JSONL de instance_sets, sem trocar dados em silêncio. Ver Q73."""

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

from knapsack_ga.instances import InstanceSet, InstanceSetSpec


def read_specs(path: Path) -> list[InstanceSetSpec]:
    """Lê só instance_sets; outras seções pertencem aos experimentos. Ver Q73."""
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("instance_sets"), list):
        raise ValueError("a configuração precisa de uma lista instance_sets")
    return [InstanceSetSpec.from_dict(entry) for entry in data["instance_sets"]]


def write_set(spec: InstanceSetSpec) -> None:
    """Gera, grava ou confirma os bytes e informa o hash do conjunto. Ver Q73."""
    instances = InstanceSet.generate(
        spec.name, spec.sizes, spec.per_size, spec.seed_offset, spec.generator
    )
    existed = spec.file.exists()
    digest = instances.save(spec.file)
    state = "já atualizado; " if existed else ""
    print(f"{spec.file}: {state}{len(instances)} instâncias, sha256 {digest}")


def main(argv: Sequence[str] | None = None) -> None:
    """Lê a configuração e produz cada conjunto relativo ao diretório atual. Ver Q73."""
    parser = argparse.ArgumentParser(
        prog="python -m knapsack_ga.instances", description=__doc__
    )
    parser.add_argument("config", type=Path, help="arquivo JSON com instance_sets")
    args = parser.parse_args(argv)
    try:
        for spec in read_specs(args.config):
            write_set(spec)
    except (OSError, ValueError) as error:
        parser.error(f"{args.config}: {error}")


if __name__ == "__main__":
    main()
