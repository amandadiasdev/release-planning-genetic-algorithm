"""Testes da proveniência: hashes, commit, ambiente e manifesto (Q75)."""

import csv
import json
import subprocess
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace

import pytest

import make_report
from knapsack_ga import experiment
from knapsack_ga.experiment import (
    Environment,
    ExperimentConfig,
    GitState,
    Manifest,
    execution_id,
    sha256_bytes,
    sha256_file,
)
from knapsack_ga.instances import InstanceSet

ABC_SHA256 = "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"


def test_sha256_known_value():
    """O SHA-256 de ``abc`` é o valor de referência do padrão."""
    assert sha256_bytes(b"abc") == ABC_SHA256


def test_sha256_file_matches_bytes(tmp_path):
    """O hash do arquivo é o hash dos seus bytes."""
    path = tmp_path / "abc.txt"
    path.write_bytes(b"abc")
    assert sha256_file(path) == ABC_SHA256


def test_git_state_commit(git_repo):
    """O commit é o de ``git rev-parse HEAD``."""
    head = subprocess.run(
        ["git", "rev-parse", "HEAD"], cwd=git_repo, capture_output=True, text=True
    ).stdout.strip()
    assert GitState.read(git_repo).commit == head


def test_git_state_short_is_seven_characters(git_repo):
    """O commit curto são os 7 primeiros caracteres do completo."""
    state = GitState.read(git_repo)
    assert state.short == state.commit[:7]


def test_git_state_clean_tree(git_repo):
    """Logo depois do commit, a árvore está limpa."""
    assert GitState.read(git_repo).dirty is False


def test_git_state_dirty_after_tracked_change(git_repo):
    """Mudar um arquivo rastreado suja a árvore."""
    (git_repo / "configs" / "exemplo.json").write_text("[]", encoding="utf-8")
    assert GitState.read(git_repo).dirty is True


def test_git_state_ignores_untracked_file(git_repo):
    """Arquivo não rastreado, como a pasta de resultados, não suja a árvore."""
    (git_repo / "novo.txt").write_text("x", encoding="utf-8")
    assert GitState.read(git_repo).dirty is False


def test_git_state_outside_repository(tmp_path):
    """Fora de um repositório, a leitura falha com a mensagem."""
    with pytest.raises(RuntimeError, match="repositório do Git"):
        GitState.read(tmp_path)


def test_environment_hashes_lock(tmp_path):
    """O ambiente guarda o SHA-256 do ``uv.lock`` (Q84)."""
    (tmp_path / "uv.lock").write_bytes(b"abc")
    assert Environment.read(tmp_path).lock_sha256 == ABC_SHA256


def test_environment_lists_packages(tmp_path):
    """O ambiente traz a versão do pacote e do matplotlib."""
    (tmp_path / "uv.lock").write_bytes(b"")
    packages = Environment.read(tmp_path).packages
    assert set(packages) == {"knapsack-ga", "matplotlib"}


def state(dirty: bool = False) -> GitState:
    """Um ``GitState`` de exemplo, sem precisar de repositório."""
    return GitState(
        commit="1a2b3c4" + "0" * 33, short="1a2b3c4", branch="m", dirty=dirty
    )


START = datetime(2026, 10, 28, 11, 3, 12, tzinfo=timezone(timedelta(hours=-3)))


def test_execution_id_ends_with_short_commit():
    """O nome da execução termina com o commit curto."""
    assert execution_id("exemplo", START, state()).endswith("-1a2b3c4")


def test_execution_id_uses_utc():
    """O horário do nome é o de UTC: 11h03 em UTC−3 vira 14h03."""
    name = execution_id("sensibilidade", START, state())
    assert name == "sensibilidade-20261028T140312Z-1a2b3c4"


def test_execution_id_marks_dirty():
    """Com a árvore suja, o nome termina com ``-dirty``."""
    assert execution_id("exemplo", START, state(dirty=True)).endswith("-dirty")


def manifest(tmp_path) -> Manifest:
    """Um manifesto ainda rodando, de exemplo."""
    (tmp_path / "uv.lock").write_bytes(b"")
    return Manifest(
        execution_id="exemplo-20261028T140312Z-1a2b3c4",
        status="running",
        command="python -m knapsack_ga.experiment configs/exemplo.json",
        git=state(),
        started_at=START.isoformat(),
        environment=Environment.read(tmp_path),
        config={"file": "configs/exemplo.json", "sha256": ABC_SHA256},
        instance_sets=[],
        seeds={"rule": "100 * semente_da_instancia + k (Q56)", "per_instance": 10},
    )


