"""Lê brutos verificados e gera métricas, resumos e figuras. Ver Q77.

Inclui references_summary.csv com os planos suportados das exatas (Q82).
Uso: python -m knapsack_ga.experiment.analysis results/raw/<execução>.
Nenhum algoritmo de busca é executado por este módulo.
"""

import argparse
import csv
import json
import statistics
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from knapsack_ga.experiment.figures import analysis_figures
from knapsack_ga.experiment.metrics import compare
from knapsack_ga.experiment.provenance import GitState, sha256_file
from knapsack_ga.experiment.runner import RUNS_FIELDS
from knapsack_ga.instances import InstanceSet
from knapsack_ga.pareto import Archive, supported_plans
from knapsack_ga.problem import Evaluation
from knapsack_ga.references import check_front, exact_pairs, max_satisfaction

RAW_FILES = ("config.json", "runs.csv", "fronts.jsonl", "references.jsonl")
IDENTITY_FIELDS = RUNS_FIELDS[: RUNS_FIELDS.index("seed") + 1]
MEASURES = (
    "reference_size",
    "found",
    "missed",
    "dominated",
    "hit_rate",
    "archive_size",
    "max_satisfaction",
    "dp_max_satisfaction",
    "satisfaction_gap",
    "exact_hit_rate",
    "violations",
    "generations_run",
    "evaluations",
    "last_change_generation",
    "seconds",
    "evaluations_to_last_change",
    "final_infeasible",
)
ANALYSIS_FIELDS = IDENTITY_FIELDS + (
    "reference",
    *MEASURES[:11],
    "generations_run",
    "evaluations",
    "stop_reason",
    "last_change_generation",
    "seconds",
    "evaluations_to_last_change",
    "final_infeasible",
)
REFERENCE_FIELDS = ("set", "instance", "n", "front_size", "supported", "not_supported")
GROUP_FIELDS = ("set", "n", "algorithm", "setting")
SUMMARY_FIELDS = (
    GROUP_FIELDS
    + ("runs",)
    + tuple(
        f"{measure}_{stat}"
        for measure in MEASURES
        for stat in ("mean", "std", "min", "max")
    )
)
PAIRED_FIELDS = GROUP_FIELDS + ("wins", "ties", "losses", "pairs")


def _json(path: Path):
    """Lê JSON UTF-8, deixando o chamador identificar o arquivo. Ver Q77."""
    return json.loads(path.read_text(encoding="utf-8"))


def _complete_manifest(data) -> bool:
    """Aceita somente o schema inteiro 1 de uma rodada completa. Ver Q77."""
    return (
        isinstance(data, dict)
        and type(data.get("schema")) is int
        and data["schema"] == 1
        and data.get("status") == "complete"
    )


def _read_runs(path: Path) -> list:
    """Confere o contrato das colunas antes de ler as execuções. Ver Q77."""
    with path.open(encoding="utf-8", newline="") as file:
        reader = csv.DictReader(file)
        if tuple(reader.fieldnames or ()) != RUNS_FIELDS:
            raise ValueError("colunas de runs.csv diferentes de RUNS_FIELDS")
        return list(reader)


def _lines(path: Path) -> list:
    """Lê cada linha JSONL separadamente. Ver Q77."""
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]


def _checked_path(root: Path, name: str) -> Path:
    """Confere que um caminho registrado pertence à raiz esperada. Ver Q77."""
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError(f"caminho fora da raiz: {name}")
    return path


def _check_hash(path: Path, expected: str) -> str:
    """Recusa um arquivo com bytes diferentes dos registrados. Ver Q77."""
    actual = sha256_file(path)
    if actual != expected:
        raise ValueError(f"{path}: SHA-256 diferente do manifesto")
    return actual


def _decode_front(rows: list) -> tuple:
    """Reconstrói planos e avaliações sem recalcular seus valores. Ver Q77."""
    return tuple(
        (tuple(int(bit) for bit in bits), Evaluation(effort, satisfaction, risk))
        for bits, effort, satisfaction, risk in rows
    )


def _index(rows: list, fields: tuple) -> dict:
    """Indexa linhas por uma identidade que não pode se repetir. Ver Q77."""
    result = {}
    for row in rows:
        key = tuple(row[name] for name in fields)
        if key in result:
            raise ValueError(f"identificador repetido: {key}")
        result[key] = row
    return result


