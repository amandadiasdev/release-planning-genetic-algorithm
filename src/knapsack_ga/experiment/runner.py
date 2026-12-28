"""Execuções reproduzíveis e gravação incremental dos resultados brutos. Ver Q74."""

import csv
import json
import os
import random
import shlex
import subprocess
import time
from dataclasses import asdict, dataclass, replace
from datetime import UTC, datetime
from pathlib import Path

from knapsack_ga.experiment.config import ExperimentConfig, Setting, load_set
from knapsack_ga.experiment.provenance import (
    Environment,
    GitState,
    Manifest,
    execution_id,
    sha256_bytes,
    sha256_file,
)
from knapsack_ga.ga import GAConfig, GeneticAlgorithm
from knapsack_ga.instances import InstanceRecord
from knapsack_ga.problem import Evaluation, Plan
from knapsack_ga.references import MAX_SIZE, RandomSearch, exact_front

# A regra do orçamento por requisito fica no rótulo da variação; a coluna
# max_evaluations mostra o orçamento usado na instância (Q78).
GA_COLUMNS = tuple(
    name for name in asdict(GAConfig()) if name != "evaluations_per_requirement"
)
RUNS_FIELDS = (
    "run_id",
    "set",
    "instance",
    "n",
    "capacity",
    "instance_seed",
    "algorithm",
    "setting",
    "population_size",
    "generations",
    "mutation_chance",
    "crossover_rate",
    "tournament_size",
    "dominance",
    "max_evaluations",
    "stagnation",
    "penalty",
    "bound_gap",
    "seed",
    "generations_run",
    "evaluations",
    "stop_reason",
    "last_change_generation",
    "archive_size",
    "max_satisfaction",
    "started_at",
    "seconds",
)


def _front_rows(front: tuple) -> list:
    """Serializa planos na ordem bits, horas, satisfação e risco. Ver Q74."""
    return [
        ["".join(map(str, plan)), e.effort, e.satisfaction, e.risk] for plan, e in front
    ]


@dataclass(frozen=True)
class RunResult:
    """Uma linha de runs.csv e a fronteira/históricos correspondentes. Ver Q74."""

    run_id: int
    set: str
    instance: str
    n: int
    capacity: int
    instance_seed: int | None
    algorithm: str
    setting: str
    population_size: int | None
    generations: int | None
    mutation_chance: float | None
    crossover_rate: float | None
    tournament_size: int | None
    dominance: str | None
    max_evaluations: int | None
    stagnation: int | None
    penalty: float | None
    bound_gap: float | None
    seed: int
    generations_run: int | None
    evaluations: int
    stop_reason: str
    last_change_generation: int | None
    archive_size: int
    max_satisfaction: int
    started_at: str
    seconds: float
    front: tuple[tuple[Plan, Evaluation], ...]
    archive_sizes: tuple[int, ...] | None
    infeasible_counts: tuple[int, ...] | None

    def csv_row(self) -> dict:
        """Seleciona apenas as colunas CSV na ordem documentada. Ver Q74."""
        return {name: getattr(self, name) for name in RUNS_FIELDS}

    def front_line(self) -> dict:
        """Liga a fronteira e os históricos à linha CSV por run_id. Ver Q74."""
        return {
            "run_id": self.run_id,
            "front": _front_rows(self.front),
            "archive_sizes": self.archive_sizes,
            "infeasible_counts": self.infeasible_counts,
        }


def _execute(
    record: InstanceRecord,
    setting: Setting,
    algorithm: str,
    seed: int,
    budget: int | None,
) -> dict:
    """Cronometra só a chamada do algoritmo, sem serialização. Ver Q27 e Q74."""
    rng = random.Random(seed)
    if algorithm == "ga":
        engine = GeneticAlgorithm(setting.config)
        started_at = datetime.now(UTC).isoformat()
        start = time.perf_counter()
        result = engine.run(record.instance, rng)
        seconds = time.perf_counter() - start
        return dict(
            front=tuple(result.archive.plans),
            seconds=seconds,
            started_at=started_at,
            generations_run=result.generations_run,
            evaluations=result.evaluations,
            stop_reason=result.stop_reason,
            last_change_generation=result.last_change_generation,
            archive_sizes=result.archive_sizes,
            infeasible_counts=result.infeasible_counts,
        )
    if algorithm != "random" or type(budget) is not int or budget < 0:
        raise ValueError(
            "algoritmo deve ser ga ou random com budget inteiro não negativo"
        )
    engine = RandomSearch()
    started_at = datetime.now(UTC).isoformat()
    start = time.perf_counter()
    archive = engine.run(record.instance, budget, rng)
    seconds = time.perf_counter() - start
    return dict(
        front=tuple(archive.plans),
        seconds=seconds,
        started_at=started_at,
        generations_run=None,
        evaluations=budget,
        stop_reason="budget",
        last_change_generation=None,
        archive_sizes=None,
        infeasible_counts=None,
    )


