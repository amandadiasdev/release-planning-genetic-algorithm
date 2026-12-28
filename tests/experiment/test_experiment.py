"""Configuração, execução e persistência dos experimentos pequenos. Ver Q74."""

import csv
import json
import random
import subprocess
import sys
from dataclasses import FrozenInstanceError, asdict, replace
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from knapsack_ga.experiment import (
    ExperimentConfig,
    GitState,
    Setting,
    execution_id,
    run,
    run_all,
    sha256_file,
)
from knapsack_ga.ga import GAConfig, GeneticAlgorithm, RandomInitializer
from knapsack_ga.instances import InstanceSet
from knapsack_ga.references import RandomSearch, exact_front

ROOT = Path(__file__).resolve().parents[2]
NOW = datetime(2026, 10, 28, 12, 0, tzinfo=UTC)


@pytest.fixture
def example(tmp_path, monkeypatch, git_repo):
    """Gera o mesmo exemplo da CLI em uma raiz temporária. Ver Q74."""
    monkeypatch.chdir(tmp_path)
    path = tmp_path / "configs" / "exemplo.json"
    path.parent.mkdir(exist_ok=True)
    path.write_bytes((ROOT / "configs" / "exemplo.json").read_bytes())
    group = InstanceSet.generate("exemplo", [5, 8], 1, 90000)
    instance_file = tmp_path / "instances" / "exemplo.jsonl"
    instance_file.unlink()
    group.save(instance_file)
    (tmp_path / "uv.lock").write_bytes((ROOT / "uv.lock").read_bytes())
    subprocess.run(["git", "add", "."], cwd=git_repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-qm", "configuração pequena"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )
    return path


@pytest.fixture
def config(example):
    """Lê a configuração validada do exemplo. Ver Q74."""
    return ExperimentConfig.from_file(example)


@pytest.fixture
def record():
    """Uma instância de cinco requisitos, com semente própria. Ver Q74."""
    return InstanceSet.generate("pequeno", [5], 1, 100).records[0]


@pytest.fixture
def setting():
    """População e orçamento pequenos, sem mudar os demais padrões. Ver Q74."""
    return Setting("padrão", GAConfig(population_size=6, generations=3))


@pytest.fixture
def completed(config, tmp_path):
    """Executa as 16 combinações uma vez para conferir cada arquivo. Ver Q74."""
    return run_all(config, tmp_path, NOW)


def read_rows(folder):
    """Lê runs.csv pela interface padrão do CSV. Ver Q74."""
    with (folder / "runs.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def read_lines(folder, name):
    """Lê cada linha JSONL independentemente. Ver Q74."""
    return [json.loads(line) for line in (folder / name).read_text().splitlines()]


def test_example_config_loads(config):
    """O exemplo versionado é aceito. Ver Q74."""
    assert config.name == "exemplo"


@pytest.mark.parametrize(
    ("section", "name", "value"),
    [
        (None, "unknown", 1),
        ("ga", "unknown", 1),
        ("variations", "unknown", [1]),
        (None, "name", "outro"),
        (None, "name", "Exemplo"),
        (None, "seeds", 0),
        (None, "seeds", 101),
        (None, "seeds", True),
        (None, "seeds", 2.5),
        (None, "algorithms", ["random"]),
        (None, "algorithms", ["outro"]),
        (None, "algorithms", []),
        (None, "algorithms", ["ga", "ga"]),
        (None, "references", "true"),
        (None, "description", ""),
        (None, "instance_sets", []),
        ("ga", "population_size", 2.5),
        ("ga", "population_size", True),
        ("ga", "generations", -1),
        ("ga", "mutation_chance", "0.5"),
        ("ga", "crossover_rate", 1.1),
        ("ga", "penalty", float("nan")),
        ("ga", "penalty", float("inf")),
        ("ga", "bound_gap", 1.1),
        ("ga", "dominance", []),
        ("variations", "crossover_rate", 0.5),
        ("variations", "crossover_rate", [1.1]),
        ("variations", "tournament_size", [True]),
        ("variations", "crossover_rate", [0.5, 0.5]),
    ],
)
def test_invalid_config_is_rejected(example, section, name, value):
    """Cada caso muda um único campo da configuração válida. Ver Q74."""
    data = json.loads(example.read_bytes())
    target = data if section is None else data[section]
    target[name] = value
    example.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        ExperimentConfig.from_file(example)


@pytest.mark.parametrize("key", ["description", "ga", "references", "seeds"])
def test_required_key_is_rejected_when_missing(example, key):
    """Cada chave obrigatória precisa estar presente. Ver Q74."""
    data = json.loads(example.read_bytes())
    del data[key]
    example.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="chave faltando"):
        ExperimentConfig.from_file(example)


@pytest.mark.parametrize("section", ["set", "generator"])
def test_unknown_nested_key_is_rejected(example, section):
    """Conjuntos e geradores também recusam chaves desconhecidas. Ver Q74."""
    data = json.loads(example.read_bytes())
    target = data["instance_sets"][0]
    if section == "generator":
        target = target["generator"]
    target["unknown"] = 1
    example.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="desconhecida"):
        ExperimentConfig.from_file(example)


