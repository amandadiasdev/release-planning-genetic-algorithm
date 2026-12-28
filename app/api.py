"""As respostas da API da interface, sem nada de HTTP (Q39).

Cada função recebe dados simples e devolve um dicionário pronto para virar
JSON. O GA roda só aqui, em Python; o React apenas desenha o que recebe. O
``server.py`` liga estas funções às rotas.
"""

import csv
import json
import random
from dataclasses import asdict, dataclass
from pathlib import Path

from knapsack_ga.cli import DEFAULT_INSTANCE_SEED, DEFAULT_RUN_SEED, DEFAULT_SIZE
from knapsack_ga.ga import GAConfig, GeneticAlgorithm
from knapsack_ga.instances import GeneratorSpec, InstanceGenerator, load_instance
from knapsack_ga.pareto import AnyArchive, best_within_risk
from knapsack_ga.problem import Evaluation, Instance, Plan

# Quantos cromossomos de cada geração a interface desenha como bits (Q48).
SAMPLE_SIZE = 8
# Faixas aceitas pela interface, para uma requisição não travar o servidor (Q46,
# Q80). O orçamento vai até 300 × 501, o máximo que população e gerações
# permitem. Faixas como 0 a 1 ficam com GAConfig e GeneratorSpec.
LIMITS = {
    "n": (2, 200),
    "population": (2, 300),
    "generations": (0, 500),
    "tournament": (2, 300),
    "stagnation": (1, 500),
    "max_evaluations": (2, 150300),
    "risk_shift": (0, 9),
    "capacity_ratio": (0.1, 0.9),
}
# Campos que viram float; os outros números viram int.
FLOAT_PARAMS = {"mutation", "crossover", "capacity_ratio", "penalty", "bound_gap"}
# Campos que ficam como texto: o nome da instância e a regra de dominância (Q89).
TEXT_PARAMS = {"instance", "dominance"}
# Os números do GA e do gerador vêm dos padrões de GAConfig e GeneratorSpec,
# a parametrização da [02] (Q62).
GA_DEFAULTS = GAConfig()
GENERATOR_DEFAULTS = GeneratorSpec()


@dataclass(frozen=True)
class RunParams:
    """Os parâmetros de uma execução pedida pela tela Execução (Q37, Q40).

    Attributes:
        instance: Nome de uma instância de ``instances/``; vazio sorteia uma.
        n: Requisitos da instância sorteada.
        instance_seed: Semente da instância sorteada (Q16).
        population: Planos por geração.
        generations: Número de gerações (Q19).
        mutation: Chance de mutação (Q11).
        seed: Semente da execução.
        max_risk: Limite de risco do gerente (Q33, Q47), ou ``None``.
        crossover: Taxa de cruzamento (Q68).
        tournament: Planos em cada torneio (Q69).
        max_evaluations: Orçamento de planos avaliados, ou ``None`` (Q70).
        stagnation: Gerações sem o arquivo mudar que param o laço, ou
            ``None`` (Q70).
        capacity_ratio: Horas da equipe da instância sorteada, como fração
            de ``Σe`` (Q72).
        risk_shift: ``K`` do desvio do risco da instância sorteada, que vai de
            ``-K`` a ``K`` (Q72).
        penalty: Peso ``λ`` da penalidade dos planos inviáveis, ou ``None``
            para o reparo (Q71).
        bound_gap: Fração do limite superior de satisfação que, quando
            alcançada, para o laço, ou ``None`` (Q76).
        dominance: Regra de dominância do GA, ``"weak"`` (padrão, Q32) ou
            ``"strong"``, para comparar as duas na mesma execução (Q60, Q89).
    """

    instance: str = ""
    n: int = DEFAULT_SIZE
    instance_seed: int = DEFAULT_INSTANCE_SEED
    population: int = GA_DEFAULTS.population_size
    generations: int = GA_DEFAULTS.generations
    mutation: float = GA_DEFAULTS.mutation_chance
    seed: int = DEFAULT_RUN_SEED
    max_risk: int | None = None
    crossover: float = GA_DEFAULTS.crossover_rate
    tournament: int = GA_DEFAULTS.tournament_size
    max_evaluations: int | None = GA_DEFAULTS.max_evaluations
    stagnation: int | None = GA_DEFAULTS.stagnation
    capacity_ratio: float = GENERATOR_DEFAULTS.capacity_ratio
    risk_shift: int = GENERATOR_DEFAULTS.risk_shift_range[1]
    penalty: float | None = GA_DEFAULTS.penalty
    bound_gap: float | None = GA_DEFAULTS.bound_gap
    dominance: str = GA_DEFAULTS.dominance


