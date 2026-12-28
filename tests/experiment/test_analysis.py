"""Análise e rastreabilidade dos derivados, com brutos pequenos. Ver Q77."""

import csv
import json
import subprocess
import sys
from pathlib import Path

import pytest

import compare_dominance
import compare_with_exact
import make_report
from knapsack_ga.experiment import (
    MUTED,
    STYLE,
    SURFACE,
    RawResults,
    compare,
    sha256_file,
    styled_axes,
)
from knapsack_ga.ga import GeneticAlgorithm
from knapsack_ga.references import exact_pairs, max_satisfaction


@pytest.fixture
def derived(raw_folder):
    """Gera os derivados do exemplo, sem uma nova execução. Ver Q77."""
    return RawResults.load(raw_folder).analyze()


def rows(path):
    """Lê CSV sem impor conversões às identificações. Ver Q77."""
    with path.open(encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_analysis_has_one_row_per_run(derived, raw_folder):
    """Cada linha bruta gera uma linha de métricas. Ver Q77."""
    assert len(rows(derived / "analysis.csv")) == len(rows(raw_folder / "runs.csv"))


def test_hit_rate_between_zero_and_one(derived):
    """A taxa de acerto da referência fica entre zero e um. Ver Q77."""
    assert all(0 <= float(r["hit_rate"]) <= 1 for r in rows(derived / "analysis.csv"))


def test_no_violations(derived):
    """As fronteiras geradas respeitam o modelo e os limites da Q76. Ver Q77."""
    assert {r["violations"] for r in rows(derived / "analysis.csv")} == {"0"}


def test_exact_hit_rate_equals_hit_rate_with_exact_reference(derived):
    """Com referência exata, as duas taxas representam os mesmos pares. Ver Q77."""
    selected = [r for r in rows(derived / "analysis.csv") if r["reference"] == "exact"]
    assert all(r["exact_hit_rate"] == r["hit_rate"] for r in selected)


def test_summary_groups(derived):
    """Dois tamanhos, dois algoritmos e duas configurações dão oito grupos. Ver Q77."""
    assert len(rows(derived / "summary.csv")) == 8


def test_paired_counts_add_up(derived):
    """Cada pareamento é classificado uma vez como ganho, empate ou perda. Ver Q77."""
    assert all(
        sum(int(r[k]) for k in ("wins", "ties", "losses")) == int(r["pairs"])
        for r in rows(derived / "paired.csv")
    )


def test_paired_uses_same_algorithm(derived):
    """As oito alternativas são pareadas com a base do mesmo algoritmo. Ver Q77."""
    assert sum(int(r["pairs"]) for r in rows(derived / "paired.csv")) == 8


@pytest.mark.parametrize(
    "name", ["analysis.csv", "summary.csv", "paired.csv", "references_summary.csv"]
)
def test_analysis_is_deterministic(raw_folder, name):
    """Refazer a análise não altera os bytes das tabelas. Ver Q77."""
    raw = RawResults.load(raw_folder)
    folder = raw.analyze()
    expected = (folder / name).read_bytes()
    raw.analyze()
    assert (folder / name).read_bytes() == expected


@pytest.mark.parametrize(
    "name", ["config.json", "runs.csv", "fronts.jsonl", "references.jsonl"]
)
def test_analysis_refuses_tampered_raw(raw_folder, name):
    """Um byte diferente em qualquer bruto invalida a análise. Ver Q77."""
    path = raw_folder / name
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="SHA-256"):
        RawResults.load(raw_folder)


def test_analysis_refuses_tampered_instance(raw_folder):
    """Os JSONLs de entrada também precisam conservar seus hashes. Ver Q77."""
    manifest = json.loads((raw_folder / "manifest.json").read_bytes())
    path = raw_folder.parents[2] / manifest["instance_sets"][0]["file"]
    path.write_bytes(path.read_bytes() + b" ")
    with pytest.raises(ValueError, match="SHA-256"):
        RawResults.load(raw_folder)


def test_analysis_refuses_running_manifest(raw_folder):
    """Resultados de uma rodada incompleta não entram nos derivados. Ver Q77."""
    path = raw_folder / "manifest.json"
    data = json.loads(path.read_bytes())
    data["status"] = "running"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError, match="complete"):
        RawResults.load(raw_folder)


def test_derived_manifest_uses_forward_slashes(derived):
    """Os caminhos do manifesto derivado usam "/" em qualquer sistema. Ver Q77."""
    manifest = json.loads((derived / "manifest.json").read_text(encoding="utf-8"))
    paths = [manifest["raw_folder"], *manifest["inputs"], *manifest["outputs"]]
    assert not any("\\" in path for path in paths)


