"""Testes de dominância, contagem, arquivo e escolha (Q8, Q20, Q22, Q33, Q60, Q67)."""

import itertools
import random

import pytest

from knapsack_ga.pareto import (
    Archive,
    PairwiseArchive,
    best_within_risk,
    dominates,
    dominator_counts,
    new_archive,
    strongly_dominates,
)
from knapsack_ga.problem import Evaluation


def point(satisfaction: int, risk: int) -> Evaluation:
    """Avaliação só com os dois objetivos; o esforço não entra na dominância."""
    return Evaluation(effort=0, satisfaction=satisfaction, risk=risk)


def pairs(plans) -> list[tuple[int, int]]:
    """Os pares ``(S, R)`` de uma lista de (plano, avaliação)."""
    return [(e.satisfaction, e.risk) for _, e in plans]


def test_dominates_when_better_in_one_objective_and_equal_in_other():
    """(5, 3) domina (4, 3): mais satisfação com o mesmo risco (dominância fraca).

    O contrário não vale: (4, 3) não domina (5, 3).
    """
    assert dominates(point(5, 3), point(4, 3))
    assert not dominates(point(4, 3), point(5, 3))


def test_weak_rule_dominates_on_a_tie_where_the_strong_rule_does_not():
    """B+C (6, 3) contra A (6, 5): o caso que separa as duas regras (Q32, Q60).

    Empate na satisfação e risco menor: pela fraca, B+C domina A; pela forte,
    o empate impede a dominância, e A sobreviveria na fronteira.
    """
    assert dominates(point(6, 3), point(6, 5))
    assert not dominates(point(6, 5), point(6, 3))
    assert not strongly_dominates(point(6, 3), point(6, 5))
    assert not strongly_dominates(point(6, 5), point(6, 3))


def test_strong_rule_needs_better_in_both_objectives():
    """(8, 5) domina (7, 7) pelas duas regras; (5, 3) contra (4, 3) só pela fraca."""
    assert strongly_dominates(point(8, 5), point(7, 7))
    assert not strongly_dominates(point(7, 7), point(8, 5))
    assert not strongly_dominates(point(5, 3), point(4, 3))


def test_strong_rule_rejects_equal_and_incomparable_pairs():
    """Par igual e pares que ganham um em cada objetivo não se dominam pela forte."""
    assert not strongly_dominates(point(4, 2), point(4, 2))
    assert not strongly_dominates(point(3, 2), point(5, 3))
    assert not strongly_dominates(point(5, 3), point(3, 2))


def test_every_strong_dominance_is_also_weak():
    """Toda dominância forte é fraca (Q60): nenhum par sorteado contradiz isso."""
    rng = random.Random(13)
    pts = [point(rng.randint(0, 6), rng.randint(0, 6)) for _ in range(60)]
    assert all(dominates(a, b) for a in pts for b in pts if strongly_dominates(a, b))


def test_dominates_when_better_in_both_objectives():
    """(8, 5) domina (7, 7): mais satisfação e menos risco."""
    assert dominates(point(8, 5), point(7, 7))
    assert not dominates(point(7, 7), point(8, 5))


def test_equal_pair_does_not_dominate():
    """Dois planos com o mesmo par ``(S, R)`` não se dominam."""
    assert not dominates(point(4, 2), point(4, 2))


def test_incomparable_plans_do_not_dominate():
    """(3, 2) e (5, 3) ganham um em cada objetivo: nenhum domina."""
    assert not dominates(point(3, 2), point(5, 3))
    assert not dominates(point(5, 3), point(3, 2))


def valid_plans(instance):
    """Todos os planos válidos da instância, em ordem binária."""
    plans = itertools.product((0, 1), repeat=instance.size)
    return [p for p in plans if instance.is_valid(p)]


def test_dominator_counts_of_small_instance(small_instance):
    """``010`` tem 2 dominadores e ``110`` tem 1 (Q8).

    Os outros 4 planos válidos da instância pequena têm 0 dominadores.
    """
    plans = valid_plans(small_instance)
    counts = dominator_counts([small_instance.evaluate(p) for p in plans])
    by_plan = dict(zip(plans, counts, strict=True))
    assert by_plan.pop((0, 1, 0)) == 2
    assert by_plan.pop((1, 1, 0)) == 1
    assert set(by_plan.values()) == {0}


def test_dominator_counts_with_strong_rule_on_slides_instance(slides_instance):
    """Pela fraca, A ``100`` (6, 5) tem 1 dominador; pela forte, 0 (Q8, Q60).

    Na instância dos slides nenhum plano é melhor que outro nos dois
    objetivos, então pela forte todas as contagens são 0.
    """
    plans = valid_plans(slides_instance)
    evaluations = [slides_instance.evaluate(p) for p in plans]
    weak = dict(zip(plans, dominator_counts(evaluations), strict=True))
    strong = dominator_counts(evaluations, strongly_dominates)
    assert weak[(1, 0, 0)] == 1
    assert strong == [0] * len(plans)


