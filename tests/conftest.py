"""Fixtures compartilhadas: instâncias pequenas e um repositório do Git."""

import subprocess
from pathlib import Path

import pytest

from knapsack_ga.problem import Instance, Requirement


@pytest.fixture
def small_instance() -> Instance:
    """Três requisitos e ``C = 5``, com a fronteira calculada à mão.

    Requisitos (esforço, satisfação, risco): R1 = (2, 3, 2), R2 = (3, 4, 5) e
    R3 = (3, 5, 3). Cada um cabe sozinho e a lista inteira, 8 h, não cabe
    (Q5, Q6). Dos 8 planos, 6 são válidos e a fronteira tem 4: ``000`` (0, 0),
    ``100`` (3, 2), ``001`` (5, 3) e ``101`` (8, 5). ``010`` (4, 5) é dominado
    por ``001`` e por ``101``; ``110`` (7, 7) é dominado por ``101``.
    """
    return Instance(
        requirements=(
            Requirement(effort=2, satisfaction=3, risk=2),
            Requirement(effort=3, satisfaction=4, risk=5),
            Requirement(effort=3, satisfaction=5, risk=3),
        ),
        capacity=5,
    )


@pytest.fixture
def slides_instance() -> Instance:
    """Os requisitos A, B e C dos slides, com ``C = 6``: onde as regras divergem.

    A = (4, 6, 5), B = (3, 4, 2) e C = (2, 2, 1), em (esforço, satisfação,
    risco). Dos 8 planos, 6 são válidos: ``000`` (0, 0), ``001`` (2, 1),
    ``010`` (4, 2), ``011`` (6, 3), ``100`` (6, 5) e ``101`` (8, 6). Pela
    dominância fraca, B+C ``011`` domina A ``100`` (mesma satisfação, risco
    menor) e a fronteira tem 5 planos. Pela forte, o empate na satisfação
    protege A, e sobram os 6 (Q60).
    """
    return Instance(
        requirements=(
            Requirement(effort=4, satisfaction=6, risk=5),
            Requirement(effort=3, satisfaction=4, risk=2),
            Requirement(effort=2, satisfaction=2, risk=1),
        ),
        capacity=6,
    )


@pytest.fixture
def loose_instance() -> Instance:
    """Três requisitos e ``C = 5``, em que a relaxação passa do ótimo (Q76).

    Requisitos (esforço, satisfação, risco): (3, 4, 1), (3, 4, 1) e (4, 6, 1).
    Só cabe um requisito por vez, então o maior S inteiro é 6. A mochila
    contínua enche as 5 horas com um requisito de 3 h e 2/3 de outro e chega a
    4 + 8/3 = 22/3.
    """
    return Instance(
        requirements=(
            Requirement(effort=3, satisfaction=4, risk=1),
            Requirement(effort=3, satisfaction=4, risk=1),
            Requirement(effort=4, satisfaction=6, risk=1),
        ),
        capacity=5,
    )


def git(root: Path, *args: str) -> None:
    """Roda um comando do Git em ``root`` e falha se ele falhar."""
    subprocess.run(["git", *args], cwd=root, capture_output=True, check=True)


@pytest.fixture
def git_repo(tmp_path: Path) -> Path:
    """Um repositório do Git com um commit de dois arquivos de exemplo (Q75).

    O commit tem ``configs/exemplo.json`` e ``instances/exemplo.jsonl``. O
    nome e o e-mail ficam só neste repositório, para o commit funcionar em
    qualquer máquina.
    """
    git(tmp_path, "init", "--quiet")
    git(tmp_path, "config", "user.name", "Teste")
    git(tmp_path, "config", "user.email", "teste@example.com")
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs" / "exemplo.json").write_text("{}", encoding="utf-8")
    (tmp_path / "instances").mkdir()
    (tmp_path / "instances" / "exemplo.jsonl").write_text("", encoding="utf-8")
    git(tmp_path, "add", ".")
    git(tmp_path, "commit", "--quiet", "-m", "exemplo")
    return tmp_path


@pytest.fixture
def raw_folder(git_repo, monkeypatch, request):
    """Roda o exemplo pequeno com entradas commitadas e devolve os brutos. Ver Q77."""
    import json
    from datetime import UTC, datetime

    from knapsack_ga.experiment import ExperimentConfig, run_all
    from knapsack_ga.instances import InstanceSet, InstanceSetSpec

    monkeypatch.chdir(git_repo)
    root = Path(__file__).resolve().parents[1]
    data = json.loads((root / "configs" / "exemplo.json").read_bytes())
    data.update(getattr(request, "param", {}))
    path = git_repo / "configs" / "exemplo.json"
    path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    for item in data["instance_sets"]:
        spec = InstanceSetSpec.from_dict(item)
        target = git_repo / spec.file
        if target.exists():
            target.unlink()
        InstanceSet.generate(
            spec.name, spec.sizes, spec.per_size, spec.seed_offset, spec.generator
        ).save(target)
    (git_repo / "uv.lock").write_bytes((root / "uv.lock").read_bytes())
    git(git_repo, "add", ".")
    git(git_repo, "commit", "--quiet", "-m", "entradas experimentais pequenas")
    return run_all(
        ExperimentConfig.from_file(path),
        git_repo,
        datetime(2026, 10, 29, 12, 0, tzinfo=UTC),
    )
