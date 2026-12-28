"""Testes das peças dos experimentos (Q16, Q23, Q25, Q28, Q61)."""

import json
import random

from compare_dominance import t6, t6_json
from compare_with_exact import compare
from knapsack_ga.pareto import dominates
from knapsack_ga.problem import Evaluation
from make_report import median_run
from random_search import random_search
from results_io import read_front, write_front
from settings import (
    GA_CONFIG,
    RANDOM_SEARCH_BUDGET,
    all_instances,
    instance_name,
    instance_seed,
    run_seed,
)


def point(satisfaction: int, risk: int) -> tuple[tuple[int, ...], Evaluation]:
    """Um plano qualquer com o par ``(S, R)`` dado."""
    return (0,), Evaluation(0, satisfaction, risk)


def test_there_are_eighteen_instances_with_distinct_seeds():
    """3 instâncias por tamanho, 6 tamanhos, cada uma com a sua semente (Q16)."""
    pairs = all_instances()
    assert len(pairs) == 18
    assert len({instance_seed(*p) for p in pairs}) == 18
    assert instance_name(10, 0) == "n010_i0"


def test_every_run_has_its_own_seed():
    """As 180 execuções têm sementes diferentes entre si."""
    seeds = {
        run_seed(size, index, run)
        for size, index in all_instances()
        for run in range(10)
    }
    assert len(seeds) == 180


def test_front_csv_roundtrip(tmp_path):
    """Gravar e ler a fronteira em CSV preserva bits e avaliações."""
    front = [((1, 0, 1), Evaluation(5, 8, 5)), ((0, 0, 0), Evaluation(0, 0, 0))]
    path = tmp_path / "front.csv"
    write_front(path, front)
    assert read_front(path) == front


def test_compare_counts_found_missed_and_dominated():
    """Contra a referência (3, 2), (5, 3), (8, 5): 1 achado, 2 perdidos (Q23).

    (4, 4) é dominado por (5, 3); (3, 2) é um ponto da referência.
    """
    reference = [point(3, 2), point(5, 3), point(8, 5)]
    found = [point(3, 2), point(4, 4)]
    assert compare(reference, found) == {"found": 1, "missed": 2, "dominated": 1}


def test_random_search_budget_is_what_the_ga_evaluates():
    """O orçamento deriva dos números do GA e vale os 20.100 planos da Q25 (Q62)."""
    config = GA_CONFIG
    assert RANDOM_SEARCH_BUDGET == config.population_size * (config.generations + 1)
    assert RANDOM_SEARCH_BUDGET == 20_100


def test_random_search_keeps_valid_non_dominated_plans(small_instance):
    """A busca aleatória devolve a fronteira dos planos sorteados (Q25)."""
    plans = random_search(small_instance, 300, random.Random(1)).plans
    assert all(small_instance.is_valid(plan) for plan, _ in plans)
    evaluations = [e for _, e in plans]
    assert not any(dominates(a, b) for a in evaluations for b in evaluations)


def test_median_run_is_the_fifth_lowest_hit_rate():
    """Entre 10 execuções, fica a 5ª menor taxa; empate, menor número (Q28)."""
    rates = [0.9, 0.5, 0.7, 0.7, 0.6, 0.8, 0.7, 1.0, 0.4, 0.3]
    rows = [{"run": str(run), "hit_rate": str(rate)} for run, rate in enumerate(rates)]
    assert median_run(rows)["run"] == "2"


def t6_rows() -> list[dict[str, str]]:
    """Linhas de ``dominance.csv`` com 9 instâncias pequenas e as duas regras."""
    return [
        {
            "instance": instance_name(size, index),
            "rule": rule,
            "exact_size": "5",
            "archive_size": str(7 if rule == "strong" else 5),
            "found": "5",
            "missed": "0",
            "dominated": str(2 if rule == "strong" else 0),
            "hit_rate": "1.0",
        }
        for size in (10, 15, 20)
        for index in range(3)
        for rule in ("weak", "strong")
    ]


def test_t6_has_one_row_per_small_instance_and_rule():
    """A T6 traz 9 instâncias × 2 regras, com a forte logo abaixo da fraca (Q61)."""
    lines = t6(t6_rows()).splitlines()[2:]
    assert len(lines) == 18
    assert lines[0].startswith("| n010_i0 | fraca | 5 | 5,0")
    assert lines[1].startswith("| n010_i0 | forte | 5 | 7,0")


def test_t6_json_matches_the_markdown_table():
    """O JSON da T6 tem o formato de ``tabelas.json`` e as linhas do Markdown (Q61)."""
    rows = t6_rows()
    (table,) = json.loads(t6_json(rows))["tables"]
    assert table["id"] == "T6"
    assert table["header"] == [
        "Instância",
        "Regra",
        "Fronteira exata",
        "Planos no arquivo",
        "Achados",
        "Fora da fronteira",
        "Taxa de acerto",
    ]
    assert len(table["rows"]) == 18
    markdown = t6(rows).splitlines()[2:]
    assert ["| " + " | ".join(row) + " |" for row in table["rows"]] == markdown