def test_archive_keeps_only_non_dominated_plans(small_instance):
    """Oferecidos os 6 planos válidos, o arquivo guarda os 4 da fronteira (Q20)."""
    archive = Archive()
    archive.update((p, small_instance.evaluate(p)) for p in valid_plans(small_instance))
    assert sorted(p for p, _ in archive.plans) == [
        (0, 0, 0),
        (0, 0, 1),
        (1, 0, 0),
        (1, 0, 1),
    ]


def test_archive_drops_plan_when_a_dominating_one_arrives():
    """Um plano só sai do arquivo quando entra outro que o domina (Q20)."""
    archive = Archive()
    archive.update([((0, 1), point(4, 5)), ((1, 0), point(3, 2))])
    assert pairs(archive.plans) == [(3, 2), (4, 5)]
    archive.update([((1, 1), point(5, 3))])
    assert pairs(archive.plans) == [(3, 2), (5, 3)]


def test_archive_keeps_first_plan_per_objective_pair():
    """Com dois planos diferentes de mesmo ``(S, R)``, fica o primeiro (Q22)."""
    archive = Archive()
    archive.update([((1, 0), point(6, 3)), ((0, 1), point(6, 3))])
    assert archive.plans == (((1, 0), point(6, 3)),)


def test_archive_never_stores_exact_copies():
    """Oferecer o mesmo plano duas vezes não cria duas entradas (Q22)."""
    archive = Archive()
    archive.update([((1, 0), point(6, 3))])
    archive.update([((1, 0), point(6, 3))])
    assert len(archive.plans) == 1


def test_archive_size_never_passes_ten_n_plus_one():
    """Com ``s_i <= 10``, o arquivo tem no máximo ``10 * n + 1`` planos (Q20)."""
    rng = random.Random(7)
    n = 5
    offers = []
    for _ in range(2000):
        plan = tuple(rng.randint(0, 1) for _ in range(n))
        offers.append((plan, point(rng.randint(0, 10 * n), rng.randint(0, 10 * n))))
    archive = Archive()
    archive.update(offers)
    assert len(archive.plans) <= 10 * n + 1
    evaluations = [e for _, e in archive.plans]
    assert not any(dominates(a, b) for a in evaluations for b in evaluations)


def test_archive_matches_pairwise_filter_on_random_offers():
    """O arquivo dá a mesma fronteira que comparar todos contra todos (Q20)."""
    rng = random.Random(11)
    offers = [((i,), point(rng.randint(0, 30), rng.randint(0, 30))) for i in range(300)]
    archive = Archive()
    archive.update(offers)
    expected = {
        (e.satisfaction, e.risk)
        for _, e in offers
        if not any(dominates(o, e) for _, o in offers)
    }
    assert set(pairs(archive.plans)) == expected


def test_pairwise_archive_with_strong_rule_keeps_ties(slides_instance):
    """Com a forte, A ``100`` (6, 5) fica no arquivo ao lado de B+C ``011`` (Q60)."""
    archive = PairwiseArchive(strongly_dominates)
    archive.update(
        (p, slides_instance.evaluate(p)) for p in valid_plans(slides_instance)
    )
    assert pairs(archive.plans) == [(0, 0), (2, 1), (4, 2), (6, 3), (6, 5), (8, 6)]


def test_pairwise_archive_with_weak_rule_matches_the_staircase():
    """Com a mesma regra, o arquivo geral e a escada guardam a mesma fronteira."""
    rng = random.Random(17)
    offers = [((i,), point(rng.randint(0, 12), rng.randint(0, 12))) for i in range(400)]
    staircase, general = Archive(), PairwiseArchive(dominates)
    staircase.update(offers)
    general.update(offers)
    assert general.plans == staircase.plans


def test_pairwise_archive_drops_dominated_and_keeps_first_per_pair():
    """O arquivo geral segue a Q22: fica o primeiro por par e sai quem é dominado."""
    archive = PairwiseArchive(strongly_dominates)
    archive.update([((0, 1), point(4, 5)), ((1, 0), point(4, 5))])
    assert archive.plans == (((0, 1), point(4, 5)),)
    archive.update([((1, 1), point(6, 3))])
    assert archive.plans == (((1, 1), point(6, 3)),)


@pytest.mark.parametrize("dominance", ["weak", "strong"])
def test_update_true_for_new_plan(dominance):
    """Um plano não dominado entra, e ``update`` diz que o arquivo mudou (Q67)."""
    archive = new_archive(dominance)
    assert archive.update([((1, 0), point(4, 5))])


@pytest.mark.parametrize("dominance", ["weak", "strong"])
def test_update_false_for_dominated_plan(dominance):
    """(4, 5) perde para (5, 3) pelas duas regras e não muda o arquivo (Q67)."""
    archive = new_archive(dominance)
    archive.update([((1, 1), point(5, 3))])
    assert not archive.update([((1, 0), point(4, 5))])


