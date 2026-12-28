"""De onde vem cada resultado: commit, ambiente e hashes dos arquivos (Q75).

O texto-aula das Aulas 13 a 15 (seção 5.1, lâmina 15) pede que o registro de
uma execução guarde as instâncias, os algoritmos e parâmetros, as sementes, a
versão do código e o ambiente. ``GitState`` lê a versão do código,
``Environment`` lê o ambiente e ``Manifest`` junta tudo no ``manifest.json``
da pasta de cada execução.
"""

import hashlib
import json
import os
import platform
import subprocess
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

# Pacotes cujas versões entram no ambiente (Q75). O uv.lock trava o resto (Q84).
PACKAGES = ("knapsack-ga", "matplotlib")


def sha256_bytes(data: bytes) -> str:
    """O SHA-256 de ``data``, em hexadecimal (Q75)."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    """O SHA-256 do conteúdo do arquivo, em hexadecimal (Q75)."""
    return sha256_bytes(Path(path).read_bytes())


def processor() -> str:
    """O nome do processador, para registrar onde o tempo foi medido (Q27)."""
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.exists():
        for line in cpuinfo.read_text().splitlines():
            if line.startswith("model name"):
                return line.split(":", 1)[1].strip()
    return platform.processor() or "desconhecido"


def _git(root: Path, *args: str) -> str:
    """Roda um comando do Git em ``root`` e devolve a saída sem espaços nas pontas.

    Raises:
        RuntimeError: Se ``root`` não estiver num repositório do Git.
    """
    result = subprocess.run(
        ["git", *args], cwd=root, capture_output=True, text=True, check=False
    )
    if result.returncode != 0:
        raise RuntimeError(f"{root} não está num repositório do Git")
    return result.stdout.strip()


@dataclass(frozen=True)
class GitState:
    """A versão do código que gerou um resultado (Q75).

    Attributes:
        commit: O hash completo do commit, com 40 caracteres.
        short: Os 7 primeiros caracteres do commit.
        branch: O nome do branch atual.
        dirty: Se algum arquivo rastreado tem mudança não commitada.
    """

    commit: str
    short: str
    branch: str
    dirty: bool

    @classmethod
    def read(cls, root: Path) -> "GitState":
        """Lê o commit, o branch e se a árvore está suja.

        Arquivo não rastreado não suja a árvore, porque a própria pasta de
        resultados nasce não rastreada.

        Args:
            root: Uma pasta dentro do repositório.

        Raises:
            RuntimeError: Se ``root`` não estiver num repositório do Git.
        """
        commit = _git(root, "rev-parse", "HEAD")
        return cls(
            commit=commit,
            short=commit[:7],
            branch=_git(root, "rev-parse", "--abbrev-ref", "HEAD"),
            dirty=bool(_git(root, "status", "--porcelain", "--untracked-files=no")),
        )

    def to_dict(self) -> dict:
        """O commit, o branch e a sujeira, como no ``manifest.json``."""
        return {"commit": self.commit, "branch": self.branch, "dirty": self.dirty}


def _package_versions() -> dict[str, str]:
    """As versões instaladas de ``PACKAGES``; ausente vira ``"ausente"``."""
    versions = {}
    for name in PACKAGES:
        try:
            versions[name] = version(name)
        except PackageNotFoundError:
            versions[name] = "ausente"
    return versions


@dataclass(frozen=True)
class Environment:
    """Onde um resultado foi gerado: Python, máquina e bibliotecas (Q75).

    Attributes:
        python: A versão do Python.
        implementation: A implementação do Python, como ``CPython``.
        platform: O sistema operacional, por ``platform.platform()``.
        machine: A arquitetura, como ``x86_64``.
        processor: O nome do processador (Q27).
        cpu_count: Quantos processadores lógicos a máquina tem.
        packages: A versão de cada pacote de ``PACKAGES``.
        lock_sha256: O SHA-256 do ``uv.lock``, que identifica todas as
            versões travadas (Q84).
    """

    python: str
    implementation: str
    platform: str
    machine: str
    processor: str
    cpu_count: int | None
    packages: dict[str, str]
    lock_sha256: str

    @classmethod
    def read(cls, root: Path) -> "Environment":
        """Lê o ambiente atual e o hash de ``root / "uv.lock"``."""
        return cls(
            python=platform.python_version(),
            implementation=platform.python_implementation(),
            platform=platform.platform(),
            machine=platform.machine(),
            processor=processor(),
            cpu_count=os.cpu_count(),
            packages=_package_versions(),
            lock_sha256=sha256_file(Path(root) / "uv.lock"),
        )


def execution_id(name: str, now: datetime, git: GitState) -> str:
    """O nome da pasta de uma execução: nome, horário UTC e commit (Q75).

    Args:
        name: O nome da configuração.
        now: O início da execução, com fuso.
        git: A versão do código.

    Returns:
        ``f"{name}-{now:%Y%m%dT%H%M%SZ}-{short}"``, com ``-dirty`` no fim
        quando a árvore está suja.
    """
    stamp = now.astimezone(UTC)
    suffix = "-dirty" if git.dirty else ""
    return f"{name}-{stamp:%Y%m%dT%H%M%SZ}-{git.short}{suffix}"


@dataclass(frozen=True)
class Manifest:
    """O ``manifest.json`` de uma execução, com os cinco itens da aula (Q75).

    ``status`` é ``"running"`` enquanto a execução roda, para que uma queda
    deixe registro, e ``"complete"`` no fim. Os campos do fim ficam ``None``
    até lá.

    Attributes:
        execution_id: O nome da pasta da execução.
        status: ``"running"`` ou ``"complete"``.
        command: O comando que iniciou a execução.
        git: A versão do código.
        started_at: O início, com fuso, em ISO 8601.
        environment: O ambiente.
        config: O arquivo de configuração e o seu SHA-256.
        instance_sets: Nome, arquivo, SHA-256 e tamanho de cada conjunto.
        seeds: A regra das sementes e quantas por instância.
        finished_at: O fim, com fuso, em ISO 8601.
        duration_seconds: A duração em segundos.
        counts: Quantas execuções e referências foram gravadas.
        outputs: O SHA-256 de cada arquivo gravado, pelo nome.
    """

    execution_id: str
    status: str
    command: str
    git: GitState
    started_at: str
    environment: Environment
    config: dict
    instance_sets: list[dict]
    seeds: dict
    finished_at: str | None = None
    duration_seconds: float | None = None
    counts: dict = field(default_factory=dict)
    outputs: dict[str, str] = field(default_factory=dict)

    def to_json(self) -> str:
        """O manifesto indentado, com as chaves na ordem da Q75."""
        data = {
            "schema": 1,
            "execution_id": self.execution_id,
            "status": self.status,
            "command": self.command,
            "git": self.git.to_dict(),
            "started_at": self.started_at,
            "finished_at": self.finished_at,
            "duration_seconds": self.duration_seconds,
            "environment": asdict(self.environment),
            "config": self.config,
            "instance_sets": self.instance_sets,
            "seeds": self.seeds,
            "counts": self.counts,
            "outputs": self.outputs,
        }
        return json.dumps(data, ensure_ascii=False, indent=2)