def test_manifest_keys_in_order(tmp_path):
    """As chaves do JSON seguem a ordem da Q75."""
    data = json.loads(manifest(tmp_path).to_json())
    assert list(data) == [
        "schema",
        "execution_id",
        "status",
        "command",
        "git",
        "started_at",
        "finished_at",
        "duration_seconds",
        "environment",
        "config",
        "instance_sets",
        "seeds",
        "counts",
        "outputs",
    ]


def test_manifest_git_has_no_short_commit(tmp_path):
    """O ``git`` do manifesto tem commit, branch e sujeira, sem o curto."""
    data = json.loads(manifest(tmp_path).to_json())
    assert list(data["git"]) == ["commit", "branch", "dirty"]


def test_running_manifest_has_no_finish(tmp_path):
    """Enquanto roda, o manifesto não tem fim nem duração."""
    data = json.loads(manifest(tmp_path).to_json())
    assert data["finished_at"] is None and data["duration_seconds"] is None


def test_make_report_processor_unchanged():
    """``make_report`` usa o ``processor`` da proveniência, sem cópia."""
    assert make_report.processor is experiment.processor


@pytest.fixture
def provenance_config(git_repo, monkeypatch):
    """Prepara entradas pequenas e commitadas para testar a integração. Ver Q75."""
    monkeypatch.chdir(git_repo)
    root = Path(__file__).resolve().parents[2]
    path = git_repo / "configs" / "exemplo.json"
    path.write_bytes((root / "configs" / "exemplo.json").read_bytes())
    instances = git_repo / "instances" / "exemplo.jsonl"
    instances.unlink()
    InstanceSet.generate("exemplo", [5, 8], 1, 90000).save(instances)
    (git_repo / "uv.lock").write_bytes((root / "uv.lock").read_bytes())
    subprocess.run(["git", "add", "."], cwd=git_repo, check=True, capture_output=True)
    subprocess.run(
        ["git", "commit", "-qm", "entradas de proveniência"],
        cwd=git_repo,
        check=True,
        capture_output=True,
    )
    return ExperimentConfig.from_file(path)


@pytest.fixture
def provenance_folder(provenance_config, git_repo):
    """Roda o exemplo completo numa árvore limpa. Ver Q75."""
    return experiment.run_all(provenance_config, git_repo, START)


def manifest_data(folder):
    """Lê o manifesto gravado, pelo formato público JSON. Ver Q75."""
    return json.loads((folder / "manifest.json").read_text(encoding="utf-8"))


def csv_rows(folder):
    """Lê as linhas brutas sem incluir o cabeçalho. Ver Q75."""
    with (folder / "runs.csv").open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_manifest_status_complete(provenance_folder):
    """Uma execução terminada deixa o manifesto completo. Ver Q75."""
    assert manifest_data(provenance_folder)["status"] == "complete"


def test_manifest_hashes_match_files(provenance_folder):
    """Cada hash de saída identifica os bytes que foram gravados. Ver Q75."""
    outputs = manifest_data(provenance_folder)["outputs"]
    assert outputs == {
        name: sha256_file(provenance_folder / name)
        for name in ("config.json", "runs.csv", "fronts.jsonl", "references.jsonl")
    }


def test_manifest_counts_match_lines(provenance_folder):
    """As contagens do manifesto coincidem com os arquivos brutos. Ver Q75."""
    counts = manifest_data(provenance_folder)["counts"]
    references = (provenance_folder / "references.jsonl").read_text().splitlines()
    assert counts == {
        "runs": len(csv_rows(provenance_folder)),
        "references": len(references),
    }


def test_manifest_records_current_commit(provenance_folder, git_repo):
    """A execução guarda o commit completo da árvore usada. Ver Q75."""
    assert (
        manifest_data(provenance_folder)["git"]["commit"]
        == GitState.read(git_repo).commit
    )


def test_manifest_instance_count_uses_schema_key(provenance_folder):
    """A quantidade de instâncias usa a chave instances da especificação. Ver Q75."""
    assert manifest_data(provenance_folder)["instance_sets"][0] == {
        "name": "exemplo",
        "file": "instances/exemplo.jsonl",
        "sha256": sha256_file(
            provenance_folder.parents[2] / "instances" / "exemplo.jsonl"
        ),
        "instances": 2,
    }


def test_manifest_preserves_started_at_offset(provenance_folder):
    """O início mantém o fuso informado, com precisão de segundos. Ver Q75."""
    assert manifest_data(provenance_folder)["started_at"] == START.isoformat(
        timespec="seconds"
    )