@pytest.mark.parametrize("dominance", ["weak", "strong"])
def test_update_false_for_repeated_pair(dominance):
    """Outro plano com o mesmo ``(S, R)`` não entra nem muda o arquivo (Q22, Q67)."""
    archive = new_archive(dominance)
    archive.update([((1, 0), point(4, 5))])
    assert not archive.update([((0, 1), point(4, 5))])


def test_new_archive_picks_the_archive_of_the_rule():
    """A fraca usa a escada; a forte, o arquivo geral; outro nome é recusado (Q60)."""
    assert isinstance(new_archive(), Archive)
    assert isinstance(new_archive("strong"), PairwiseArchive)
    with pytest.raises(KeyError):
        new_archive("medium")


FRONT = [((0, 0, 1), point(4, 1)), ((0, 1, 1), point(6, 3)), ((1, 1, 1), point(8, 6))]


def test_best_within_risk_takes_highest_satisfaction_at_the_limit():
    """Na fronteira (4, 1), (6, 3), (8, 6), ``L = 6`` escolhe (8, 6) (Q33)."""
    assert best_within_risk(FRONT, 6) == FRONT[2]


def test_best_within_risk_skips_plans_above_the_limit():
    """Na mesma fronteira, ``L = 5`` escolhe (6, 3): (8, 6) passa do limite."""
    assert best_within_risk(FRONT, 5) == FRONT[1]


def test_best_within_risk_returns_none_when_no_plan_fits():
    """Na mesma fronteira, ``L = 0`` devolve ``None`` (Q33)."""
    assert best_within_risk(FRONT, 0) is None


def test_best_within_risk_breaks_strong_tie_by_lower_risk(slides_instance):
    """Na fronteira forte, (6, 3) e (6, 5) empatam; ``L = 5`` escolhe (6, 3) (Q60)."""
    archive = PairwiseArchive(strongly_dominates)
    archive.update(
        (p, slides_instance.evaluate(p)) for p in valid_plans(slides_instance)
    )
    _, chosen = best_within_risk(archive.plans, 5)
    assert (chosen.satisfaction, chosen.risk) == (6, 3)


def test_lower_hull_mask_slides_example():
    """R3 e R5 ficam no recuo das seis rotas da aula. Ver Q82."""
    from knapsack_ga.pareto import lower_hull_mask

    points = [
        (19.92, 140),
        (21.19, 95),
        (21.61, 90),
        (21.76, 85),
        (23.75, 80),
        (23.81, 75),
    ]
    assert lower_hull_mask(points) == [True, True, False, True, False, True]


def test_lower_hull_mask_collinear():
    """O ponto interno colinear só empata com os extremos. Ver Q82."""
    from knapsack_ga.pareto import lower_hull_mask

    assert lower_hull_mask([(0, 2), (1, 1), (2, 0)]) == [True, False, True]


@pytest.mark.parametrize(
    "points, expected",
    [([], []), ([(1, 2)], [True]), ([(2, 0), (1, 2), (0, 3)], [True, False, True])],
)
def test_lower_hull_mask_preserves_input_order(points, expected):
    """A máscara acompanha a entrada, inclusive vazia ou unitária. Ver Q82."""
    from knapsack_ga.pareto import lower_hull_mask

    assert lower_hull_mask(points) == expected


def test_empty_plan_is_supported(small_instance):
    """O extremo de risco zero é suportado. Ver Q82."""
    from knapsack_ga.pareto import supported_plans
    from knapsack_ga.references import exact_front

    front = exact_front(small_instance)
    index = next(i for i, (plan, _) in enumerate(front) if not any(plan))
    assert supported_plans(front)[index]


def test_max_satisfaction_plan_is_supported(small_instance):
    """O extremo de maior satisfação é suportado. Ver Q82."""
    from knapsack_ga.pareto import supported_plans
    from knapsack_ga.references import exact_front

    front = exact_front(small_instance)
    index = max(range(len(front)), key=lambda i: front[i][1].satisfaction)
    assert supported_plans(front)[index]


@pytest.mark.parametrize(
    "name, expected",
    [
        ("n010_i0", 15),
        ("n010_i1", 20),
        ("n010_i2", 19),
        ("n015_i0", 39),
        ("n015_i1", 24),
        ("n015_i2", 32),
        ("n020_i0", 63),
        ("n020_i1", 57),
        ("n020_i2", 45),
    ],
)
def test_supported_counts_committed_fronts(name, expected):
    """Reproduz a contagem de não suportados das nove exatas. Ver Q82."""
    from pathlib import Path

    from knapsack_ga.pareto import supported_plans
    from results_io import read_front

    front = read_front(
        Path(__file__).resolve().parents[2] / "results/fronts" / f"{name}_exact.csv"
    )
    assert supported_plans(front).count(False) == expected