def run(
    record: InstanceRecord,
    setting: Setting,
    algorithm: str,
    seed: int,
    budget: int | None = None,
) -> RunResult:
    """Executa uma combinação de instância, parâmetros e semente. Ver Q74.

    Args:
        record: Instância e procedência.
        setting: Configuração do GA e rótulo da variação.
        algorithm: ``ga`` ou ``random``.
        seed: Semente da execução, sem sorteios fora do algoritmo.
        budget: Quantidade de planos do random; ignorada pelo GA.

    Returns:
        Resultado com run_id zero; run_all atribui o identificador sequencial.
    """
    result = _execute(record, setting, algorithm, seed, budget)
    config = {name: None for name in GA_COLUMNS}
    if algorithm == "ga":
        used = asdict(setting.config.for_size(record.instance.size))
        config = {name: used[name] for name in GA_COLUMNS}
    satisfactions = [evaluation.satisfaction for _, evaluation in result["front"]]
    return RunResult(
        run_id=0,
        set=record.set_name,
        instance=record.name,
        n=record.instance.size,
        capacity=record.instance.capacity,
        instance_seed=record.seed,
        algorithm=algorithm,
        setting=setting.label,
        seed=seed,
        archive_size=len(result["front"]),
        max_satisfaction=max(satisfactions, default=0),
        **config,
        **result,
    )