def test_missing_set_is_rejected(example):
    """O experimento exige o JSONL previamente gerado. Ver Q74."""
    (Path.cwd() / "instances" / "exemplo.jsonl").unlink()
    with pytest.raises(ValueError, match="exemplo.jsonl"):
        ExperimentConfig.from_file(example)


@pytest.mark.parametrize("field", ["seed", "generator", "capacity"])
def test_changed_record_is_rejected(example, field):
    """Um único metadado ou dado divergente invalida o conjunto. Ver Q74."""
    path = Path.cwd() / "instances" / "exemplo.jsonl"
    lines = path.read_text().splitlines()
    row = json.loads(lines[0])
    if field == "generator":
        row[field]["capacity_ratio"] = 0.6
    else:
        row[field] += 1
    lines[0] = json.dumps(row)
    path.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="especificação"):
        ExperimentConfig.from_file(example)


def test_run_all_rechecks_set(config, tmp_path):
    """Alterar a procedência depois da leitura também é detectado. Ver Q74."""
    path = tmp_path / "instances" / "exemplo.jsonl"
    lines = path.read_text().splitlines()
    row = json.loads(lines[0])
    row["seed"] += 1
    lines[0] = json.dumps(row)
    path.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="especificação"):
        run_all(config, tmp_path, NOW)


def test_one_at_a_time_settings(config):
    """A base é única e seu valor repetido é pulado nas variações. Ver Q74."""
    config = replace(config, variations=(("crossover_rate", (1.0, 0.6)),))
    assert [s.label for s in config.settings()] == ["padrão", "crossover_rate=0.6"]


def test_each_setting_changes_one_field(config):
    """Variar dois parâmetros não cria produto cartesiano. Ver Q74."""
    config = replace(
        config,
        variations=(
            ("crossover_rate", (0.5, 0.6)),
            ("mutation_chance", (0.2,)),
        ),
    )
    base, *variants = config.settings()
    assert [
        sum(
            a != b
            for a, b in zip(
                asdict(base.config).values(), asdict(s.config).values(), strict=True
            )
        )
        for s in variants
    ] == [1, 1, 1]


def test_empty_ga_uses_defaults(example):
    """O objeto ga vazio usa integralmente GAConfig. Ver Q74."""
    data = json.loads(example.read_bytes())
    data["ga"] = {}
    example.write_text(json.dumps(data))
    assert ExperimentConfig.from_file(example).ga == GAConfig()


def test_variations_are_optional(example):
    """Sem variations só existe a base. Ver Q74."""
    data = json.loads(example.read_bytes())
    del data["variations"]
    example.write_text(json.dumps(data))
    assert len(ExperimentConfig.from_file(example).settings()) == 1


def test_run_ga_is_reproducible(record, setting):
    """Repetir a semente repete a fronteira plano a plano. Ver Q74."""
    assert run(record, setting, "ga", 17).front == run(record, setting, "ga", 17).front


def test_run_ga_counts_evaluations(record, setting):
    """A população inicial também entra no orçamento. Ver Q74."""
    result = run(record, setting, "ga", 17)
    assert result.evaluations == setting.config.population_size * (
        result.generations_run + 1
    )


def test_run_ga_keeps_histories(record, setting):
    """O histórico inclui a população inicial e cada geração. Ver Q74."""
    result = run(record, setting, "ga", 17)
    assert len(result.archive_sizes) == result.generations_run + 1


def test_run_random_uses_given_budget(record, setting):
    """Random registra o orçamento recebido, mesmo fora dos lotes do GA. Ver Q74."""
    assert run(record, setting, "random", 17, 13).evaluations == 13


def test_random_search_draws_exact_budget(record):
    """A peça de inicialização recebe o número exato de planos. Ver Q25 e Q74."""
    requested = []

    class Initializer:
        """Observa a inicialização real sem mudar os sorteios. Ver Q74."""

        def create(self, instance, size, rng):
            """Registra o orçamento antes de delegar. Ver Q74."""
            requested.append(size)
            return RandomInitializer().create(instance, size, rng)

    RandomSearch(Initializer()).run(record.instance, 13, random.Random(17))
    assert requested == [13]