def convert(name: str, raw: str) -> str | int | float:
    """Converte um valor da URL para o tipo do campo de ``RunParams`` (Q80, Q89).

    Raises:
        ValueError: Se o campo for numérico e o texto não for um número.
    """
    if name in TEXT_PARAMS:
        return raw
    try:
        return float(raw) if name in FLOAT_PARAMS else int(raw)
    except ValueError:
        raise ValueError(f"{name} precisa ser um número") from None


def parse_run_params(query: dict[str, str]) -> RunParams:
    """Converte os parâmetros da URL e confere as faixas aceitas (Q46, Q80).

    Um critério de parada desligado (``None``) não tem faixa a conferir.

    Args:
        query: Os parâmetros da URL, um valor por nome.

    Returns:
        Os parâmetros, com os valores padrão para o que faltar.

    Raises:
        ValueError: Se um valor não for número ou sair da faixa aceita.
    """
    fields = asdict(RunParams())
    given = {name: convert(name, raw) for name, raw in query.items() if raw != ""}
    unknown = set(given) - set(fields)
    if unknown:
        raise ValueError(f"parâmetro desconhecido: {', '.join(sorted(unknown))}")
    params = RunParams(**{**fields, **given})
    for name, (low, high) in LIMITS.items():
        value = getattr(params, name)
        if value is not None and not low <= value <= high:
            raise ValueError(f"{name} vai de {low} a {high}")
    return params


def points(evaluations: list[Evaluation]) -> list[list[int]]:
    """Os pares ``[S, R]``, o mínimo que o gráfico precisa."""
    return [[e.satisfaction, e.risk] for e in evaluations]


def bits(plan: Plan) -> str:
    """O plano como texto de 0 e 1, como o cromossomo desenhado na tela."""
    return "".join(str(bit) for bit in plan)


def hits(reference: list[list[int]] | None, archive: AnyArchive) -> int | None:
    """Quantos pares ``(S, R)`` da referência o arquivo já tem. Ver Q23 e Q88.

    É o ``found`` de ``experiment.compare``, sem contar os dominados, que
    custariam referência × arquivo comparações em cada geração. Sem
    referência (instância sorteada), devolve ``None``.
    """
    if reference is None:
        return None
    found = {(e.satisfaction, e.risk) for _, e in archive.plans}
    return len({(s, r) for s, r in reference} & found)


def plan_json(plan: Plan, evaluation: Evaluation) -> dict:
    """Um plano com os bits e as três somas."""
    return {
        "bits": bits(plan),
        "effort": evaluation.effort,
        "satisfaction": evaluation.satisfaction,
        "risk": evaluation.risk,
    }


def instance_json(name: str, instance: Instance) -> dict:
    """A instância: nome, ``n``, ``C`` e os requisitos ``[e, s, r]``."""
    return {
        "name": name,
        "n": instance.size,
        "capacity": instance.capacity,
        "requirements": [
            [r.effort, r.satisfaction, r.risk] for r in instance.requirements
        ],
    }


def drawn_name(params: RunParams) -> str:
    """O nome da instância sorteada, com o cenário quando não é o padrão (Q80)."""
    parts = [f"n = {params.n}", f"semente {params.instance_seed}"]
    if params.capacity_ratio != GENERATOR_DEFAULTS.capacity_ratio:
        parts.append(f"horas {params.capacity_ratio * 100:g} %")
    if params.risk_shift != GENERATOR_DEFAULTS.risk_shift_range[1]:
        parts.append(f"d de {-params.risk_shift} a {params.risk_shift}")
    return f"sorteada ({', '.join(parts)})"


def build_instance(params: RunParams, instances_dir: Path) -> tuple[str, Instance]:
    """Lê a instância pedida de ``instances/`` ou sorteia uma nova (Q72, Q80).

    A instância sorteada usa as horas da equipe e o desvio do risco pedidos;
    nos padrões, é a mesma de antes.

    Raises:
        ValueError: Se o nome não for de uma instância existente.
    """
    if params.instance:
        if params.instance not in list_instances(instances_dir):
            raise ValueError(f"instância desconhecida: {params.instance}")
        return params.instance, load_instance(instances_dir / f"{params.instance}.json")
    spec = GeneratorSpec(
        capacity_ratio=params.capacity_ratio,
        risk_shift_range=(-params.risk_shift, params.risk_shift),
    )
    return drawn_name(params), InstanceGenerator(spec).generate(
        params.n, random.Random(params.instance_seed)
    )


