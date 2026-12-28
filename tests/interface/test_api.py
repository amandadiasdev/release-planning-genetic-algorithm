"""Testes da API da interface (Q37, Q39, Q40, Q41, Q88, Q89)."""

import json
import math
import random
import threading
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import urlopen

import pytest

import server
from api import (
    RunParams,
    list_instances,
    parse_run_params,
    read_tables,
    run_with_history,
)
from knapsack_ga.experiment import compare
from knapsack_ga.ga import GAConfig, GeneticAlgorithm
from knapsack_ga.instances import InstanceGenerator
from knapsack_ga.problem import Evaluation


def test_parse_uses_defaults_for_missing_values():
    """Sem parâmetros, valem os números da parametrização da [02] (Q62)."""
    params = parse_run_params({})
    assert params == RunParams()
    config = GAConfig()
    assert (params.population, params.generations, params.mutation) == (
        config.population_size,
        config.generations,
        config.mutation_chance,
    )


def test_parse_converts_numbers():
    """Os valores da URL chegam como texto e viram números."""
    params = parse_run_params({"n": "30", "mutation": "0.25", "max_risk": "40"})
    assert (params.n, params.mutation, params.max_risk) == (30, 0.25, 40)


@pytest.mark.parametrize(
    "query",
    [
        {"n": "abc"},
        {"n": "1"},
        {"population": "1000"},
        {"generations": "-1"},
        {"foo": "1"},
    ],
)
def test_parse_rejects_bad_values(query):
    """Texto no lugar de número e valores fora da faixa são recusados."""
    with pytest.raises(ValueError):
        parse_run_params(query)


@pytest.mark.parametrize(
    "name,raw,expected",
    [
        ("crossover", "0.8", 0.8),
        ("tournament", "3", 3),
        ("max_evaluations", "500", 500),
        ("stagnation", "5", 5),
        ("capacity_ratio", "0.3", 0.3),
        ("risk_shift", "1", 1),
        ("penalty", "2", 2.0),
        ("bound_gap", "0.1", 0.1),
    ],
)
def test_new_param_is_converted(name, raw, expected):
    """Cada parâmetro novo é aceito e vira o tipo do campo (Q80)."""
    value = getattr(parse_run_params({name: raw}), name)
    assert value == expected and type(value) is type(expected)


@pytest.mark.parametrize(
    "name,raw,message",
    [
        ("tournament", "1", "tournament vai de 2 a 300"),
        ("stagnation", "0", "stagnation vai de 1 a 500"),
        ("max_evaluations", "150301", "max_evaluations vai de 2 a 150300"),
        ("risk_shift", "10", "risk_shift vai de 0 a 9"),
        ("capacity_ratio", "0.95", "capacity_ratio vai de 0.1 a 0.9"),
    ],
)
def test_new_limit_is_enforced(name, raw, message):
    """Cada limite novo recusa o valor com a mensagem da faixa (Q80)."""
    with pytest.raises(ValueError, match=message):
        parse_run_params({name: raw})


def test_none_skips_limit_check():
    """Critério de parada desligado não passa pela conferência de faixa (Q80)."""
    params = parse_run_params({})
    assert params.max_evaluations is None and params.stagnation is None


def test_dominance_stays_text():
    """A regra de dominância chega como texto e não vira número (Q89)."""
    assert parse_run_params({}).dominance == "weak"
    assert parse_run_params({"dominance": "strong"}).dominance == "strong"


def test_unknown_dominance_is_rejected(tmp_path):
    """Uma regra desconhecida é recusada por ``GAConfig`` (Q60, Q89)."""
    with pytest.raises(ValueError, match="regra de dominância"):
        run_with_history(
            RunParams(n=5, generations=0, dominance="média"), tmp_path, tmp_path
        )


def test_strong_run_matches_the_ga(tmp_path):
    """A API roda o mesmo GA da regra forte, sem reimplementar nada (Q39, Q89)."""
    params = RunParams(n=10, population=10, generations=10, dominance="strong")
    result = run_with_history(params, tmp_path, tmp_path)
    instance = InstanceGenerator().generate(10, random.Random(params.instance_seed))
    config = GAConfig(population_size=10, generations=10, dominance="strong")
    archive = GeneticAlgorithm(config).run(instance, random.Random(params.seed)).archive
    assert result["params"]["dominance"] == "strong"
    assert [[p["satisfaction"], p["risk"]] for p in result["front"]] == [
        [e.satisfaction, e.risk] for _, e in archive.plans
    ]


def test_strong_archive_keeps_ties_that_weak_drops():
    """Na n010_i0, a forte guarda planos que só empatam; a fraca, não (Q61, Q89)."""
    fronts = {
        rule: run_with_history(
            RunParams(instance="n010_i0", dominance=rule),
            server.INSTANCES_DIR,
            server.RESULTS_DIR,
        )
        for rule in ("weak", "strong")
    }
    reference = {tuple(pair) for pair in fronts["weak"]["reference"]}
    pairs = {
        rule: {(p["satisfaction"], p["risk"]) for p in result["front"]}
        for rule, result in fronts.items()
    }
    assert pairs["weak"] == reference
    assert reference < pairs["strong"]