def _json_line(file, data: dict) -> None:
    """Grava uma linha UTF-8 compacta e descarrega o buffer. Ver Q74."""
    file.write(json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n")
    file.flush()


def _reference(record: InstanceRecord, enabled: bool) -> dict:
    """Calcula a força bruta uma vez por instância pequena, fora do GA. Ver Q74."""
    front, seconds = None, None
    if enabled and record.instance.size <= MAX_SIZE:
        start = time.perf_counter()
        archive = exact_front(record.instance)
        seconds = time.perf_counter() - start
        front = _front_rows(tuple(archive))
    return {
        "set": record.set_name,
        "instance": record.name,
        "n": record.instance.size,
        "exact_front": front,
        "exact_seconds": seconds,
    }


def _record_runs(record: InstanceRecord, config: ExperimentConfig):
    """Produz cada GA seguido do random com o mesmo orçamento e semente. Ver Q74."""
    for setting in config.settings():
        for index in range(config.seeds):
            seed = 100 * record.seed + index
            ga = run(record, setting, "ga", seed)
            yield ga
            if "random" in config.algorithms:
                yield run(record, setting, "random", seed, ga.evaluations)


def _write_runs(config: ExperimentConfig, sets: tuple, folder: Path) -> int:
    """Grava cada execução antes de iniciar a próxima. Ver Q74."""
    with (
        (folder / "runs.csv").open("w", encoding="utf-8", newline="") as rows,
        (folder / "fronts.jsonl").open("w", encoding="utf-8", newline="\n") as fronts,
        (folder / "references.jsonl").open("w", encoding="utf-8", newline="\n") as refs,
    ):
        writer = csv.DictWriter(rows, fieldnames=RUNS_FIELDS, lineterminator="\n")
        writer.writeheader()
        rows.flush()
        run_id = 0
        for group in sets:
            records = sorted(group, key=lambda r: (r.instance.size, r.name))
            for record in records:
                _json_line(refs, _reference(record, config.references))
                previous = run_id
                for result in _record_runs(record, config):
                    run_id += 1
                    result = replace(result, run_id=run_id)
                    writer.writerow(result.csv_row())
                    rows.flush()
                    _json_line(fronts, result.front_line())
                print(f"{group.name}/{record.name}: {run_id - previous} execuções")
    return run_id


def _start_manifest(
    config: ExperimentConfig, root: Path, now: datetime, sets: tuple, allow_dirty: bool
) -> Manifest:
    """Registra procedência e recusa alterações rastreadas por padrão. Ver Q75."""
    git = GitState.read(root)
    if git.dirty and not allow_dirty:
        raise ValueError(
            "há mudanças não commitadas; commite antes ou use --allow-dirty"
        )
    source = Path(os.path.relpath(config.source, root)).as_posix()
    command = ["python", "-m", "knapsack_ga.experiment", source]
    if allow_dirty:
        command.append("--allow-dirty")
    return Manifest(
        execution_id=execution_id(config.name, now, git),
        status="running",
        command=shlex.join(command),
        git=git,
        started_at=now.isoformat(timespec="seconds"),
        environment=Environment.read(root),
        config={"file": source, "sha256": sha256_bytes(config.content)},
        instance_sets=[
            {
                "name": spec.name,
                "file": spec.file.as_posix(),
                "sha256": sha256_file(root / spec.file),
                "instances": len(group),
            }
            for spec, group in zip(config.instance_sets, sets, strict=True)
        ],
        seeds={
            "rule": "100 * semente_da_instancia + k (Q56)",
            "per_instance": config.seeds,
        },
    )


def _save_manifest(folder: Path, manifest: Manifest) -> None:
    """Substitui atomicamente o manifesto, sem JSON truncado e com LF. Ver Q75 e Q86."""
    temporary = folder / "manifest.tmp"
    temporary.write_text(manifest.to_json() + "\n", encoding="utf-8", newline="\n")
    temporary.replace(folder / "manifest.json")


def _save_diff(root: Path, folder: Path) -> None:
    """Guarda exatamente a saída de git diff HEAD para conferir código sujo. Ver Q75.

    Raises:
        RuntimeError: Se ``git diff HEAD`` falhar; a linha de comando mostra
            só a mensagem, sem traceback.
    """
    result = subprocess.run(
        ["git", "diff", "HEAD"], cwd=root, capture_output=True, check=False
    )
    if result.returncode != 0:
        raise RuntimeError(f"git diff HEAD falhou em {root}")
    (folder / "uncommitted.diff").write_bytes(result.stdout)


def run_all(
    config: ExperimentConfig,
    root: Path,
    now: datetime | None = None,
    *,
    allow_dirty: bool = False,
) -> Path:
    """Confere os conjuntos e grava uma rodada rastreável nova. Ver Q74 e Q75.

    Args:
        config: Configuração lida por ExperimentConfig.from_file.
        root: Repositório onde ficam os JSONLs, uv.lock e results/raw.
        now: Horário com fuso; omitido usa agora em UTC.
        allow_dirty: Permite conferência com alterações não commitadas, marcadas
            no nome da pasta e no manifesto; padrão False (Q75).

    Returns:
        Pasta criada com configuração, CSV, dois JSONLs e manifesto.

    Raises:
        ValueError: Se dados divergirem, a árvore estiver suja ou a pasta existir.
        RuntimeError: Se root não estiver em um repositório Git ou se
            ``git diff HEAD`` falhar com ``allow_dirty``.
    """
    root = Path(root).resolve()
    sets = tuple(load_set(spec, root) for spec in config.instance_sets)
    now = datetime.now().astimezone() if now is None else now
    if now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("now precisa ter fuso horário")
    manifest = _start_manifest(config, root, now, sets, allow_dirty)
    folder = root / "results" / "raw" / manifest.execution_id
    try:
        folder.mkdir(parents=True, exist_ok=False)
    except FileExistsError:
        raise ValueError(f"{folder}: pasta já existe") from None
    _save_manifest(folder, manifest)
    start = time.perf_counter()
    if manifest.git.dirty:
        _save_diff(root, folder)
    (folder / "config.json").write_bytes(config.content)
    runs = _write_runs(config, sets, folder)
    outputs = {
        name: sha256_file(folder / name)
        for name in ("config.json", "runs.csv", "fronts.jsonl", "references.jsonl")
    }
    if manifest.git.dirty:
        outputs["uncommitted.diff"] = sha256_file(folder / "uncommitted.diff")
    manifest = replace(
        manifest,
        status="complete",
        finished_at=datetime.now().astimezone().isoformat(timespec="seconds"),
        duration_seconds=time.perf_counter() - start,
        counts={"runs": runs, "references": sum(map(len, sets))},
        outputs=outputs,
    )
    _save_manifest(folder, manifest)
    return folder