def test_figures_written(derived):
    """A variação do exemplo gera sua figura de sensibilidade. Ver Q77."""
    path = derived / "figures" / "sensibilidade_crossover_rate.png"
    assert path.read_bytes().startswith(b"\x89PNG\r\n\x1a\n")


def test_analysis_does_not_run_ga(raw_folder, monkeypatch):
    """A análise só lê os brutos, mesmo com o GA indisponível. Ver Q77."""

    def forbidden(*args, **kwargs):
        """Detecta uma execução indevida durante a análise. Ver Q77."""
        raise AssertionError("a análise chamou o GA")

    monkeypatch.setattr(GeneticAlgorithm, "run", forbidden)
    assert RawResults.load(raw_folder).analyze().is_dir()


def test_exact_pairs_computed_once_per_instance(raw_folder, monkeypatch):
    """A DP exata é reutilizada entre configurações, sementes e algoritmos. Ver Q77."""
    calls = []

    def measured(instance):
        """Observa o cálculo real dos pares, sem alterar seus valores. Ver Q77."""
        calls.append(instance.size)
        return exact_pairs(instance)

    monkeypatch.setattr("knapsack_ga.experiment.analysis.exact_pairs", measured)
    RawResults.load(raw_folder).rows()
    assert sorted(calls) == [5, 8]


def test_derived_hashes_match_files(derived):
    """O manifesto derivado identifica cada arquivo produzido. Ver Q77."""
    data = json.loads((derived / "manifest.json").read_bytes())
    assert all(
        sha256_file(derived / name) == digest
        for name, digest in data["outputs"].items()
    )


def test_derived_inputs_include_raw_manifest(derived, raw_folder):
    """O manifesto bruto também é uma entrada identificada por hash. Ver Q77."""
    data = json.loads((derived / "manifest.json").read_bytes())
    name = (raw_folder / "manifest.json").relative_to(raw_folder.parents[2]).as_posix()
    assert data["inputs"][name] == sha256_file(raw_folder / "manifest.json")


def test_analysis_preserves_raw_bytes(derived, raw_folder):
    """Gerar derivados não altera os arquivos originais. Ver Q77."""
    data = json.loads((raw_folder / "manifest.json").read_bytes())
    assert all(
        sha256_file(raw_folder / name) == digest
        for name, digest in data["outputs"].items()
    )


def test_random_has_no_generation_metrics(derived):
    """Random deixa vazias as medidas próprias de gerações do GA. Ver Q77."""
    selected = [r for r in rows(derived / "analysis.csv") if r["algorithm"] == "random"]
    assert all(
        r["evaluations_to_last_change"] == r["final_infeasible"] == "" for r in selected
    )


def test_summary_uses_decimal_comma(derived):
    """O resumo em Markdown segue o formato da Q58. Ver Q77."""
    assert (
        " ± " in (derived / "summary.md").read_text()
        and "0,00" in (derived / "summary.md").read_text()
    )


@pytest.mark.parametrize("raw_folder", [{"references": False}], indirect=True)
def test_best_reference_without_brute_force(raw_folder):
    """Sem referência gravada, usa a união não dominada da instância. Ver Q24 e Q77."""
    assert {row["reference"] for row in RawResults.load(raw_folder).rows()} == {"best"}


SCENARIOS = {
    "variations": {},
    "instance_sets": [
        {
            "name": "normal",
            "file": "instances/normal.jsonl",
            "sizes": [5, 8],
            "per_size": 1,
            "seed_offset": 90000,
            "generator": {},
        },
        {
            "name": "mais-horas",
            "file": "instances/mais-horas.jsonl",
            "sizes": [5, 8],
            "per_size": 1,
            "seed_offset": 90000,
            "generator": {"capacity_ratio": 0.7},
        },
    ],
}


@pytest.mark.parametrize(
    "raw_folder",
    [{"variations": {"evaluations_per_requirement": [10]}}],
    indirect=True,
)
def test_budget_per_requirement_figure_written(raw_folder):
    """O orçamento por requisito, sem coluna própria, também tem figura (Q78)."""
    folder = RawResults.load(raw_folder).analyze()
    name = "sensibilidade_evaluations_per_requirement.png"
    assert (folder / "figures" / name).is_file()


@pytest.mark.parametrize("raw_folder", [SCENARIOS], indirect=True)
def test_scenario_figure_written(raw_folder):
    """Vários conjuntos sem variações geram barras de cenários. Ver Q77."""
    folder = RawResults.load(raw_folder).analyze()
    assert (folder / "figures" / "cenarios.png").is_file()