def test_manifest_finished_at_has_offset(provenance_folder):
    """O fim inclui explicitamente o fuso da máquina. Ver Q75."""
    stamp = manifest_data(provenance_folder)["finished_at"]
    assert datetime.fromisoformat(stamp).tzinfo is not None


def test_manifest_finished_at_has_seconds_precision(provenance_folder):
    """O horário final não contém microssegundos. Ver Q75."""
    stamp = manifest_data(provenance_folder)["finished_at"]
    assert datetime.fromisoformat(stamp).microsecond == 0


def test_run_all_refuses_dirty_tree(provenance_config, git_repo):
    """Uma mudança rastreada exige commit ou permissão explícita. Ver Q75."""
    (git_repo / "uv.lock").write_bytes(b"alterado")
    with pytest.raises(
        ValueError,
        match="há mudanças não commitadas; commite antes ou use --allow-dirty",
    ):
        experiment.run_all(provenance_config, git_repo, START)


@pytest.mark.parametrize("staged", [False, True])
def test_allow_dirty_saves_diff(provenance_config, git_repo, staged):
    """O diff salvo inclui alterações rastreadas, staged ou unstaged. Ver Q75."""
    lock = git_repo / "uv.lock"
    lock.write_bytes(lock.read_bytes() + b"\n# alterado\n")
    if staged:
        subprocess.run(["git", "add", "uv.lock"], cwd=git_repo, check=True)
    expected = subprocess.run(
        ["git", "diff", "HEAD"], cwd=git_repo, capture_output=True, check=True
    ).stdout
    folder = experiment.run_all(provenance_config, git_repo, START, allow_dirty=True)
    assert (folder / "uncommitted.diff").read_bytes() == expected


def test_dirty_diff_is_hashed(provenance_config, git_repo):
    """O manifesto também identifica o arquivo de alterações locais. Ver Q75."""
    (git_repo / "uv.lock").write_bytes(b"alterado")
    folder = experiment.run_all(provenance_config, git_repo, START, allow_dirty=True)
    assert manifest_data(folder)["outputs"]["uncommitted.diff"] == sha256_file(
        folder / "uncommitted.diff"
    )


def test_clean_run_has_no_diff(provenance_folder):
    """Uma árvore limpa não produz arquivo de alterações locais. Ver Q75."""
    assert not (provenance_folder / "uncommitted.diff").exists()


def test_failed_diff_raises_runtime_error(provenance_config, git_repo, monkeypatch):
    """Se ``git diff HEAD`` falhar, o erro é curto, sem traceback. Ver Q75."""
    (git_repo / "uv.lock").write_bytes(b"alterado")
    failed = subprocess.CompletedProcess(["git", "diff", "HEAD"], 1, b"", b"erro")
    monkeypatch.setattr(
        "knapsack_ga.experiment.runner.subprocess",
        SimpleNamespace(run=lambda *args, **kwargs: failed),
    )
    with pytest.raises(RuntimeError, match="git diff HEAD falhou"):
        experiment.run_all(provenance_config, git_repo, START, allow_dirty=True)


@pytest.fixture
def crashed_folder(provenance_config, git_repo, monkeypatch):
    """Interrompe run na terceira chamada, após gravar o primeiro par. Ver Q75."""
    calls = []
    original = experiment.run

    def fail_on_third(*args, **kwargs):
        """Deixa as duas primeiras chamadas terminarem normalmente. Ver Q75."""
        calls.append(1)
        if len(calls) == 3:
            raise RuntimeError("queda na terceira execução")
        return original(*args, **kwargs)

    monkeypatch.setattr("knapsack_ga.experiment.runner.run", fail_on_third)
    with pytest.raises(RuntimeError, match="terceira execução"):
        experiment.run_all(provenance_config, git_repo, START)
    return next((git_repo / "results" / "raw").iterdir())


def test_crash_leaves_running_manifest(crashed_folder):
    """Uma queda na terceira execução deixa a rodada em running. Ver Q75."""
    assert manifest_data(crashed_folder)["status"] == "running"


def test_crash_keeps_written_rows(crashed_folder):
    """As duas execuções anteriores à queda permanecem no CSV. Ver Q75."""
    assert [row["run_id"] for row in csv_rows(crashed_folder)] == ["1", "2"]


def test_crash_keeps_written_fronts(crashed_folder):
    """As fronteiras das duas execuções anteriores também sobrevivem. Ver Q75."""
    lines = (crashed_folder / "fronts.jsonl").read_text().splitlines()
    assert [json.loads(line)["run_id"] for line in lines] == [1, 2]
