"""Testes do ponto de entrada parametrizado (Q37, Q68 a Q70)."""

import pytest

from knapsack_ga.cli import main


def test_cli_prints_the_front_with_both_objectives(capsys):
    """A saída lista os planos da fronteira, cada um com ``S`` e ``R``."""
    main(["--n", "10", "--instance-seed", "1", "--generations", "5"])
    out = capsys.readouterr().out
    assert "Fronteira" in out
    assert "S =" in out and "R =" in out


def test_cli_reports_the_choice_for_a_risk_limit(capsys):
    """Com ``--max-risk``, a saída mostra o plano escolhido (Q33)."""
    main(["--n", "10", "--generations", "5", "--max-risk", "1000"])
    assert "Plano escolhido" in capsys.readouterr().out


def test_cli_says_when_no_plan_fits(capsys):
    """Com um limite negativo, nenhum plano cabe (Q33)."""
    main(["--n", "10", "--generations", "0", "--max-risk", "-1"])
    assert "nenhum plano" in capsys.readouterr().out


def test_cli_rejects_impossible_parameters():
    """População 1 é recusada antes de rodar (GAConfig)."""
    with pytest.raises(SystemExit):
        main(["--n", "10", "--population", "1"])


def test_cli_same_seeds_print_the_same_front(capsys):
    """Mesmas sementes, mesma saída (CLAUDE.md)."""
    args = ["--n", "15", "--seed", "4", "--generations", "10"]
    main(args)
    first = capsys.readouterr().out
    main(args)
    assert capsys.readouterr().out == first


def test_cli_accepts_the_strong_rule_and_rejects_unknown_ones(capsys):
    """``--dominance strong`` roda; um nome fora de ``RULES`` é recusado (Q60)."""
    main(["--n", "10", "--generations", "2", "--dominance", "strong"])
    assert "Fronteira" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["--n", "10", "--dominance", "medium"])


@pytest.mark.parametrize(
    "options", [["--capacity-ratio", "0.3"], ["--risk-shift", "1"]]
)
def test_cli_accepts_generator_options_with_n(options, capsys):
    """Cada parâmetro novo funciona com tamanho sorteado explícito. Ver Q72."""
    main(["--n", "30", "--generations", "0", *options])
    assert "n = 30" in capsys.readouterr().out


@pytest.mark.parametrize(
    "options", [["--capacity-ratio", "0.5"], ["--risk-shift", "2"]]
)
def test_cli_rejects_generator_options_with_instance(options, capsys):
    """Até valores padrão explícitos são recusados com arquivo fixo. Ver Q72."""
    with pytest.raises(SystemExit):
        main(["--instance", "instances/n010_i0.json", *options])
    assert "válidos só com --n" in capsys.readouterr().err


@pytest.mark.parametrize(
    "options", [["--capacity-ratio", "0.7"], ["--risk-shift", "1"]]
)
def test_cli_generator_options_require_explicit_n(options):
    """Opções do gerador exigem --n, mesmo havendo um tamanho padrão. Ver Q72."""
    with pytest.raises(SystemExit):
        main(options)


@pytest.mark.parametrize(
    "options",
    [["--risk-shift", "-1"], ["--capacity-ratio", "0"], ["--capacity-ratio", "1"]],
)
def test_cli_rejects_invalid_generator_options(options):
    """Parâmetros inválidos falham antes de sortear ou rodar o GA. Ver Q72."""
    with pytest.raises(SystemExit):
        main(["--n", "30", *options])


def test_cli_default_size_still_works(capsys):
    """Sem --n nem arquivo, preserva o tamanho padrão da execução. Ver Q72."""
    main(["--generations", "0"])
    assert "n = 20" in capsys.readouterr().out


@pytest.mark.parametrize(
    "option",
    [
        ["--crossover", "0.8"],
        ["--tournament", "3"],
        ["--max-evaluations", "200"],
        ["--stagnation", "3"],
    ],
    ids=str,
)
def test_cli_accepts_each_new_ga_option(option, capsys):
    """Cada parâmetro novo, sozinho, roda e imprime a linha da parada (Q68 a Q70)."""
    main(["--n", "10", "--generations", "5", *option])
    assert "Parada: geração" in capsys.readouterr().out


def test_cli_stop_line_reports_the_budget(capsys):
    """Com 30 planos de orçamento e população 10, para na geração 2 (Q70)."""
    main(["--n", "10", "--population", "10", "--max-evaluations", "30"])
    out = capsys.readouterr().out
    assert "Parada: geração 2, orçamento de avaliações, 30 planos avaliados" in out


def test_cli_accepts_penalty_and_describes_it(capsys):
    """``--penalty`` liga a alternativa ao reparo e a saída a identifica (Q71)."""
    main(["--n", "20", "--penalty", "10", "--generations", "2"])
    assert "Inviáveis: penalidade λ = 10" in capsys.readouterr().out


def test_cli_describes_repair_by_default(capsys):
    """Sem ``--penalty``, a linha de comando mantém o reparo padrão (Q71)."""
    main(["--n", "20", "--generations", "0"])
    assert "Inviáveis: reparo" in capsys.readouterr().out
