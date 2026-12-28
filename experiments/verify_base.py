"""Confere brutos e taxas com as fronteiras da entrega, sem busca. Ver Q81.

Uso: python experiments/verify_base.py results/raw/<execução>.
A igualdade inclui bits e avaliações; referências grandes usam pares (S, R).
"""

import argparse
from collections import Counter
from pathlib import Path

from knapsack_ga.experiment import RawResults, compare
from knapsack_ga.problem import Evaluation
from results_io import read_front, read_rows


def _decode(rows: list) -> set:
    """Converte o formato bruto para o mesmo conjunto dos CSVs. Ver Q81."""
    return {
        (tuple(int(bit) for bit in bits), Evaluation(effort, satisfaction, risk))
        for bits, effort, satisfaction, risk in rows
    }


def _algorithm(row: dict) -> str:
    """Identifica o nome legado da dominância forte. Ver Q81."""
    if row["algorithm"] == "ga" and row["dominance"] == "strong":
        return "ga_strong"
    return row["algorithm"]


def _key(row: dict) -> tuple:
    """Identifica a execução por instância, algoritmo e índice da semente. Ver Q81."""
    return row["instance"], _algorithm(row), int(row["seed"]) % 100


def _equal(actual, expected, label: str) -> None:
    """Interrompe a conferência quando faltar ou sobrar um ponto. Ver Q81."""
    if actual != expected:
        raise ValueError(f"{label}: diferente da entrega")


def _fronts(raw: RawResults) -> Counter:
    """Confere cada plano, seus objetivos e a fronteira exata. Ver Q81."""
    counts = Counter()
    folder = raw.root / "results" / "fronts"
    for row in raw.runs:
        instance, algorithm, index = _key(row)
        filename = f"{instance}_{algorithm}_run{index}.csv"
        actual = _decode(raw.fronts[(int(row["run_id"]),)]["front"])
        _equal(actual, set(read_front(folder / filename)), filename)
        counts[algorithm] += 1
    for (_, instance), reference in raw.references.items():
        exact = reference["exact_front"]
        if exact is not None:
            filename = f"{instance}_exact.csv"
            _equal(_decode(exact), set(read_front(folder / filename)), filename)
            counts["exatas"] += 1
    return counts


def _rates(raw: RawResults) -> int:
    """Confere o CSV derivado e a referência Q24 pelos pares de objetivos. Ver Q81."""
    folder = raw.root / "results"
    legacy = {
        (row["instance"], row["algorithm"], int(row["run"])): row
        for row in read_rows(folder / "comparison.csv")
    }
    derived = read_rows(folder / "derived" / raw.folder.name / "analysis.csv")
    _equal(len(derived), len(raw.runs), "quantidade de análises")
    indexed = {(row["set"], int(row["run_id"])): row for row in derived}
    _equal(len(indexed), len(raw.runs), "identificadores da análise")
    expected = {(row["set"], int(row["run_id"])) for row in raw.runs}
    _equal(set(indexed), expected, "execuções analisadas")
    references = _best_references(raw)
    for row in raw.runs:
        actual = indexed[(row["set"], int(row["run_id"]))]
        reference = references[(row["set"], row["instance"])]
        front = _decode(raw.fronts[(int(row["run_id"]),)]["front"])
        rate = compare(list(reference), list(front))["found"] / len(reference)
        _equal(float(actual["hit_rate"]), rate, "taxa derivada")
        key = _key(row)
        if key[1] != "ga_strong":
            _equal(float(actual["hit_rate"]), float(legacy[key]["hit_rate"]), str(key))
    return sum(_algorithm(row) != "ga_strong" for row in raw.runs)


def _best_references(raw: RawResults) -> dict:
    """Confere a união das execuções grandes com a referência original Q24. Ver Q81."""
    references = {}
    for key, reference in raw.references.items():
        if reference["exact_front"] is not None:
            references[key] = _decode(reference["exact_front"])
            continue
        union = _union(raw, key)
        path = raw.root / "results" / "fronts" / f"{key[1]}_best.csv"
        actual = {(e.satisfaction, e.risk) for _, e in union.plans}
        expected = {(e.satisfaction, e.risk) for _, e in read_front(path)}
        _equal(actual, expected, str(path))
        references[key] = union.plans
    return references


def _union(raw: RawResults, key: tuple):
    """Une somente os arquivos da mesma instância e conjunto. Ver Q24 e Q81."""
    from knapsack_ga.pareto import Archive

    union = Archive()
    for row in raw.runs:
        if (row["set"], row["instance"]) == key:
            union.update(_decode(raw.fronts[(int(row["run_id"]),)]["front"]))
    return union


def verify_base(folder: Path) -> str:
    """Recusa qualquer fronteira ou taxa diferente dos CSVs originais. Ver Q81.

    Args:
        folder: Pasta bruta completa, já analisada pela Q77.

    Returns:
        Contagens de fronteiras e taxas idênticas.

    Raises:
        ValueError: Quando os brutos ou a reprodução divergem.
    """
    raw = RawResults.load(folder)
    keys = [_key(row) for row in raw.runs]
    _equal(len(set(keys)), len(keys), "execuções legadas únicas")
    counts = _fronts(raw)
    rates = _rates(raw)
    parts = [f"{count} {name}" for name, count in sorted(counts.items())]
    return ", ".join(parts) + f" idênticas; {rates} taxas idênticas"


def main() -> None:
    """Confere a reprodução, encerrando com erro se houver divergência. Ver Q81."""
    parser = argparse.ArgumentParser(description="Confere reprodução da entrega (Q81)")
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        print(verify_base(args.folder))
    except (ValueError, OSError, KeyError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
