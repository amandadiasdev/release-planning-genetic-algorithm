"""Configurações experimentais e variações de um parâmetro por vez. Ver Q74."""

import json
import math
import re
from dataclasses import dataclass, fields, replace
from pathlib import Path

from knapsack_ga.ga import GAConfig
from knapsack_ga.instances import InstanceSet, InstanceSetSpec

GA_FIELDS = tuple(item.name for item in fields(GAConfig))
CONFIG_KEYS = {
    "name",
    "description",
    "instance_sets",
    "seeds",
    "algorithms",
    "references",
    "ga",
    "variations",
}
INTEGER_FIELDS = {
    "population_size",
    "generations",
    "tournament_size",
    "max_evaluations",
    "stagnation",
    "evaluations_per_requirement",
}
OPTIONAL_FIELDS = {
    "max_evaluations",
    "stagnation",
    "penalty",
    "bound_gap",
    "evaluations_per_requirement",
}


def _keys(data: dict, allowed: set, required: set) -> None:
    """Recusa objetos inválidos e chaves faltantes ou desconhecidas. Ver Q74."""
    if not isinstance(data, dict):
        raise ValueError("esperado um objeto JSON")
    if unknown := data.keys() - allowed:
        raise ValueError(f"chave desconhecida: {sorted(unknown)}")
    if missing := required - data.keys():
        raise ValueError(f"chave faltando: {sorted(missing)}")


def _ga_value(name: str, value: object) -> None:
    """Confere tipos antes das faixas de GAConfig, sem aceitar bool. Ver Q74."""
    if value is None and name in OPTIONAL_FIELDS:
        return
    if name == "dominance":
        if not isinstance(value, str):
            raise ValueError("dominance precisa ser texto")
    elif name in INTEGER_FIELDS:
        if type(value) is not int:
            raise ValueError(f"{name} precisa ser inteiro")
    elif type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{name} precisa ser um número finito")


def _ga_config(data: dict) -> GAConfig:
    """Valida as chaves, os tipos e as faixas dos parâmetros. Ver Q74."""
    _keys(data, set(GA_FIELDS), set())
    for name, value in data.items():
        _ga_value(name, value)
    return GAConfig(**data)


def _variations(data: dict, base: GAConfig) -> tuple:
    """Valida cada variação isoladamente, incluindo valores iguais à base. Ver Q74.

    Valores repetidos são recusados: dariam duas configurações com o mesmo
    rótulo, e as execuções delas não se distinguiriam em ``runs.csv``.
    """
    _keys(data, set(GA_FIELDS), set())
    result = []
    for name, values in data.items():
        if not isinstance(values, list):
            raise ValueError(f"variations.{name} precisa ser uma lista")
        for value in values:
            _ga_value(name, value)
            replace(base, **{name: value})
        if len(set(values)) != len(values):
            raise ValueError(f"variations.{name} não aceita repetição")
        result.append((name, tuple(values)))
    return tuple(result)


def load_set(spec: InstanceSetSpec, root: Path) -> InstanceSet:
    """Confere todos os dados e a procedência contra a especificação. Ver Q74."""
    path = root / spec.file
    actual = InstanceSet.load(path)
    expected = InstanceSet.generate(
        spec.name, spec.sizes, spec.per_size, spec.seed_offset, spec.generator
    )
    ordered = tuple(sorted(actual, key=lambda r: (r.instance.size, r.name)))
    if actual.name != expected.name or ordered != expected.records:
        raise ValueError(f"{path}: conjunto diferente da especificação")
    return actual


def _metadata(data: dict, path: Path) -> None:
    """Valida nome, descrição, sementes, algoritmos e referência. Ver Q74."""
    name = data["name"]
    if not isinstance(name, str) or re.fullmatch(r"[a-z0-9-]+", name) is None:
        raise ValueError("name usa apenas letras minúsculas, dígitos e hífen")
    if name != path.stem:
        raise ValueError("name precisa ser igual ao nome do arquivo")
    if not isinstance(data["description"], str) or not data["description"].strip():
        raise ValueError("description precisa ser um texto não vazio")
    if type(data["seeds"]) is not int or not 1 <= data["seeds"] <= 100:
        raise ValueError("seeds precisa ser um inteiro de 1 a 100")
    _algorithms(data["algorithms"])
    if type(data["references"]) is not bool:
        raise ValueError("references precisa ser booleano")