@pytest.mark.parametrize("budget", [None, -1, True, 1.5])
def test_invalid_random_budget_is_rejected(record, setting, budget):
    """Random exige um orçamento inteiro não negativo. Ver Q74."""
    with pytest.raises(ValueError, match="budget"):
        run(record, setting, "random", 17, budget)


def test_unknown_algorithm_is_rejected(record, setting):
    """Não executa silenciosamente outro algoritmo. Ver Q74."""
    with pytest.raises(ValueError, match="algoritmo"):
        run(record, setting, "outro", 17)


def test_runs_csv_has_one_row_per_run(completed):
    """Duas instâncias e oito combinações por instância dão 16 linhas. Ver Q74."""
    assert len(read_rows(completed)) == 16


def test_fronts_jsonl_matches_runs(completed):
    """Cada fronteira corresponde à linha CSV de mesmo identificador. Ver Q74."""
    assert [r["run_id"] for r in read_lines(completed, "fronts.jsonl")] == [
        int(r["run_id"]) for r in read_rows(completed)
    ]


def test_run_ids_are_sequential(completed):
    """Identificadores são atribuídos pela ordem de execução. Ver Q74."""
    assert [int(r["run_id"]) for r in read_rows(completed)] == list(range(1, 17))


def test_references_one_per_instance(completed):
    """Não repete a referência entre sementes ou configurações. Ver Q74."""
    assert len(read_lines(completed, "references.jsonl")) == 2


def test_reference_matches_brute_force(completed, config):
    """A referência gravada contém os planos e as avaliações exatas. Ver Q74."""
    record = InstanceSet.load(Path.cwd() / config.instance_sets[0].file).records[0]
    expected = [
        ["".join(map(str, p)), e.effort, e.satisfaction, e.risk]
        for p, e in exact_front(record.instance)
    ]
    assert read_lines(completed, "references.jsonl")[0]["exact_front"] == expected


def test_config_copied_byte_for_byte(completed, example):
    """A cópia conserva acentos, espaços e quebras da configuração. Ver Q74."""
    assert (completed / "config.json").read_bytes() == example.read_bytes()


def test_run_all_refuses_existing_folder(config, completed, tmp_path):
    """O mesmo nome e horário não sobrescrevem uma rodada. Ver Q74."""
    with pytest.raises(ValueError, match="já existe"):
        run_all(config, tmp_path, NOW)


def test_fronts_identical_across_runs(config, completed, tmp_path):
    """O horário da rodada não muda os resultados estocásticos. Ver Q74."""
    other = run_all(config, tmp_path, NOW + timedelta(seconds=1))
    assert (completed / "fronts.jsonl").read_bytes() == (
        other / "fronts.jsonl"
    ).read_bytes()


def test_runs_csv_equal_except_time(config, completed, tmp_path):
    """Apenas os dois campos de tempo podem diferir no CSV. Ver Q74."""
    other = run_all(config, tmp_path, NOW + timedelta(seconds=1))
    rows = [
        [
            {k: v for k, v in row.items() if k not in ("started_at", "seconds")}
            for row in read_rows(folder)
        ]
        for folder in (completed, other)
    ]
    assert rows[0] == rows[1]


def test_random_budget_matches_paired_ga_run(completed):
    """Cada random usa as avaliações do GA imediatamente anterior. Ver Q74."""
    rows = read_rows(completed)
    assert all(
        rows[i]["evaluations"] == rows[i + 1]["evaluations"]
        for i in range(0, len(rows), 2)
    )


def test_random_repeated_when_budget_unchanged(completed):
    """Variar cruzamento mantém o mesmo random em cada semente. Ver Q74."""
    fronts = read_lines(completed, "fronts.jsonl")
    assert fronts[1]["front"] == fronts[5]["front"]


def test_random_ga_columns_are_empty(completed):
    """A linha random não atribui parâmetros próprios do GA. Ver Q74."""
    row = read_rows(completed)[1]
    # O orçamento por requisito não vira coluna: fica no rótulo (Q78).
    ga = [name for name in asdict(GAConfig()) if name != "evaluations_per_requirement"]
    names = ga + ["generations_run", "last_change_generation"]
    assert all(row[name] == "" for name in names)


def test_random_histories_are_null(completed):
    """Random não inventa um histórico de gerações. Ver Q74."""
    line = read_lines(completed, "fronts.jsonl")[1]
    assert (line["archive_sizes"], line["infeasible_counts"]) == (None, None)