def _load_instances(manifest: dict, root: Path, hashes: dict) -> dict:
    """Lê os conjuntos só depois de conferir os hashes de seus bytes. Ver Q77."""
    records = {}
    for spec in manifest["instance_sets"]:
        path = _checked_path(root, spec["file"])
        hashes[spec["file"]] = _check_hash(path, spec["sha256"])
        group = InstanceSet.load(path)
        if group.name != spec["name"] or len(group) != spec["instances"]:
            raise ValueError(f"{path}: conjunto diferente do manifesto")
        for record in group:
            key = (group.name, record.name)
            if key in records:
                raise ValueError(f"instância repetida: {key}")
            records[key] = record.instance
    return records


def _check_links(runs: list, fronts: dict, references: dict, instances: dict) -> None:
    """Confere as ligações um-a-um entre execuções, fronteiras e instâncias. Ver Q77."""
    ids = [int(row["run_id"]) for row in runs]
    if len(set(ids)) != len(ids) or set(ids) != {key[0] for key in fronts}:
        raise ValueError("run_id de runs.csv e fronts.jsonl não coincidem")
    keys = {(row["set"], row["instance"]) for row in runs}
    if keys != references.keys() or keys != instances.keys():
        raise ValueError(
            "instâncias de execuções, referências e conjuntos não coincidem"
        )