def _algorithms(values: list) -> None:
    """Recusa algoritmos desconhecidos, repetidos ou random sem ga. Ver Q74."""
    if not isinstance(values, list) or not values:
        raise ValueError("algorithms precisa ser uma lista não vazia")
    if any(value not in ("ga", "random") for value in values):
        raise ValueError("algorithms aceita apenas ga e random")
    if len(set(values)) != len(values):
        raise ValueError("algorithms não aceita repetição")
    if "random" in values and "ga" not in values:
        raise ValueError("random exige ga")


@dataclass(frozen=True)
class Setting:
    """Um rótulo e uma configuração imutável do GA. Ver Q74."""

    label: str
    config: GAConfig


@dataclass(frozen=True)
class ExperimentConfig:
    """Configuração validada, com os bytes originais para rastreabilidade. Ver Q74.

    Attributes:
        name: Identificador do experimento e nome do arquivo.
        description: Pergunta que o experimento responde.
        instance_sets: Especificações dos conjuntos na ordem da configuração.
        seeds: Quantidade de execuções por instância e configuração.
        algorithms: Algoritmos solicitados.
        references: Se calcula força bruta para n ≤ 20.
        ga: Configuração base do GA.
        variations: Pares de parâmetros e seus valores, sem produto cartesiano.
        source: Caminho absoluto da configuração original.
        content: Bytes lidos e validados, copiados para os brutos sem alterações.
    """

    name: str
    description: str
    instance_sets: tuple[InstanceSetSpec, ...]
    seeds: int
    algorithms: tuple[str, ...]
    references: bool
    ga: GAConfig
    variations: tuple
    source: Path
    content: bytes

    @classmethod
    def from_file(cls, path: Path) -> "ExperimentConfig":
        """Lê e valida configuração e JSONLs relativos ao diretório atual. Ver Q74.

        Args:
            path: Arquivo JSON; seu nome sem extensão deve ser ``name``.

        Returns:
            Configuração imutável, pronta para executar.

        Raises:
            ValueError: Se houver chaves, parâmetros ou conjuntos inválidos.
        """
        path = Path(path).resolve()
        try:
            content = path.read_bytes()
            data = json.loads(content)
            _keys(data, CONFIG_KEYS, CONFIG_KEYS - {"variations"})
            _metadata(data, path)
            specs = _sets(data["instance_sets"])
            for spec in specs:
                load_set(spec, Path.cwd())
            base = _ga_config(data["ga"])
            return cls(
                data["name"],
                data["description"],
                specs,
                data["seeds"],
                tuple(data["algorithms"]),
                data["references"],
                base,
                _variations(data.get("variations", {}), base),
                path,
                content,
            )
        except (OSError, ValueError, TypeError) as error:
            raise ValueError(f"{path}: {error}") from None

    def settings(self) -> list[Setting]:
        """Base e variações isoladas; ignora valores iguais à base. Ver Q74."""
        result = [Setting("padrão", self.ga)]
        for name, values in self.variations:
            for value in values:
                if value != getattr(self.ga, name):
                    result.append(
                        Setting(f"{name}={value}", replace(self.ga, **{name: value}))
                    )
        return result


def _sets(data: list) -> tuple[InstanceSetSpec, ...]:
    """Valida especificações e nomes únicos de conjuntos. Ver Q74."""
    if not isinstance(data, list) or not data:
        raise ValueError("instance_sets precisa ser uma lista não vazia")
    specs = tuple(InstanceSetSpec.from_dict(item) for item in data)
    if len({spec.name for spec in specs}) != len(specs):
        raise ValueError("nomes de conjuntos precisam ser únicos")
    return specs