@pytest.mark.parametrize(
    "raw_folder", [dict(SCENARIOS, references=False)], indirect=True
)
def test_same_instance_name_keeps_sets_separate(raw_folder):
    """Instâncias homônimas conservam os dados do seu conjunto. Ver Q77."""
    raw = RawResults.load(raw_folder)
    assert all(
        row["dp_max_satisfaction"]
        == max_satisfaction(raw.instances[(row["set"], row["instance"])])
        for row in raw.rows()
    )


@pytest.mark.parametrize(
    "raw_folder",
    [
        {
            "references": False,
            "ga": {"population_size": 4, "generations": 1},
            "instance_sets": [
                {
                    "name": "exemplo",
                    "file": "instances/exemplo.jsonl",
                    "sizes": [10, 15, 20],
                    "per_size": 1,
                    "seed_offset": 90000,
                    "generator": {},
                }
            ],
        }
    ],
    indirect=True,
)
def test_summary_aggregates_only_fifteen_and_twenty(raw_folder):
    """A agregação 15+20 deixa de fora as execuções de controle n=10. Ver Q31 e Q77."""
    folder = RawResults.load(raw_folder).analyze()
    selected = [r for r in rows(folder / "summary.csv") if r["n"] == "15+20"]
    assert [int(row["runs"]) for row in selected] == [4] * 4


def test_compare_delivery_imports_same_function():
    """Os dois scripts usam compare do pacote, sem cópias. Ver Q77."""
    assert compare_with_exact.compare is compare_dominance.compare is compare


def test_report_style_uses_public_api():
    """O relatório usa os mesmos objetos de estilo da API pública. Ver Q77."""
    assert (
        make_report.styled_axes,
        make_report.STYLE,
        make_report.SURFACE,
        make_report.MUTED,
    ) == (styled_axes, STYLE, SURFACE, MUTED)


def test_cli_analyzes_without_import_warning(raw_folder):
    """O comando real gera derivados sem pré-carregar analysis. Ver Q77."""
    result = subprocess.run(
        [sys.executable, "-m", "knapsack_ga.experiment.analysis", str(raw_folder)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert (Path(result.stdout.strip()) / "analysis.csv").is_file()


def test_cli_does_not_preload_analysis(raw_folder):
    """Exportar RawResults não pré-carrega o módulo usado com -m. Ver Q77."""
    result = subprocess.run(
        [sys.executable, "-m", "knapsack_ga.experiment.analysis", str(raw_folder)],
        capture_output=True,
        text=True,
        check=True,
    )
    assert "RuntimeWarning" not in result.stderr


def test_missing_raw_hash_is_rejected(raw_folder):
    """Nenhum dos quatro brutos obrigatórios pode ficar sem hash. Ver Q77."""
    path = raw_folder / "manifest.json"
    manifest = json.loads(path.read_bytes())
    del manifest["outputs"]["runs.csv"]
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="faltam hashes"):
        RawResults.load(raw_folder)


def test_changed_manifest_counts_are_rejected(raw_folder):
    """As contagens registradas precisam coincidir com os arquivos lidos. Ver Q77."""
    path = raw_folder / "manifest.json"
    manifest = json.loads(path.read_bytes())
    manifest["counts"]["runs"] += 1
    path.write_text(json.dumps(manifest))
    with pytest.raises(ValueError, match="contagens"):
        RawResults.load(raw_folder)


def test_reference_summary_has_one_row_per_exact_instance(derived):
    """Variações e sementes não duplicam as referências. Ver Q82."""
    assert [
        (r["instance"], r["n"]) for r in rows(derived / "references_summary.csv")
    ] == [("n005_i0", "5"), ("n008_i0", "8")]


def test_reference_summary_partitions_front(derived):
    """Cada plano exato é suportado ou não suportado. Ver Q82."""
    assert all(
        int(r["supported"]) + int(r["not_supported"]) == int(r["front_size"])
        for r in rows(derived / "references_summary.csv")
    )


@pytest.mark.parametrize("raw_folder", [{"references": False}], indirect=True)
def test_reference_summary_skips_unknown_references(derived):
    """Referência melhor conhecida não é apresentada como exata. Ver Q82."""
    assert rows(derived / "references_summary.csv") == []


def test_reference_summary_is_hashed(derived):
    """O resumo novo pertence ao manifesto dos derivados. Ver Q82."""
    manifest = json.loads((derived / "manifest.json").read_text())
    assert manifest["outputs"]["references_summary.csv"] == sha256_file(
        derived / "references_summary.csv"
    )
