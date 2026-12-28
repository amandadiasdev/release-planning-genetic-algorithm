"""Conferência da reprodução usando brutos pequenos e CSVs locais. Ver Q81."""

import csv

import pytest

from knapsack_ga.experiment import RawResults
from knapsack_ga.problem import Evaluation
from results_io import write_front, write_rows
from verify_base import verify_base


def legacy(raw_folder):
    """Monta a entrega de teste com os mesmos planos dos brutos. Ver Q81."""
    raw = RawResults.load(raw_folder)
    folder = raw.root / "results" / "fronts"
    folder.mkdir()
    for row in raw.runs:
        front = raw.fronts[(int(row["run_id"]),)]["front"]
        name = f"{row['instance']}_{row['algorithm']}_run{int(row['seed']) % 100}.csv"
        write_front(folder / name, decode(front))
    for (_, name), ref in raw.references.items():
        write_front(folder / f"{name}_exact.csv", decode(ref["exact_front"]))
    rows = raw.rows()
    write_rows(
        raw.root / "results" / "comparison.csv",
        ["instance", "algorithm", "run", "hit_rate"],
        [
            (r["instance"], r["algorithm"], int(r["seed"]) % 100, r["hit_rate"])
            for r in rows
        ],
    )
    raw.analyze()
    return raw


def decode(rows):
    """Reconstrói o formato usado pelo gravador legado. Ver Q81."""
    return [(tuple(map(int, bits)), Evaluation(e, s, r)) for bits, e, s, r in rows]


@pytest.fixture
def reproduction(raw_folder):
    """Usa uma configuração sem variações para corresponder à entrega. Ver Q81."""
    return legacy(raw_folder)


@pytest.mark.parametrize("raw_folder", [{"variations": {}}], indirect=True)
def test_verify_base_accepts_identical_fronts(reproduction):
    """As oito execuções e duas referências são aceitas. Ver Q81."""
    assert (
        verify_base(reproduction.folder)
        == "2 exatas, 4 ga, 4 random idênticas; 8 taxas idênticas"
    )


@pytest.mark.parametrize("raw_folder", [{"variations": {}}], indirect=True)
def test_verify_base_rejects_missing_front_row(reproduction):
    """Uma linha removida do CSV legado impede a aprovação. Ver Q81."""
    path = next((reproduction.root / "results/fronts").glob("*_ga_run0.csv"))
    lines = path.read_text().splitlines(keepends=True)
    path.write_text("".join(lines[:-1]))
    with pytest.raises(ValueError, match="diferente da entrega"):
        verify_base(reproduction.folder)


@pytest.mark.parametrize("raw_folder", [{"variations": {}}], indirect=True)
def test_verify_base_rejects_changed_hit_rate(reproduction):
    """Uma taxa derivada alterada também impede a aprovação. Ver Q81."""
    path = (
        reproduction.root
        / "results/derived"
        / reproduction.folder.name
        / "analysis.csv"
    )
    with path.open(newline="") as file:
        reader = csv.DictReader(file)
        fields, rows = reader.fieldnames, list(reader)
    rows[0]["hit_rate"] = "-1"
    with path.open("w", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    with pytest.raises(ValueError, match="taxa derivada"):
        verify_base(reproduction.folder)
