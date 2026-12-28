"""Os resultados versionados conferem com os seus manifestos (Q75, Q77, Q86)."""

import json
from pathlib import Path

import pytest

from knapsack_ga.experiment import RawResults, sha256_file

ROOT = Path(__file__).resolve().parents[2]


def committed(kind: str) -> list[Path]:
    """As pastas de ``results/<kind>/``, sem as rodadas de exemplo do .gitignore."""
    folder = ROOT / "results" / kind
    if not folder.is_dir():
        return []
    return sorted(
        path
        for path in folder.iterdir()
        if path.is_dir() and not path.name.startswith("exemplo-")
    )


@pytest.mark.parametrize("folder", committed("raw"), ids=lambda path: path.name)
def test_committed_raw_folder_loads(folder):
    """A análise aceita cada pasta bruta como o Git a entrega (Q86)."""
    RawResults.load(folder)


@pytest.mark.parametrize("folder", committed("derived"), ids=lambda path: path.name)
def test_committed_derived_hashes_match(folder):
    """Entradas e saídas de cada derivado têm o hash do manifesto (Q86)."""
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    files = {ROOT / name: value for name, value in manifest["inputs"].items()}
    files.update({folder / name: value for name, value in manifest["outputs"].items()})
    wrong = [
        path.relative_to(ROOT).as_posix()
        for path, value in files.items()
        if sha256_file(path) != value
    ]
    assert wrong == []
