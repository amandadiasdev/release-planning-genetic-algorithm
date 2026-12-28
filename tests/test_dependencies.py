"""Confere versões exportadas, lock e Python sem executar uv. Ver Q84."""

import re
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
REQUIREMENTS = ["requirements.txt", "requirements-dev.txt"]
PIN = re.compile(r"^([A-Za-z][A-Za-z0-9_.-]*)==([^\s;\\]+)")


def package_lines(filename: str) -> list[str]:
    """Seleciona só linhas de pacotes, excluindo comentários e hashes. Ver Q84."""
    return [
        line
        for line in (ROOT / filename).read_text(encoding="utf-8").splitlines()
        if re.match(r"^[A-Za-z]", line)
    ]


def pins(filename: str) -> dict[str, str]:
    """Lê os pares nome e versão de um requirements exportado. Ver Q84."""
    return {
        match[1]: match[2]
        for line in package_lines(filename)
        if (match := PIN.match(line))
    }


def locked_packages() -> dict[str, str]:
    """Lê as versões dos pacotes registradas pelo uv. Ver Q84."""
    data = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    return {package["name"]: package["version"] for package in data["package"]}


def test_runtime_requirements_are_pinned():
    """Cada pacote de execução tem versão exata, sem faixas. Ver Q84."""
    lines = package_lines("requirements.txt")
    assert lines and all(PIN.match(line) for line in lines)


def test_dev_requirements_are_pinned():
    """Cada pacote de desenvolvimento tem versão exata. Ver Q84."""
    lines = package_lines("requirements-dev.txt")
    assert lines and all(PIN.match(line) for line in lines)


@pytest.mark.parametrize("filename", REQUIREMENTS)
def test_requirements_match_lock(filename):
    """As versões exportadas coincidem com as do lock. Ver Q84."""
    lock = locked_packages()
    assert all(lock.get(name) == version for name, version in pins(filename).items())


def test_dev_requirements_cover_lock():
    """O export de desenvolvimento cobre o lock, exceto o projeto. Ver Q84."""
    assert set(pins("requirements-dev.txt")) == set(locked_packages()) - {"knapsack-ga"}


def test_runtime_requirements_have_no_dev_tools():
    """Ferramentas de desenvolvimento não entram no export de execução. Ver Q84."""
    assert (
        not {"black", "ruff", "complexipy", "pytest"} & pins("requirements.txt").keys()
    )


def test_python_version_satisfies_requires_python():
    """O Python selecionado atende ao mínimo declarado pelo projeto. Ver Q84."""
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    minimum = re.fullmatch(r">=(\d+)\.(\d+)", project["project"]["requires-python"])
    assert minimum is not None
    selected = tuple(
        map(int, (ROOT / ".python-version").read_text().strip().split("."))
    )
    assert selected >= tuple(map(int, minimum.groups()))