def test_seed_follows_q56(completed):
    """A primeira semente usa 100 vezes a semente da instância. Ver Q56 e Q74."""
    row = read_rows(completed)[0]
    assert int(row["seed"]) == 100 * int(row["instance_seed"])


def test_run_started_at_is_utc(record, setting):
    """O instante da execução tem fuso UTC explícito. Ver Q74."""
    result = run(record, setting, "ga", 17)
    assert datetime.fromisoformat(result.started_at).utcoffset() == timedelta(0)


def test_folder_time_is_converted_to_utc(config, tmp_path):
    """Horários equivalentes produzem o mesmo nome UTC. Ver Q74."""
    local = NOW.astimezone(timezone(timedelta(hours=-3)))
    assert run_all(config, tmp_path, local).name == execution_id(
        "exemplo", NOW, GitState.read(tmp_path)
    )


def test_naive_now_is_rejected(config, tmp_path):
    """Um horário sem fuso não depende do fuso da máquina. Ver Q74."""
    with pytest.raises(ValueError, match="fuso"):
        run_all(config, tmp_path, NOW.replace(tzinfo=None))


def test_references_disabled_are_null(config, tmp_path):
    """Desligar referências mantém uma linha por instância com null. Ver Q74."""
    folder = run_all(replace(config, references=False), tmp_path, NOW)
    assert all(
        row["exact_front"] is None and row["exact_seconds"] is None
        for row in read_lines(folder, "references.jsonl")
    )


def test_large_instance_reference_is_null(example, tmp_path):
    """Não chama força bruta acima de 20 requisitos. Ver Q13 e Q74."""
    data = json.loads(example.read_bytes())
    data["instance_sets"][0]["sizes"] = [21]
    example.write_text(json.dumps(data))
    path = tmp_path / "instances" / "exemplo.jsonl"
    path.unlink()
    InstanceSet.generate("exemplo", [21], 1, 90000).save(path)
    folder = run_all(
        ExperimentConfig.from_file(example), tmp_path, NOW, allow_dirty=True
    )
    assert read_lines(folder, "references.jsonl")[0]["exact_front"] is None


def test_ga_early_stop_pairs_budget(config, tmp_path):
    """Uma parada antecipada reduz também o orçamento do random. Ver Q70 e Q74."""
    base = replace(config.ga, max_evaluations=20)
    config = replace(config, ga=base)
    rows = read_rows(run_all(config, tmp_path, NOW))
    assert [int(r["evaluations"]) for r in rows] == [20] * 16


def test_runs_csv_records_budget_for_size(config, tmp_path):
    """A coluna max_evaluations traz o orçamento da instância: 10 + 10 · n (Q78)."""
    config = replace(config, variations=(("evaluations_per_requirement", (10,)),))
    rows = read_rows(run_all(config, tmp_path, NOW))
    label = "evaluations_per_requirement=10"
    budgets = {
        int(r["n"]): int(r["max_evaluations"])
        for r in rows
        if r["setting"] == label and r["algorithm"] == "ga"
    }
    assert budgets == {5: 60, 8: 90}


def test_ga_result_matches_direct_algorithm(record, setting):
    """O arcabouço preserva a execução direta com a mesma semente. Ver Q74."""
    expected = GeneticAlgorithm(setting.config).run(record.instance, random.Random(17))
    assert run(record, setting, "ga", 17).front == tuple(expected.archive.plans)


def test_config_is_frozen(config):
    """Configurações não mudam durante uma rodada. Ver Q74."""
    with pytest.raises(FrozenInstanceError):
        config.seeds = 3


def test_run_result_is_frozen(record, setting):
    """O resultado de uma execução não aceita atribuições. Ver Q74."""
    result = run(record, setting, "ga", 17)
    with pytest.raises(FrozenInstanceError):
        result.seed = 18


def test_csv_column_order(completed):
    """As colunas seguem o contrato dos brutos, sem campos extras. Ver Q74."""
    expected = (
        "run_id,set,instance,n,capacity,instance_seed,algorithm,setting,"
        "population_size,generations,mutation_chance,crossover_rate,"
        "tournament_size,dominance,max_evaluations,stagnation,penalty,bound_gap,"
        "seed,generations_run,evaluations,stop_reason,last_change_generation,"
        "archive_size,max_satisfaction,started_at,seconds"
    )
    assert (completed / "runs.csv").read_text().splitlines()[0] == expected