def test_unknown_param_still_rejected():
    """Os campos novos não abrem a porta para nomes desconhecidos (Q80)."""
    with pytest.raises(ValueError, match="parâmetro desconhecido: penalidade"):
        parse_run_params({"penalidade": "1"})


def test_ga_config_error_is_rejected(tmp_path):
    """Torneio maior que a população é recusado por ``GAConfig`` (Q69, Q80)."""
    with pytest.raises(ValueError, match="tamanho do torneio"):
        run_with_history(
            RunParams(n=5, population=4, tournament=5, generations=0),
            tmp_path,
            tmp_path,
        )


@pytest.fixture
def stagnated(tmp_path):
    """Uma execução só com estagnação ligada (Q70, Q80)."""
    return run_with_history(RunParams(n=10, stagnation=5), tmp_path, tmp_path)


def test_stop_reason_in_response(stagnated):
    """A resposta diz que o laço parou por estagnação (Q80)."""
    assert stagnated["stop"]["reason"] == "stagnation"


def test_history_length_matches_generations_run(stagnated):
    """O histórico tem a geração 0 e cada geração feita (Q41, Q80)."""
    assert len(stagnated["history"]) == stagnated["stop"]["generations_run"] + 1


def test_default_run_uses_repair(tmp_path):
    """Sem penalidade, os planos inviáveis são reparados (Q9, Q80)."""
    result = run_with_history(RunParams(n=5, generations=0), tmp_path, tmp_path)
    assert result["constraint"] == "reparo"


def test_penalty_run_names_constraint(tmp_path):
    """Com penalidade, a resposta diz o peso usado (Q71, Q80)."""
    params = RunParams(n=5, generations=1, penalty=2.5)
    result = run_with_history(params, tmp_path, tmp_path)
    assert result["constraint"] == "penalidade λ = 2.5"


def test_penalty_front_has_only_valid_plans(tmp_path):
    """Com penalidade, a fronteira da resposta só tem planos que cabem (Q71)."""
    params = RunParams(n=10, generations=5, penalty=1)
    result = run_with_history(params, tmp_path, tmp_path)
    capacity = result["instance"]["capacity"]
    assert all(p["effort"] <= capacity for p in result["front"])


def test_bound_gap_stop_reason(tmp_path):
    """Com lacuna 1, o laço para logo na geração 0, perto do limite (Q76, Q80)."""
    params = RunParams(n=10, bound_gap=1)
    result = run_with_history(params, tmp_path, tmp_path)
    assert result["stop"] == {
        "reason": "bound_gap",
        "generations_run": 0,
        "evaluations": params.population,
    }


def test_bound_gap_out_of_range_is_rejected(tmp_path):
    """Lacuna maior que 1 é recusada por ``GAConfig`` (Q76, Q80)."""
    with pytest.raises(ValueError, match="lacuna do limite"):
        run_with_history(RunParams(n=5, bound_gap=1.5), tmp_path, tmp_path)


def test_non_positive_penalty_is_rejected(tmp_path):
    """Peso da penalidade 0 é recusado por ``GAConfig`` (Q71, Q80)."""
    with pytest.raises(ValueError, match="peso da penalidade"):
        run_with_history(RunParams(n=5, penalty=0), tmp_path, tmp_path)


def test_drawn_instance_uses_generator_params(tmp_path):
    """Com ``capacity_ratio = 0.3``, ``C = floor(0.3 · Σe)`` (Q72, Q80)."""
    result = run_with_history(
        RunParams(n=10, generations=0, capacity_ratio=0.3), tmp_path, tmp_path
    )
    efforts = sum(e for e, _, _ in result["instance"]["requirements"])
    assert result["instance"]["capacity"] == math.floor(0.3 * efforts)


def test_drawn_name_cites_scenario(tmp_path):
    """O nome da instância sorteada cita o cenário fora do padrão (Q80)."""
    params = RunParams(n=20, generations=0, capacity_ratio=0.3, risk_shift=1)
    result = run_with_history(params, tmp_path, tmp_path)
    expected = "sorteada (n = 20, semente 1, horas 30 %, d de -1 a 1)"
    assert result["instance"]["name"] == expected


def test_run_records_every_generation(tmp_path):
    """O histórico tem a geração 0 e as seguintes, cada uma com a população (Q41)."""
    params = RunParams(n=10, population=6, generations=4, max_risk=1000)
    result = run_with_history(params, tmp_path, tmp_path)
    assert [h["generation"] for h in result["history"]] == [0, 1, 2, 3, 4]
    assert all(len(h["population"]) == 6 for h in result["history"])
    assert all(
        len(h["sample"]) == 6 and len(h["sample"][0]) == 10 for h in result["history"]
    )
    assert result["history"][-1]["archive"] == [
        [p["satisfaction"], p["risk"]] for p in result["front"]
    ]
    assert result["choice"] == max(result["front"], key=lambda p: p["satisfaction"])