def ga_config(params: RunParams) -> GAConfig:
    """Os números do GA e a regra de dominância pedidos na tela, por nome (Q80, Q89).

    Raises:
        ValueError: Se ``GAConfig`` recusar algum número, como um torneio
            maior que a população, ou uma regra desconhecida.
    """
    return GAConfig(
        population_size=params.population,
        generations=params.generations,
        mutation_chance=params.mutation,
        crossover_rate=params.crossover,
        tournament_size=params.tournament,
        max_evaluations=params.max_evaluations,
        stagnation=params.stagnation,
        penalty=params.penalty,
        bound_gap=params.bound_gap,
        dominance=params.dominance,
    )


def constraint_name(config: GAConfig) -> str:
    """Como os planos inviáveis são tratados, como a tela mostra (Q71, Q80)."""
    if config.penalty is None:
        return "reparo"
    return f"penalidade λ = {config.penalty:g}"


def run_with_history(params: RunParams, instances_dir: Path, results_dir: Path) -> dict:
    """Roda o GA com histórico. Ver Q40, Q41, Q47, Q48, Q63, Q80, Q88 e Q89.

    Args:
        params: Os parâmetros já conferidos.
        instances_dir: A pasta ``instances/``.
        results_dir: Pasta dos CSVs de referência. Ver Q63.

    Returns:
        A instância, os números do GA, o histórico (população, arquivo, uma
        amostra de cromossomos e o acerto da referência, ou ``None`` sem
        referência, de cada geração), a fronteira final, o plano
        escolhido pelo limite de risco, o motivo da parada e a forma de
        tratar os planos inviáveis.

    Raises:
        ValueError: Se a instância ou os números do GA forem impossíveis.
    """
    name, instance = build_instance(params, instances_dir)
    config = ga_config(params)
    reference = (
        read_reference(name, instance.size, results_dir) if params.instance else None
    )
    history = []

    def record(generation: int, population: list[Plan], archive: AnyArchive) -> None:
        history.append(
            {
                "generation": generation,
                "population": points([instance.evaluate(p) for p in population]),
                "sample": [bits(p) for p in population[:SAMPLE_SIZE]],
                "archive": points([e for _, e in archive.plans]),
                "hits": hits(reference, archive),
            }
        )

    result = GeneticAlgorithm(config).run(instance, random.Random(params.seed), record)
    front = result.archive.plans
    chosen = (
        None if params.max_risk is None else best_within_risk(front, params.max_risk)
    )
    return {
        "reference": reference,
        "instance": instance_json(name, instance),
        "params": asdict(params),
        "history": history,
        "front": [plan_json(*entry) for entry in front],
        "choice": None if chosen is None else plan_json(*chosen),
        "stop": {
            "reason": result.stop_reason,
            "generations_run": result.generations_run,
            "evaluations": result.evaluations,
        },
        "constraint": constraint_name(config),
    }


def list_instances(instances_dir: Path) -> list[str]:
    """Os nomes das instâncias dos experimentos, em ordem."""
    return sorted(path.stem for path in instances_dir.glob("*.json"))


def read_tables(results_dir: Path) -> dict:
    """As tabelas T1 a T5 de ``make_report.py`` e a T6 do experimento extra (Q40, Q61).

    A T6 vem de ``dominance.json``, gravado por ``compare_dominance.py``, que
    também grava a mesma tabela em ``dominance.md``. Sem ele, ou sem o G5,
    ``dominance_available`` é falso e a tela avisa como gerar o experimento.

    Raises:
        FileNotFoundError: Se o relatório ainda não foi gerado.
    """
    data = json.loads((results_dir / "tabelas.json").read_text(encoding="utf-8"))
    extra = results_dir / "dominance.json"
    if extra.is_file():
        data["tables"] += json.loads(extra.read_text(encoding="utf-8"))["tables"]
    data["dominance_available"] = (
        extra.is_file() and (results_dir / "figures" / "G5_dominancia.png").is_file()
    )
    return data


def read_reference(name: str, size: int, results_dir: Path) -> list[list[int]]:
    """Lê os pares [S, R] da referência de uma instância fixa. Ver Q63 e Q65.

    Raises:
        FileNotFoundError: Se o CSV da referência ainda não foi gerado.
    """
    suffix = "exact" if size <= 20 else "best"
    with (results_dir / "fronts" / f"{name}_{suffix}.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        return [
            [int(row["satisfaction"]), int(row["risk"])] for row in csv.DictReader(file)
        ]