def test_cli_creates_raw_folder(example):
    """O ponto de entrada real imprime a pasta criada. Ver Q74."""
    result = subprocess.run(
        [sys.executable, "-m", "knapsack_ga.experiment", str(example)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert (Path(result.stdout.splitlines()[-1]) / "runs.csv").is_file()


def test_set_order_is_preserved(example, tmp_path):
    """A ordem dos conjuntos segue o JSON, independentemente dos nomes. Ver Q74."""
    data = json.loads(example.read_bytes())
    spec = dict(data["instance_sets"][0], name="antes", file="instances/antes.jsonl")
    data["instance_sets"].append(spec)
    example.write_text(json.dumps(data))
    InstanceSet.generate("antes", [5, 8], 1, 90000).save(tmp_path / spec["file"])
    rows = read_rows(
        run_all(ExperimentConfig.from_file(example), tmp_path, NOW, allow_dirty=True)
    )
    assert [row["set"] for row in rows] == ["exemplo"] * 16 + ["antes"] * 16


def test_written_runs_survive_next_failure(config, tmp_path, monkeypatch):
    """Uma queda na execução seguinte conserva os brutos já terminados. Ver Q74."""
    original = GeneticAlgorithm.run
    calls = []

    def interrupted(self, *args, **kwargs):
        """Interrompe o segundo GA após observar o primeiro par gravado. Ver Q74."""
        calls.append(1)
        if len(calls) == 2:
            folder = next((tmp_path / "results" / "raw").iterdir())
            assert len(read_rows(folder)) == 2
            assert len(read_lines(folder, "fronts.jsonl")) == 2
            raise RuntimeError("queda simulada")
        return original(self, *args, **kwargs)

    monkeypatch.setattr(GeneticAlgorithm, "run", interrupted)
    with pytest.raises(RuntimeError, match="queda simulada"):
        run_all(config, tmp_path, NOW)


def test_manifest_is_complete(completed):
    """Uma rodada terminada muda o status do manifesto para complete. Ver Q75."""
    assert json.loads((completed / "manifest.json").read_text())["status"] == "complete"


def test_manifest_hashes_outputs(completed):
    """Os hashes do manifesto identificam exatamente os brutos gravados. Ver Q75."""
    manifest = json.loads((completed / "manifest.json").read_text())
    assert manifest["outputs"] == {
        name: sha256_file(completed / name)
        for name in ("config.json", "runs.csv", "fronts.jsonl", "references.jsonl")
    }


def test_manifest_counts_match_outputs(completed):
    """O manifesto conta as execuções e referências gravadas. Ver Q75."""
    manifest = json.loads((completed / "manifest.json").read_text())
    assert manifest["counts"] == {"runs": 16, "references": 2}


def test_manifest_records_input_hashes(completed, config, tmp_path):
    """O manifesto identifica os bytes de cada conjunto usado. Ver Q75."""
    manifest = json.loads((completed / "manifest.json").read_text())
    assert manifest["instance_sets"][0]["sha256"] == sha256_file(
        tmp_path / config.instance_sets[0].file
    )


def test_dirty_tree_is_rejected(config, tmp_path):
    """Alterar um arquivo rastreado impede uma rodada oficial. Ver Q75."""
    (tmp_path / "uv.lock").write_bytes(b"alterado")
    with pytest.raises(ValueError, match="há mudanças não commitadas"):
        run_all(config, tmp_path, NOW)


def test_allowed_dirty_tree_is_marked(config, tmp_path):
    """A permissão explícita deixa a alteração visível no manifesto. Ver Q75."""
    (tmp_path / "uv.lock").write_bytes(b"alterado")
    folder = run_all(config, tmp_path, NOW, allow_dirty=True)
    assert json.loads((folder / "manifest.json").read_text())["git"]["dirty"] is True


def test_allowed_dirty_folder_is_marked(config, tmp_path):
    """A pasta de conferência termina em dirty quando há alterações. Ver Q75."""
    (tmp_path / "uv.lock").write_bytes(b"alterado")
    assert run_all(config, tmp_path, NOW, allow_dirty=True).name.endswith("-dirty")


def test_interrupted_manifest_stays_running(config, tmp_path, monkeypatch):
    """Uma queda não marca a rodada como concluída. Ver Q75."""

    def interrupted(self, *args, **kwargs):
        """Simula queda dentro do algoritmo. Ver Q75."""
        raise RuntimeError("queda simulada")

    monkeypatch.setattr(GeneticAlgorithm, "run", interrupted)
    with pytest.raises(RuntimeError, match="queda simulada"):
        run_all(config, tmp_path, NOW)
    folder = next((tmp_path / "results" / "raw").iterdir())
    assert json.loads((folder / "manifest.json").read_text())["status"] == "running"
