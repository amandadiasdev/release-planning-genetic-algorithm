"""Ponto de entrada parametrizado: roda o GA com os números que o usuário der.

Sem argumentos, usa os números da parametrização da [02]. Os experimentos
continuam fixos em ``experiments/settings.py``; esta linha de comando serve
para rodar uma execução avulsa com outros números (Q37).

Uso: ``python -m knapsack_ga --n 50 --instance-seed 3 --generations 100``;
``--dominance strong`` roda com a regra forte (Q60). ``--crossover``,
``--tournament``, ``--max-evaluations`` e ``--stagnation`` mudam a taxa de
cruzamento (Q68), o tamanho do torneio (Q69) e os critérios de parada (Q70), e
a saída diz por que o laço parou. ``--bound-gap`` para perto do limite superior
de satisfação (Q76).
"""

import argparse
import random
import sys
from collections.abc import Sequence
from pathlib import Path

from knapsack_ga.ga import GAConfig, GAResult, GeneticAlgorithm
from knapsack_ga.instances import GeneratorSpec, InstanceGenerator, load_instance
from knapsack_ga.pareto import RULES, best_within_risk
from knapsack_ga.problem import Evaluation, Instance, Plan

# Padrões de uma execução avulsa, usados aqui e pela API da interface (Q62).
DEFAULT_SIZE = 20
DEFAULT_INSTANCE_SEED = 1
DEFAULT_RUN_SEED = 0
# O motivo da parada em português, pelo nome do critério (Q70).
STOP_REASONS = {
    "generations": "limite de gerações",
    "evaluations": "orçamento de avaliações",
    "stagnation": "estagnação",
    "bound_gap": "perto do limite superior de satisfação",
}


def parser() -> argparse.ArgumentParser:
    """Os parâmetros aceitos, com os valores da parametrização como padrão."""
    defaults = GAConfig()
    p = argparse.ArgumentParser(prog="python -m knapsack_ga", description=__doc__)
    source = p.add_mutually_exclusive_group()
    source.add_argument("--n", type=int, help="requisitos sorteados")
    source.add_argument("--instance", help="arquivo JSON de instances/")
    p.add_argument(
        "--instance-seed",
        type=int,
        default=DEFAULT_INSTANCE_SEED,
        help="semente da instância",
    )
    p.add_argument(
        "--capacity-ratio", type=float, help="fração das horas, só com --n (Q72)"
    )
    p.add_argument(
        "--risk-shift", type=int, help="desvio de risco ±K, só com --n (Q72)"
    )
    p.add_argument("--population", type=int, default=defaults.population_size)
    p.add_argument("--generations", type=int, default=defaults.generations)
    p.add_argument("--mutation", type=float, default=defaults.mutation_chance)
    p.add_argument(
        "--dominance",
        choices=sorted(RULES),
        default=defaults.dominance,
        help="regra de dominância: weak (padrão) ou strong (Q60)",
    )
    p.add_argument(
        "--crossover",
        type=float,
        default=defaults.crossover_rate,
        help="taxa de cruzamento (Q68)",
    )
    p.add_argument(
        "--tournament",
        type=int,
        default=defaults.tournament_size,
        help="planos em cada torneio (Q69)",
    )
    p.add_argument(
        "--max-evaluations", type=int, help="orçamento de planos avaliados (Q70)"
    )
    p.add_argument("--stagnation", type=int, help="gerações sem o arquivo mudar (Q70)")
    p.add_argument("--bound-gap", type=float, help="lacuna do limite superior (Q76)")
    p.add_argument(
        "--penalty", type=float, help="peso da penalidade de inviáveis (Q71)"
    )
    p.add_argument(
        "--seed", type=int, default=DEFAULT_RUN_SEED, help="semente da execução"
    )
    p.add_argument("--max-risk", type=int, help="limite de risco do gerente (Q33)")
    return p


def describe_stop(result: GAResult) -> str:
    """A linha que diz em que geração e por que o laço parou (Q70)."""
    reason = STOP_REASONS[result.stop_reason]
    return (
        f"Parada: geração {result.generations_run}, {reason}, "
        f"{result.evaluations} planos avaliados"
    )


def describe_plan(plan: Plan, evaluation: Evaluation) -> str:
    """Uma linha por plano: bits, satisfação, risco e horas."""
    bits = "".join(str(bit) for bit in plan)
    return (
        f"{bits}  S = {evaluation.satisfaction}  R = {evaluation.risk}"
        f"  horas = {evaluation.effort}"
    )


def print_constraint(config: GAConfig) -> None:
    """Imprime o tratamento de inviáveis, inclusive em consoles CP-1252 (Q71)."""
    if config.penalty is None:
        print("Inviáveis: reparo")
        return
    line = f"Inviáveis: penalidade λ = {config.penalty:g}"
    try:
        print(line)
    except UnicodeEncodeError:
        sys.stdout.flush()
        sys.stdout.buffer.write(f"{line}\n".encode())


def build(args: argparse.Namespace) -> tuple[Instance, GAConfig]:
    """A instância (sorteada ou lida) e os números do GA.

    Raises:
        ValueError: Se algum número for impossível para o modelo ou o GA.
    """
    spec = generator_spec(args)
    if args.instance:
        instance = load_instance(Path(args.instance))
    else:
        instance = InstanceGenerator(spec).generate(
            DEFAULT_SIZE if args.n is None else args.n,
            random.Random(args.instance_seed),
        )
    config = GAConfig(
        population_size=args.population,
        generations=args.generations,
        mutation_chance=args.mutation,
        dominance=args.dominance,
        crossover_rate=args.crossover,
        tournament_size=args.tournament,
        max_evaluations=args.max_evaluations,
        stagnation=args.stagnation,
        penalty=args.penalty,
        bound_gap=args.bound_gap,
    )
    return instance, config


def generator_spec(args: argparse.Namespace) -> GeneratorSpec:
    """Valida as opções exclusivas de instâncias sorteadas. Ver Q72.

    Raises:
        ValueError: Se uma opção do gerador não vier com --n ou K for negativo.
    """
    values = {}
    if args.capacity_ratio is not None:
        values["capacity_ratio"] = args.capacity_ratio
    if args.risk_shift is not None:
        if args.risk_shift < 0:
            raise ValueError("--risk-shift precisa ser >= 0")
        values["risk_shift_range"] = (-args.risk_shift, args.risk_shift)
    if values and (args.instance or args.n is None):
        raise ValueError("--capacity-ratio e --risk-shift são válidos só com --n")
    return GeneratorSpec(**values)


def main(argv: Sequence[str] | None = None) -> None:
    """Lê os parâmetros, roda o GA e imprime a fronteira, a parada e a escolha.

    Args:
        argv: Os argumentos; ``None`` usa os da linha de comando.
    """
    p = parser()
    args = p.parse_args(argv)
    try:
        instance, config = build(args)
    except ValueError as error:
        p.error(str(error))
    result = GeneticAlgorithm(config).run(instance, random.Random(args.seed))
    front = result.archive.plans
    print(
        f"Fronteira: {len(front)} planos (n = {instance.size}, C = {instance.capacity})"
    )
    for plan, evaluation in front:
        print(describe_plan(plan, evaluation))
    print(describe_stop(result))
    print_constraint(config)
    if args.max_risk is not None:
        chosen = best_within_risk(front, args.max_risk)
        if chosen is None:
            print(f"Limite R <= {args.max_risk}: nenhum plano cabe.")
        else:
            print(f"Plano escolhido com R <= {args.max_risk}: {describe_plan(*chosen)}")