@dataclass(frozen=True)
class RawResults:
    """Brutos e instâncias lidos depois de conferir a proveniência. Ver Q77.

    Attributes:
        folder: Pasta em results/raw.
        root: Raiz do repositório.
        manifest: Manifesto bruto completo.
        config: Configuração copiada pelo executor.
        runs: Linhas CSV, na ordem de execução.
        fronts: Uma linha de fronteira/históricos por run_id.
        references: Uma referência por par conjunto/instância.
        instances: Instâncias indexadas pelo mesmo par.
        hashes: Hash de cada arquivo lido, relativo ao repositório.
    """

    folder: Path
    root: Path
    manifest: dict
    config: dict
    runs: list[dict]
    fronts: dict
    references: dict
    instances: dict
    hashes: dict

    @classmethod
    def load(cls, folder: Path) -> "RawResults":
        """Recusa rodada incompleta, hash divergente e identidades inválidas. Ver Q77.

        Args:
            folder: Pasta de uma rodada em results/raw.

        Returns:
            Brutos verificados e prontos para analisar.

        Raises:
            ValueError: Se o manifesto, algum arquivo ou suas ligações forem inválidos.
        """
        folder = Path(folder).resolve()
        try:
            return cls._read(folder)
        except (OSError, ValueError, KeyError, TypeError) as error:
            raise ValueError(f"{folder}: {error}") from None

    @classmethod
    def _read(cls, folder: Path) -> "RawResults":
        """Carrega a rodada na ordem manifesto, hashes, dados e ligações. Ver Q77."""
        if folder.parent.name != "raw" or folder.parent.parent.name != "results":
            raise ValueError("a pasta precisa estar em results/raw/<execução>")
        root = folder.parents[2]
        manifest = _json(folder / "manifest.json")
        if not _complete_manifest(manifest):
            raise ValueError("manifesto precisa ter schema 1 e status complete")
        outputs = manifest["outputs"]
        if not set(RAW_FILES).issubset(outputs):
            raise ValueError("faltam hashes de arquivos brutos no manifesto")
        # Caminhos com "/" em qualquer sistema, para o manifesto não depender
        # da máquina que rodou a análise.
        hashes = {
            (folder / "manifest.json")
            .relative_to(root)
            .as_posix(): sha256_file(folder / "manifest.json")
        }
        for name, expected in outputs.items():
            path = _checked_path(folder, name)
            hashes[path.relative_to(root).as_posix()] = _check_hash(path, expected)
        config = _json(folder / "config.json")
        _check_hash(folder / "config.json", manifest["config"]["sha256"])
        runs = _read_runs(folder / "runs.csv")
        fronts = _index(_lines(folder / "fronts.jsonl"), ("run_id",))
        references = _index(_lines(folder / "references.jsonl"), ("set", "instance"))
        instances = _load_instances(manifest, root, hashes)
        _check_links(runs, fronts, references, instances)
        if manifest["counts"] != {"runs": len(runs), "references": len(references)}:
            raise ValueError("contagens diferentes do manifesto")
        return cls(
            folder, root, manifest, config, runs, fronts, references, instances, hashes
        )

    def rows(self) -> list[dict]:
        """Calcula as métricas; DP exata é reaproveitada por instância. Ver Q77."""
        cached = {key: self._reference(key) for key in self.instances}
        return [
            self._row(row, cached[(row["set"], row["instance"])]) for row in self.runs
        ]

    def _reference(self, key: tuple) -> tuple:
        """Obtém referência, máximo e pares exatos uma vez por instância. Ver Q77."""
        instance = self.instances[key]
        exact = self.references[key]["exact_front"]
        if exact is not None:
            kind, reference = "exact", _decode_front(exact)
        else:
            kind, union = "best", Archive()
            for row in self.runs:
                if (row["set"], row["instance"]) == key:
                    union.update(
                        _decode_front(self.fronts[(int(row["run_id"]),)]["front"])
                    )
            reference = union.plans
        return kind, reference, max_satisfaction(instance), set(exact_pairs(instance))

    def _row(self, row: dict, cached: tuple) -> dict:
        """Mede uma execução com a regra e os históricos correspondentes. Ver Q77."""
        kind, reference, maximum, pairs = cached
        line = self.fronts[(int(row["run_id"]),)]
        front = _decode_front(line["front"])
        counts = compare(reference, front)
        highest = max((e.satisfaction for _, e in front), default=0)
        found_pairs = {(e.satisfaction, e.risk) for _, e in front}
        instance = self.instances[(row["set"], row["instance"])]
        result = {name: row[name] for name in IDENTITY_FIELDS}
        result.update(
            reference=kind,
            reference_size=len(reference),
            **counts,
            hit_rate=counts["found"] / len(reference) if reference else 0.0,
            archive_size=len(front),
            max_satisfaction=highest,
            dp_max_satisfaction=maximum,
            satisfaction_gap=(maximum - highest) / maximum if maximum else 0.0,
            exact_hit_rate=len(found_pairs & pairs) / len(pairs),
            violations=len(
                check_front(instance, list(front), row["dominance"] or "weak")
            ),
        )
        result.update(
            {
                name: row[name]
                for name in (
                    "generations_run",
                    "evaluations",
                    "stop_reason",
                    "last_change_generation",
                    "seconds",
                )
            }
        )
        result["evaluations_to_last_change"] = _last_change(row)
        history = line["infeasible_counts"]
        result["final_infeasible"] = history[-1] if history else ""
        return result

    def analyze(self) -> Path:
        """Recria derivados em LF, com referências suportadas (Q77, Q82, Q86)."""
        rows = self.rows()
        folder = self.root / "results" / "derived" / self.folder.name
        folder.mkdir(parents=True, exist_ok=True)
        summary = _summary(rows)
        _csv(folder / "analysis.csv", ANALYSIS_FIELDS, rows)
        _csv(folder / "summary.csv", SUMMARY_FIELDS, summary)
        _csv(folder / "paired.csv", PAIRED_FIELDS, _paired(rows))
        (folder / "summary.md").write_text(
            _markdown(summary), encoding="utf-8", newline="\n"
        )
        _csv(
            folder / "references_summary.csv",
            REFERENCE_FIELDS,
            _references_summary(self.references),
        )
        figures = analysis_figures(rows, self.config, folder / "figures")
        names = [
            "analysis.csv",
            "summary.csv",
            "summary.md",
            "paired.csv",
            "references_summary.csv",
        ]
        names.extend(path.relative_to(folder).as_posix() for path in figures)
        manifest = {
            "schema": 1,
            "raw_folder": self.folder.relative_to(self.root).as_posix(),
            "inputs": self.hashes,
            "git": GitState.read(self.root).to_dict(),
            "created_at": datetime.now().astimezone().isoformat(),
            "outputs": {name: sha256_file(folder / name) for name in names},
        }
        (folder / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        return folder


def _references_summary(references: dict) -> list[dict]:
    """Resume apenas as referências exatas, uma vez por instância. Ver Q82."""
    rows = []
    for key, reference in sorted(references.items()):
        exact = reference["exact_front"]
        if exact is not None:
            count = sum(supported_plans(_decode_front(exact)))
            rows.append(
                dict(
                    zip(
                        REFERENCE_FIELDS,
                        (*key, reference["n"], len(exact), count, len(exact) - count),
                        strict=True,
                    )
                )
            )
    return rows


def _last_change(row: dict):
    """Converte geração da última mudança em avaliações acumuladas. Ver Q77."""
    if row["algorithm"] == "random":
        return ""
    return int(row["population_size"]) * (int(row["last_change_generation"]) + 1)


def _csv(path: Path, fields: tuple, rows: list) -> None:
    """Grava CSV determinístico, com colunas explícitas e LF. Ver Q77."""
    with path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def _groups(rows: list, fields: tuple) -> dict:
    """Agrupa pela identidade completa, incluindo o conjunto. Ver Q77."""
    groups = defaultdict(list)
    for row in rows:
        groups[tuple(str(row[name]) for name in fields)].append(row)
    return groups


def _summary(rows: list) -> list:
    """Resume cada grupo e os n=15/20 juntos quando ambos existem. Ver Q26 e Q77."""
    groups = _groups(rows, GROUP_FIELDS)
    for key, group in _groups(rows, ("set", "algorithm", "setting")).items():
        selected = [row for row in group if int(row["n"]) in (15, 20)]
        if {int(row["n"]) for row in selected} == {15, 20}:
            groups[(key[0], "15+20", key[1], key[2])] = selected
    return [_summary_row(key, group) for key, group in sorted(groups.items())]


def _summary_row(key: tuple, rows: list) -> dict:
    """Calcula os resumos de um grupo de execuções. Ver Q26 e Q77."""
    result = dict(zip(GROUP_FIELDS, key, strict=True), runs=len(rows))
    for measure in MEASURES:
        result.update(_measure_stats(rows, measure))
    return result


def _measure_stats(rows: list, measure: str) -> dict:
    """Média, desvio amostral, mínimo e máximo; ausente continua vazio. Ver Q77."""
    values = [float(row[measure]) for row in rows if row[measure] != ""]
    stats = ("", "", "", "")
    if values:
        deviation = statistics.stdev(values) if len(values) > 1 else 0.0
        stats = (statistics.mean(values), deviation, min(values), max(values))
    return {
        f"{measure}_{name}": value
        for name, value in zip(("mean", "std", "min", "max"), stats, strict=True)
    }


def _paired(rows: list) -> list:
    """Compara alternativas e padrão na mesma instância e semente. Ver Q77."""
    identity = ("set", "instance", "algorithm", "seed")
    base = {_row_key(row, identity): row for row in rows if row["setting"] == "padrão"}
    groups = defaultdict(list)
    for row in rows:
        key = _row_key(row, identity)
        if row["setting"] != "padrão" and key in base:
            group = _row_key(row, GROUP_FIELDS)
            groups[group].append(row["exact_hit_rate"] - base[key]["exact_hit_rate"])
    return [
        dict(zip(GROUP_FIELDS, key, strict=True), **_outcomes(differences))
        for key, differences in sorted(groups.items())
    ]


def _outcomes(differences: list) -> dict:
    """Conta ganhos, empates e perdas sem misturar algoritmos. Ver Q77."""
    return {
        "wins": sum(d > 0 for d in differences),
        "ties": sum(d == 0 for d in differences),
        "losses": sum(d < 0 for d in differences),
        "pairs": len(differences),
    }


def _number(value) -> str:
    """Formata com vírgula decimal, como nos relatórios da entrega. Ver Q58 e Q77."""
    return f"{value:.2f}".replace(".", ",")


def _markdown(summary: list) -> str:
    """Apresenta cada medida em média ± desvio (mínimo a máximo). Ver Q58 e Q77."""
    lines = [
        "# Resumo dos resultados",
        "",
        "| Conjunto | n | Algoritmo | Configuração | Medida | "
        "Média ± desvio (mínimo a máximo) |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for row in summary:
        lines.extend(_markdown_rows(row))
    return "\n".join(lines) + "\n"


def _markdown_rows(row: dict) -> list:
    """Formata as medidas presentes de um único grupo. Ver Q58 e Q77."""
    group = " | ".join(str(row[key]).replace("|", "\\|") for key in GROUP_FIELDS)
    lines = []
    for measure in MEASURES:
        values = [row[f"{measure}_{stat}"] for stat in ("mean", "std", "min", "max")]
        if values[0] != "":
            mean, sd, low, high = map(_number, values)
            lines.append(f"| {group} | {measure} | {mean} ± {sd} ({low} a {high}) |")
    return lines


def main() -> None:
    """Analisa a pasta informada sem iniciar nenhuma execução. Ver Q77."""
    parser = argparse.ArgumentParser(description="Analisa resultados brutos (Q77)")
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    try:
        print(RawResults.load(args.folder).analyze())
    except (ValueError, OSError, RuntimeError) as error:
        parser.error(str(error))


def _row_key(row: dict, fields: tuple) -> tuple:
    """Identidade de uma linha para o pareamento. Ver Q77."""
    return tuple(str(row[name]) for name in fields)


if __name__ == "__main__":
    main()
