"""Testes das regras do pacote por funcionalidade (Q83).

Os imports são lidos com ``ast``, sem rodar o código. A tabela ``ALLOWED`` é a
de "Quem pode importar quem" no ``context.md``.
"""

import ast
import importlib
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "src" / "knapsack_ga"

# Funcionalidades de que cada uma pode depender (Q83).
ALLOWED = {
    "problem": set(),
    "instances": {"problem"},
    "pareto": {"problem"},
    "ga": {"problem", "pareto"},
    "references": {"problem", "pareto", "ga"},
    "experiment": {"problem", "instances", "pareto", "ga", "references"},
}
# Uma funcionalidade é uma pasta do pacote com ``__init__.py``.
FEATURES = sorted(p.parent.name for p in PACKAGE.glob("*/__init__.py"))


def node_modules(node: ast.AST) -> list[str]:
    """Os módulos de um nó de import, pelo caminho completo.

    ``from knapsack_ga import ga`` conta como ``knapsack_ga.ga``.
    """
    if isinstance(node, ast.Import):
        return [alias.name for alias in node.names]
    if not isinstance(node, ast.ImportFrom) or not node.module:
        return []
    if node.module == "knapsack_ga":
        return [f"knapsack_ga.{alias.name}" for alias in node.names]
    return [node.module]


def imported_modules(path: Path) -> set[str]:
    """Os módulos que um arquivo importa, pelo caminho completo."""
    tree = ast.parse(path.read_text(encoding="utf-8"))
    return {module for node in ast.walk(tree) for module in node_modules(node)}


def feature_of(module: str) -> str | None:
    """A funcionalidade de um módulo do pacote, ou ``None`` se for de fora."""
    parts = module.split(".")
    if len(parts) > 1 and parts[0] == "knapsack_ga" and parts[1] in FEATURES:
        return parts[1]
    return None


def python_files() -> Iterator[Path]:
    """Os arquivos Python que usam o pacote, sem as dependências da interface."""
    yield from PACKAGE.rglob("*.py")
    for folder in ("app", "experiments", "study/implementacao"):
        yield from (ROOT / folder).glob("*.py")
    yield from (ROOT / "tests").rglob("*.py")


def public_api(feature: str) -> list[str]:
    """O ``__all__`` do pacote de uma funcionalidade, ou lista vazia."""
    package = importlib.import_module(f"knapsack_ga.{feature}")
    return list(getattr(package, "__all__", []))


def test_feature_dependencies_follow_table():
    """Uma funcionalidade só importa as que a sua linha da tabela permite."""
    wrong = [
        f"{feature} fora da tabela" for feature in FEATURES if feature not in ALLOWED
    ]
    wrong += [
        f"{path.relative_to(ROOT)} importa {other}"
        for feature in FEATURES
        for path in (PACKAGE / feature).rglob("*.py")
        for other in {feature_of(m) for m in imported_modules(path)} - {None}
        if other != feature and other not in ALLOWED.get(feature, set())
    ]
    assert wrong == []


def test_outside_code_imports_feature_packages():
    """Fora da pasta de uma funcionalidade, só se importa o pacote dela."""
    wrong = [
        f"{path.relative_to(ROOT)} importa {module}"
        for path in python_files()
        for module in imported_modules(path)
        if (feature := feature_of(module))
        and module != f"knapsack_ga.{feature}"
        and not path.is_relative_to(PACKAGE / feature)
    ]
    assert wrong == []


def test_every_feature_has_docstring():
    """Todo ``__init__.py`` de funcionalidade diz o que ela faz."""
    missing = [
        feature
        for feature in FEATURES
        if not ast.get_docstring(
            ast.parse((PACKAGE / feature / "__init__.py").read_text(encoding="utf-8"))
        )
    ]
    assert missing == []


def test_every_feature_declares_all():
    """Todo ``__init__.py`` de funcionalidade tem ``__all__``, e os nomes existem."""
    wrong = [
        f"{feature}: sem __all__" for feature in FEATURES if not public_api(feature)
    ]
    wrong += [
        f"{feature}.{name}"
        for feature in FEATURES
        for name in public_api(feature)
        if not hasattr(importlib.import_module(f"knapsack_ga.{feature}"), name)
    ]
    assert wrong == []


def test_context_md_has_a_section_per_feature():
    """O ``context.md`` tem uma subseção ``### `<pasta>/``` por funcionalidade."""
    lines = (ROOT / "context.md").read_text(encoding="utf-8").splitlines()
    missing = [feature for feature in FEATURES if f"### `{feature}/`" not in lines]
    assert missing == []


def test_context_md_lists_public_api():
    """Todo nome do ``__all__`` aparece, entre crases, no ``context.md``."""
    context = (ROOT / "context.md").read_text(encoding="utf-8")
    missing = [
        f"{feature}.{name}"
        for feature in FEATURES
        for name in public_api(feature)
        if f"`{name}`" not in context
    ]
    assert missing == []