def test_run_without_limit_has_no_choice(tmp_path):
    """Sem limite de risco, a resposta não traz plano escolhido (Q33)."""
    result = run_with_history(RunParams(n=10, generations=1), tmp_path, tmp_path)
    assert result["choice"] is None


def test_run_rejects_unknown_instance(tmp_path):
    """Um nome que não está em ``instances/`` é recusado."""
    with pytest.raises(ValueError):
        run_with_history(RunParams(instance="n999_i9"), tmp_path, tmp_path)


def test_instances_of_the_experiments_are_listed():
    """As 18 instâncias gravadas aparecem em ordem."""
    names = list_instances(server.INSTANCES_DIR)
    assert len(names) == 18 and names[0] == "n010_i0"


@pytest.fixture
def base_url():
    """Sobe o servidor numa porta livre durante o teste."""
    httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()


def test_server_answers_a_run(base_url):
    """``/api/run`` devolve JSON com o histórico."""
    with urlopen(f"{base_url}/api/run?instance=n010_i0&generations=2") as response:
        body = json.load(response)
    assert body["instance"]["name"] == "n010_i0"
    assert len(body["history"]) == 3


def test_server_returns_400_for_bad_parameters(base_url):
    """Um parâmetro inválido vira erro 400 com a mensagem."""
    with pytest.raises(HTTPError) as error:
        urlopen(f"{base_url}/api/run?n=1")
    assert error.value.code == 400


def test_server_does_not_leave_the_results_folder(base_url):
    """Um caminho com ``..`` não entrega arquivos de fora de ``results/``."""
    with pytest.raises(HTTPError) as error:
        urlopen(f"{base_url}/results/../pyproject.toml")
    assert error.value.code == 404


def test_tables_without_dominance_json(tmp_path):
    """Sem ``dominance.json``, só as tabelas de ``tabelas.json`` e o aviso (Q61)."""
    (tmp_path / "tabelas.json").write_text(
        '{"tables": [{"id": "T2"}]}', encoding="utf-8"
    )
    result = read_tables(tmp_path)
    assert [t["id"] for t in result["tables"]] == ["T2"]
    assert result["dominance_available"] is False


def test_tables_with_dominance_json(tmp_path):
    """A T6 de ``dominance.json`` entra depois das outras, sem cálculo (Q40, Q61)."""
    (tmp_path / "tabelas.json").write_text(
        '{"tables": [{"id": "T2"}]}', encoding="utf-8"
    )
    (tmp_path / "dominance.json").write_text(
        '{"tables": [{"id": "T6", "rows": [["n010_i0", "fraca"]]}]}',
        encoding="utf-8",
    )
    (tmp_path / "figures").mkdir()
    (tmp_path / "figures" / "G5_dominancia.png").touch()
    result = read_tables(tmp_path)
    assert [t["id"] for t in result["tables"]] == ["T2", "T6"]
    assert result["tables"][1]["rows"] == [["n010_i0", "fraca"]]
    assert result["dominance_available"] is True


@pytest.mark.parametrize("name,suffix", [("n010_i0", "exact"), ("n050_i0", "best")])
def test_fixed_instance_includes_reference(name, suffix):
    """Instâncias fixas trazem os pares do CSV exato ou melhor conhecido. Ver Q63."""
    import csv

    with (server.RESULTS_DIR / "fronts" / f"{name}_{suffix}.csv").open(
        encoding="utf-8", newline=""
    ) as file:
        expected = [
            [int(r["satisfaction"]), int(r["risk"])] for r in csv.DictReader(file)
        ]
    result = run_with_history(
        RunParams(instance=name, population=6, generations=0),
        server.INSTANCES_DIR,
        server.RESULTS_DIR,
    )
    assert result["reference"] == expected


def test_drawn_instance_has_no_reference(tmp_path):
    """Uma instância sorteada não usa referências de outra instância. Ver Q63."""
    result = run_with_history(
        RunParams(n=3, population=4, generations=0), tmp_path, tmp_path
    )
    assert result["reference"] is None


def test_hits_match_compare_found():
    """O acerto de cada geração é o ``found`` de ``compare`` (Q23, Q88).

    Com a fronteira exata, um ponto achado nunca é dominado e não sai do
    arquivo, então o acerto nunca cai.
    """
    result = run_with_history(
        RunParams(instance="n010_i0", population=10, generations=15),
        server.INSTANCES_DIR,
        server.RESULTS_DIR,
    )
    hits = [h["hits"] for h in result["history"]]
    # compare só olha os pares (S, R); plano e esforço não importam.
    reference = [((), Evaluation(0, s, r)) for s, r in result["reference"]]
    found = [((), Evaluation(0, s, r)) for s, r in result["history"][-1]["archive"]]
    assert hits[-1] == compare(reference, found)["found"]
    assert hits == sorted(hits)


def test_drawn_instance_has_no_hits(tmp_path):
    """Sem referência não há acerto, em nenhuma geração (Q88)."""
    result = run_with_history(
        RunParams(n=5, population=4, generations=2), tmp_path, tmp_path
    )
    assert [h["hits"] for h in result["history"]] == [None, None, None]
