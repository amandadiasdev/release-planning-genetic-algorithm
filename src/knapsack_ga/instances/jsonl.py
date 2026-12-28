"""Conjuntos JSONL com formato canônico, sementes e hash dos bytes. Ver Q73."""

import hashlib
import json
import random
import re
from collections.abc import Iterator, Sequence
from dataclasses import dataclass, field
from pathlib import Path

from knapsack_ga.instances.generator import GeneratorSpec, InstanceGenerator
from knapsack_ga.problem import Instance, Requirement

RECORD_KEYS = (
    "schema",
    "set",
    "name",
    "n",
    "seed",
    "generator",
    "capacity",
    "requirements",
)
SET_KEYS = {"name", "file", "sizes", "per_size", "seed_offset", "generator"}


def require_name(value: str) -> None:
    """Recusa nomes vazios ou de tipos diferentes de texto. Ver Q73."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError("nome precisa ser um texto não vazio")


def check_keys(data: dict, allowed: set, required: set) -> None:
    """Recusa chaves faltantes e desconhecidas de um objeto. Ver Q73."""
    if not isinstance(data, dict):
        raise ValueError("esperado um objeto JSON")
    missing = required - data.keys()
    unknown = data.keys() - allowed
    if missing:
        raise ValueError(f"chave faltando: {', '.join(sorted(missing))}")
    if unknown:
        names = ", ".join(sorted(str(key) for key in unknown))
        raise ValueError(f"chave desconhecida: {names}")


def read_instance(data: dict) -> Instance:
    """Monta os requisitos e deixa o modelo conferir Q5 e Q6. Ver Q73."""
    rows = data["requirements"]
    if not isinstance(rows, list):
        raise ValueError("requirements precisa ser uma lista")
    if any(not isinstance(row, list) or len(row) != 3 for row in rows):
        raise ValueError(
            "cada requisito precisa ser uma lista [esforço, satisfação, risco]"
        )
    if type(data["n"]) is not int or data["n"] != len(rows):
        raise ValueError("n diferente do número de requisitos")
    return Instance(tuple(Requirement(*row) for row in rows), data["capacity"])


@dataclass(frozen=True)
class InstanceRecord:
    """Uma instância com nome, conjunto e procedência opcional. Ver Q73.

    Attributes:
        set_name: Nome do conjunto.
        name: Identificador nNNN_iI, com o tamanho da instância.
        instance: Requisitos e capacidade, já validados pelo modelo.
        seed: Semente do gerador, ou None para dados feitos à mão.
        spec: Parâmetros do gerador, ou None para dados feitos à mão.
    """

    set_name: str
    name: str
    instance: Instance
    seed: int | None = None
    spec: GeneratorSpec | None = None

    def __post_init__(self) -> None:
        """Valida os nomes e os metadados, sem gerar dados novos. Ver Q73."""
        require_name(self.set_name)
        require_name(self.name)
        if not isinstance(self.instance, Instance):
            raise ValueError("instance precisa ser uma Instance")
        if re.fullmatch(rf"n{self.instance.size:03d}_i[0-9]+", self.name) is None:
            raise ValueError("nome da instância precisa seguir n{n:03d}_i{i}")
        if self.seed is not None and type(self.seed) is not int:
            raise ValueError("seed precisa ser inteiro ou null")
        if self.spec is not None and not isinstance(self.spec, GeneratorSpec):
            raise ValueError("generator precisa ser GeneratorSpec ou null")

    def to_json_line(self) -> str:
        """Serializa na ordem da tabela, compactado e terminado em LF. Ver Q73."""
        data = {
            "schema": 1,
            "set": self.set_name,
            "name": self.name,
            "n": self.instance.size,
            "seed": self.seed,
            "generator": None if self.spec is None else self.spec.to_dict(),
            "capacity": self.instance.capacity,
            "requirements": [
                [r.effort, r.satisfaction, r.risk] for r in self.instance.requirements
            ],
        }
        return json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n"

    @classmethod
    def from_json_line(cls, line: str) -> "InstanceRecord":
        """Recusa JSON, versão, campos e instâncias inválidos. Ver Q73.

        Raises:
            ValueError: Se a linha não respeitar o formato ou o modelo.
        """
        try:
            data = json.loads(line)
        except (json.JSONDecodeError, TypeError) as error:
            raise ValueError(f"JSON inválido: {error}") from None
        check_keys(data, set(RECORD_KEYS), set(RECORD_KEYS))
        if type(data["schema"]) is not int or data["schema"] != 1:
            raise ValueError("schema precisa ser 1")
        spec = data["generator"]
        return cls(
            data["set"],
            data["name"],
            read_instance(data),
            data["seed"],
            None if spec is None else GeneratorSpec.from_dict(spec),
        )


def generation_sizes(
    sizes: Sequence[int], per_size: int, seed_offset: int
) -> tuple[int, ...]:
    """Valida a regra que evita colisões e ordena os tamanhos. Ver Q73."""
    if not isinstance(sizes, (list, tuple)) or not sizes:
        raise ValueError("sizes precisa ser uma lista não vazia de tamanhos")
    if any(type(n) is not int or n < 2 for n in sizes):
        raise ValueError("tamanhos precisam ser inteiros >= 2")
    if len(set(sizes)) != len(sizes):
        raise ValueError("tamanhos precisam ser distintos")
    if type(per_size) is not int or not 1 <= per_size <= 10:
        raise ValueError("per_size precisa ser um inteiro de 1 a 10")
    if type(seed_offset) is not int:
        raise ValueError("seed_offset precisa ser inteiro")
    return tuple(sorted(sizes))


def check_member(record: InstanceRecord, name: str, seen: set[str]) -> None:
    """Recusa registros de outro conjunto e nomes repetidos. Ver Q73."""
    if not isinstance(record, InstanceRecord):
        raise ValueError("registro precisa ser InstanceRecord")
    if record.set_name != name:
        raise ValueError(f"registro {record.name} pertence a outro conjunto")
    if record.name in seen:
        raise ValueError(f"nome repetido: {record.name}")
    seen.add(record.name)


def load_line(
    raw: bytes, path: Path, number: int, name: str | None, seen: set[str]
) -> InstanceRecord:
    """Acrescenta arquivo e linha aos erros de formato e associação. Ver Q73."""
    try:
        record = InstanceRecord.from_json_line(raw.decode("utf-8"))
        check_member(record, record.set_name if name is None else name, seen)
        return record
    except ValueError as error:
        raise ValueError(f"{path}:{number}: {error}") from None


@dataclass(frozen=True)
class InstanceSet:
    """Um conjunto não vazio de registros com nomes únicos. Ver Q73.

    Attributes:
        name: Nome compartilhado por todos os registros.
        records: Tupla de registros, na ordem do arquivo.
    """

    name: str
    records: tuple[InstanceRecord, ...]

    def __post_init__(self) -> None:
        """Guarda uma tupla e confere associação e unicidade. Ver Q73."""
        require_name(self.name)
        object.__setattr__(self, "records", tuple(self.records))
        if not self.records:
            raise ValueError("conjunto precisa ter pelo menos uma instância")
        seen = set()
        for record in self.records:
            check_member(record, self.name, seen)

    def __len__(self) -> int:
        """Quantidade de instâncias do conjunto. Ver Q73."""
        return len(self.records)

    def __iter__(self) -> Iterator[InstanceRecord]:
        """Percorre os registros na ordem do arquivo. Ver Q73."""
        return iter(self.records)

    def get(self, name: str) -> InstanceRecord:
        """Busca um registro pelo nome, com erro claro quando faltar. Ver Q73.

        Raises:
            KeyError: Se não existir registro com esse nome.
        """
        for record in self.records:
            if record.name == name:
                return record
        raise KeyError(f"instância {name!r} não encontrada no conjunto {self.name!r}")

    def save(self, path: Path) -> str:
        """Grava bytes UTF-8 canônicos e devolve seu SHA-256. Ver Q73.

        Raises:
            ValueError: Se já houver conteúdo diferente, sem sobrescrevê-lo.
        """
        path = Path(path)
        data = "".join(record.to_json_line() for record in self.records).encode("utf-8")
        path.parent.mkdir(parents=True, exist_ok=True)
        try:
            with path.open("xb") as file:
                file.write(data)
        except FileExistsError:
            if path.read_bytes() != data:
                raise ValueError(
                    f"{path}: já existe e é diferente; "
                    "apague à mão se a mudança for intencional"
                ) from None
        return hashlib.sha256(data).hexdigest()

    @classmethod
    def load(cls, path: Path) -> "InstanceSet":
        """Lê linha por linha, identificando arquivo e linha dos erros. Ver Q73.

        Raises:
            ValueError: Se o arquivo não puder ser lido ou contiver dados inválidos.
        """
        path = Path(path)
        records = []
        seen = set()
        name = None
        try:
            with path.open("rb") as file:
                for number, raw in enumerate(file, 1):
                    record = load_line(raw, path, number, name, seen)
                    records.append(record)
                    name = record.set_name
        except OSError as error:
            raise ValueError(f"{path}:1: {error}") from None
        if not records:
            raise ValueError(f"{path}:1: conjunto vazio")
        return cls(name, tuple(records))

    def verify(self) -> None:
        """Recria os registros com semente e gerador para detectar alterações. Ver Q73.

        Raises:
            ValueError: Se os requisitos ou a capacidade não coincidirem.
        """
        for record in self.records:
            if record.seed is not None and record.spec is not None:
                expected = InstanceGenerator(record.spec).generate(
                    record.instance.size, random.Random(record.seed)
                )
                if expected != record.instance:
                    raise ValueError(
                        f"{record.name}: instância diferente da regenerada"
                    )

    @classmethod
    def generate(
        cls,
        name: str,
        sizes: Sequence[int],
        per_size: int,
        seed_offset: int,
        spec: GeneratorSpec | None = None,
    ) -> "InstanceSet":
        """Gera em ordem crescente, com semente offset + 10*n + i. Ver Q73."""
        sizes = generation_sizes(sizes, per_size, seed_offset)
        generator = InstanceGenerator(spec)
        records = []
        for size in sizes:
            for index in range(per_size):
                seed = seed_offset + 10 * size + index
                instance = generator.generate(size, random.Random(seed))
                records.append(
                    InstanceRecord(
                        name, f"n{size:03d}_i{index}", instance, seed, generator.spec
                    )
                )
        return cls(name, tuple(records))


@dataclass(frozen=True)
class InstanceSetSpec:
    """Configuração de um conjunto, com arquivo relativo ao diretório atual. Ver Q73.

    Attributes:
        name: Nome do conjunto.
        file: Caminho relativo do arquivo JSONL.
        sizes: Tamanhos distintos, ordenados do menor para o maior.
        per_size: Instâncias por tamanho, de 1 a 10.
        seed_offset: Deslocamento somado à regra 10*n+i.
        generator: Especificação do gerador; vazio usa os padrões da entrega.
    """

    name: str
    file: Path
    sizes: tuple[int, ...]
    per_size: int = 1
    seed_offset: int = 0
    generator: GeneratorSpec = field(default_factory=GeneratorSpec)

    def __post_init__(self) -> None:
        """Valida a configuração e normaliza tamanhos e caminho. Ver Q73."""
        require_name(self.name)
        if not isinstance(self.file, (str, Path)) or not str(self.file).strip():
            raise ValueError("file precisa ser um caminho relativo não vazio")
        path = Path(self.file)
        if path.is_absolute() or path == Path("."):
            raise ValueError("file precisa ser um caminho relativo de arquivo")
        if not isinstance(self.generator, GeneratorSpec):
            raise ValueError("generator precisa ser GeneratorSpec")
        sizes = generation_sizes(self.sizes, self.per_size, self.seed_offset)
        object.__setattr__(self, "sizes", sizes)
        object.__setattr__(self, "file", path)

    @classmethod
    def from_dict(cls, data: dict) -> "InstanceSetSpec":
        """Lê a seção da configuração e recusa chaves desconhecidas. Ver Q73."""
        check_keys(data, SET_KEYS, {"name", "file", "sizes"})
        return cls(
            data["name"],
            data["file"],
            data["sizes"],
            data.get("per_size", 1),
            data.get("seed_offset", 0),
            GeneratorSpec.from_dict(data.get("generator", {})),
        )
