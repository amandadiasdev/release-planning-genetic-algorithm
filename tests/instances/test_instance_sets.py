"""Formato, sementes, integridade e comando dos conjuntos JSONL. Ver Q73."""

import hashlib
import json
import os
import subprocess
import sys
from dataclasses import FrozenInstanceError
from pathlib import Path

import pytest

from knapsack_ga.instances import (
    GeneratorSpec,
    InstanceRecord,
    InstanceSet,
    InstanceSetSpec,
)

ROOT = Path(__file__).resolve().parents[2]
KEYS = ["schema", "set", "name", "n", "seed", "generator", "capacity", "requirements"]
EXAMPLE = (
    '{"schema":1,"set":"demo","name":"n003_i0","n":3,"seed":30,'
    '"generator":{"effort_range":[1,20],"satisfaction_range":[1,10],'
    '"risk_range":[1,10],"risk_shift_range":[-2,2],"capacity_ratio":0.5,'
    '"max_attempts":1000},"capacity":24,"requirements":[[18,1,3],[10,4,4],[20,1,2]]}\n'
)


@pytest.fixture
def demo():
    """O exemplo pequeno da configuração, usado sem gravar no repositório. Ver Q73."""
    return InstanceSet.generate("demo", [3, 5], 2, 0, GeneratorSpec())


def test_jsonl_roundtrip(demo, tmp_path):
    """Salvar e carregar preserva o conjunto inteiro. Ver Q73."""
    path = tmp_path / "demo.jsonl"
    demo.save(path)
    assert InstanceSet.load(path) == demo


def test_jsonl_same_hash_twice(demo, tmp_path):
    """Gravar duas vezes os mesmos dados devolve o mesmo hash. Ver Q73."""
    path = tmp_path / "demo.jsonl"
    assert demo.save(path) == demo.save(path)


def test_jsonl_hash_identifies_written_bytes(demo, tmp_path):
    """O hash é o SHA-256 dos bytes realmente gravados. Ver Q73."""
    path = tmp_path / "demo.jsonl"
    digest = demo.save(path)
    assert digest == hashlib.sha256(path.read_bytes()).hexdigest()


def test_jsonl_lines_end_with_newline(demo, tmp_path):
    """Cada registro termina em LF, inclusive o último. Ver Q73."""
    path = tmp_path / "demo.jsonl"
    demo.save(path)
    assert all(line.endswith(b"\n") for line in path.read_bytes().splitlines(True))


def test_jsonl_lines_are_valid_json(demo, tmp_path):
    """Cada linha contém um objeto JSON completo. Ver Q73."""
    path = tmp_path / "demo.jsonl"
    demo.save(path)
    assert all(
        isinstance(json.loads(line), dict) for line in path.read_text().splitlines()
    )


def test_jsonl_keys_in_table_order(demo, tmp_path):
    """As chaves seguem a ordem da tabela da Q73."""
    path = tmp_path / "demo.jsonl"
    demo.save(path)
    assert all(list(json.loads(line)) == KEYS for line in path.read_text().splitlines())


def test_example_line_matches_issue(demo):
    """O primeiro registro coincide byte a byte com o exemplo publicado. Ver Q73."""
    assert demo.records[0].to_json_line() == EXAMPLE


def test_jsonl_preserves_utf8(demo, tmp_path):
    """Nomes com acentos são UTF-8, sem escapes ASCII artificiais. Ver Q73."""
    record = InstanceRecord("demonstração", "n003_i0", demo.records[0].instance)
    path = tmp_path / "acentos.jsonl"
    InstanceSet("demonstração", (record,)).save(path)
    assert "demonstração".encode() in path.read_bytes()


def test_handmade_record_has_null_provenance(demo):
    """Dados feitos à mão usam null na semente e no gerador. Ver Q73."""
    record = InstanceRecord("manual", "n003_i0", demo.records[0].instance)
    data = json.loads(record.to_json_line())
    assert (data["seed"], data["generator"]) == (None, None)


def test_handmade_record_roundtrip(demo):
    """Registros sem procedência automática também podem ser lidos. Ver Q73."""
    record = InstanceRecord("manual", "n003_i0", demo.records[0].instance)
    assert InstanceRecord.from_json_line(record.to_json_line()) == record


def test_record_is_frozen(demo):
    """Os metadados de um registro não são mutáveis. Ver Q73."""
    with pytest.raises(FrozenInstanceError):
        demo.records[0].seed = 1


@pytest.fixture
def three_rows():
    """Três registros do mesmo tamanho, para alterar só um campo. Ver Q73."""
    instances = InstanceSet.generate("demo", [3], 3, 0, GeneratorSpec())
    return [json.loads(record.to_json_line()) for record in instances]


@pytest.mark.parametrize(
    "field,value,message",
    [
        ("name", "n003_i0", "nome repetido"),
        ("set", "outro", "outro conjunto"),
        ("n", 4, "n diferente"),
        ("n", True, "n diferente"),
        ("extra", 1, "chave desconhecida"),
        ("schema", 2, "schema precisa ser 1"),
        ("schema", True, "schema precisa ser 1"),
        ("capacity", 1, "Q5"),
        ("capacity", 999, "Q6"),
        ("seed", True, "seed precisa ser inteiro"),
        ("generator", {"typo": 1}, "chave desconhecida no gerador"),
        ("requirements", [[1, 2]], "cada requisito"),
        ("requirements", {}, "requirements precisa ser uma lista"),
    ],
)
def test_load_errors_include_file_and_line(three_rows, tmp_path, field, value, message):
    """Cada caso muda só um campo e identifica o erro na linha 3. Ver Q73."""
    three_rows[2][field] = value
    path = tmp_path / "invalid.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in three_rows))
    with pytest.raises(ValueError, match=message) as error:
        InstanceSet.load(path)
    assert f"{path}:3:" in str(error.value)


def test_broken_json_reports_line_three(three_rows, tmp_path):
    """JSON quebrado não perde o contexto da terceira linha. Ver Q73."""
    path = tmp_path / "broken.jsonl"
    path.write_text(
        "".join(json.dumps(row) + "\n" for row in three_rows[:2]) + "{broken\n"
    )
    with pytest.raises(ValueError, match="JSON inválido") as error:
        InstanceSet.load(path)
    assert f"{path}:3:" in str(error.value)


def test_missing_key_reports_line_three(three_rows, tmp_path):
    """Chave obrigatória ausente informa o local da falha. Ver Q73."""
    del three_rows[2]["seed"]
    path = tmp_path / "missing.jsonl"
    path.write_text("".join(json.dumps(row) + "\n" for row in three_rows))
    with pytest.raises(ValueError, match="chave faltando: seed") as error:
        InstanceSet.load(path)
    assert f"{path}:3:" in str(error.value)


def test_invalid_utf8_reports_line_three(three_rows, tmp_path):
    """Bytes fora de UTF-8 também identificam a linha. Ver Q73."""
    path = tmp_path / "encoding.jsonl"
    first = "".join(json.dumps(row) + "\n" for row in three_rows[:2]).encode()
    path.write_bytes(first + b"\xff\n")
    with pytest.raises(ValueError) as error:
        InstanceSet.load(path)
    assert f"{path}:3:" in str(error.value)


@pytest.mark.parametrize("line", ["[]", "null", "1", '"text"'])
def test_record_rejects_non_objects(line):
    """Uma linha precisa ser um objeto, não outro tipo de JSON. Ver Q73."""
    with pytest.raises(ValueError, match="objeto JSON"):
        InstanceRecord.from_json_line(line)


def test_empty_file_is_rejected(tmp_path):
    """Um arquivo vazio não informa o nome do conjunto. Ver Q73."""
    path = tmp_path / "empty.jsonl"
    path.touch()
    with pytest.raises(ValueError, match="conjunto vazio") as error:
        InstanceSet.load(path)
    assert f"{path}:1:" in str(error.value)


def test_set_rejects_duplicate_names(demo):
    """A construção direta também recusa nomes repetidos. Ver Q73."""
    with pytest.raises(ValueError, match="nome repetido"):
        InstanceSet("demo", (demo.records[0], demo.records[0]))


def test_set_rejects_foreign_record(demo):
    """O nome do conjunto deve coincidir em todos os registros. Ver Q73."""
    with pytest.raises(ValueError, match="outro conjunto"):
        InstanceSet("outro", demo.records)


def test_set_len(demo):
    """Dois tamanhos com duas instâncias dão quatro registros. Ver Q73."""
    assert len(demo) == 4


def test_set_iteration_preserves_order(demo):
    """Iterar não reorganiza os registros gravados. Ver Q73."""
    assert tuple(demo) == demo.records


def test_set_get(demo):
    """O nome identifica o registro desejado. Ver Q73."""
    assert demo.get("n005_i1") == demo.records[3]


def test_set_get_missing_name(demo):
    """A ausência informa o nome solicitado e o conjunto. Ver Q73."""
    with pytest.raises(KeyError, match="n999_i0.*demo"):
        demo.get("n999_i0")


def test_generate_seeds():
    """As sementes seguem offset + 10*n + i. Ver Q73 e Q56."""
    instances = InstanceSet.generate("demo", [3, 5], 2, 7, GeneratorSpec())
    assert [r.seed for r in instances] == [37, 38, 57, 58]


def test_generate_names():
    """Os índices de cada tamanho começam em zero. Ver Q73."""
    instances = InstanceSet.generate("demo", [10], 3, 0, GeneratorSpec())
    assert [r.name for r in instances] == ["n010_i0", "n010_i1", "n010_i2"]


def test_generate_orders_sizes():
    """A geração começa pelo menor tamanho mesmo com entrada invertida. Ver Q73."""
    instances = InstanceSet.generate("demo", [5, 3], 1, 0, GeneratorSpec())
    assert [r.instance.size for r in instances] == [3, 5]


def test_generate_avoids_seed_collisions_at_limit():
    """Dez instâncias por tamanho ainda não repetem sementes. Ver Q73."""
    instances = InstanceSet.generate("demo", [3, 4], 10, 0, GeneratorSpec())
    assert len({r.seed for r in instances}) == 20


@pytest.mark.parametrize(
    "values",
    [
        {"sizes": []},
        {"sizes": [1]},
        {"sizes": [3, 3]},
        {"sizes": [3.5]},
        {"sizes": [True]},
        {"sizes": "3"},
        {"per_size": 0},
        {"per_size": 11},
        {"per_size": True},
        {"seed_offset": 0.5},
    ],
)
def test_generate_rejects_invalid_parameters(values):
    """Cada caso invalida só um parâmetro da geração. Ver Q73."""
    params = {"sizes": [3], "per_size": 1, "seed_offset": 0}
    with pytest.raises(ValueError):
        InstanceSet.generate("demo", **(params | values))


def test_verify_accepts_generated_set(demo):
    """Regerar dados íntegros não acusa divergência. Ver Q73."""
    assert demo.verify() is None


def test_verify_detects_tampering(demo, tmp_path):
    """Alterar um esforço válido falha na verificação por semente. Ver Q73."""
    path = tmp_path / "tampered.jsonl"
    demo.save(path)
    lines = path.read_text().splitlines()
    row = json.loads(lines[0])
    row["requirements"][0][0] += 1
    lines[0] = json.dumps(row)
    path.write_text("\n".join(lines) + "\n")
    with pytest.raises(ValueError, match="n003_i0.*diferente da regenerada"):
        InstanceSet.load(path).verify()


def test_verify_accepts_handmade_instance(demo):
    """A verificação não inventa semente para uma instância feita à mão. Ver Q73."""
    record = InstanceRecord("manual", "n003_i0", demo.records[0].instance)
    assert InstanceSet("manual", (record,)).verify() is None


def test_save_refuses_different_bytes(demo, tmp_path):
    """A API de gravação também protege arquivos preexistentes diferentes. Ver Q73."""
    path = tmp_path / "protected.jsonl"
    path.write_bytes(b"original\n")
    with pytest.raises(ValueError, match="já existe e é diferente"):
        demo.save(path)
    assert path.read_bytes() == b"original\n"


@pytest.fixture
def config_entry():
    """Uma seção instance_sets com os campos da issue. Ver Q73."""
    return {
        "name": "demo",
        "file": "instances/demo.jsonl",
        "sizes": [3, 5],
        "per_size": 2,
        "seed_offset": 0,
        "generator": {},
    }


def test_set_spec_uses_generator_defaults(config_entry):
    """O objeto generator vazio usa os padrões da Q72. Ver Q73."""
    assert InstanceSetSpec.from_dict(config_entry).generator == GeneratorSpec()


def test_set_spec_rejects_unknown_key(config_entry):
    """Erros de digitação no conjunto não são ignorados. Ver Q73."""
    with pytest.raises(ValueError, match="chave desconhecida: typo"):
        InstanceSetSpec.from_dict(config_entry | {"typo": 1})


def test_set_spec_is_frozen(config_entry):
    """A configuração do conjunto não é alterável após validar. Ver Q73."""
    with pytest.raises(FrozenInstanceError):
        InstanceSetSpec.from_dict(config_entry).name = "other"


def run_command(tmp_path, config_entry):
    """Roda o comando real numa pasta temporária, usando o pacote em teste. Ver Q73."""
    config = tmp_path / "configs" / "demo.json"
    config.parent.mkdir(exist_ok=True)
    config.write_text(json.dumps({"instance_sets": [config_entry], "other": {}}))
    environment = dict(os.environ, PYTHONPATH=str(ROOT / "src"))
    return subprocess.run(
        [sys.executable, "-m", "knapsack_ga.instances", "configs/demo.json"],
        cwd=tmp_path,
        env=environment,
        capture_output=True,
        text=True,
        check=False,
    )


def test_command_writes_file(tmp_path, config_entry):
    """A primeira execução grava relativo ao cwd, não à pasta configs. Ver Q73."""
    result = run_command(tmp_path, config_entry)
    assert result.returncode == 0, result.stderr
    assert (tmp_path / "instances" / "demo.jsonl").is_file()


def test_command_reports_hash(tmp_path, config_entry):
    """A mensagem identifica arquivo, contagem e hash dos bytes. Ver Q73."""
    result = run_command(tmp_path, config_entry)
    path = tmp_path / "instances" / "demo.jsonl"
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert f"instances/demo.jsonl: 4 instâncias, sha256 {digest}" in result.stdout


def test_command_reports_up_to_date(tmp_path, config_entry):
    """A segunda execução reconhece o conteúdo idêntico. Ver Q73."""
    run_command(tmp_path, config_entry)
    result = run_command(tmp_path, config_entry)
    assert result.returncode == 0, result.stderr
    assert "já atualizado" in result.stdout


def test_command_keeps_up_to_date_file(tmp_path, config_entry):
    """Reconhecer o conteúdo não reescreve o arquivo. Ver Q73."""
    run_command(tmp_path, config_entry)
    path = tmp_path / "instances" / "demo.jsonl"
    before = path.stat().st_mtime_ns
    run_command(tmp_path, config_entry)
    assert path.stat().st_mtime_ns == before


def test_command_refuses_different_file(tmp_path, config_entry):
    """Conteúdo diferente é recusado com instrução explícita. Ver Q73."""
    run_command(tmp_path, config_entry)
    path = tmp_path / "instances" / "demo.jsonl"
    path.write_bytes(path.read_bytes() + b"\n")
    before = path.read_bytes()
    result = run_command(tmp_path, config_entry)
    assert result.returncode != 0
    assert "já existe e é diferente; apague à mão" in result.stderr
    assert path.read_bytes() == before


@pytest.mark.parametrize(
    "record",
    list(InstanceSet.load(ROOT / "instances/base.jsonl")),
    ids=lambda r: r.name,
)
def test_base_jsonl_matches_legacy_json(record):
    """Cada registro conserva instância e semente da entrega. Ver Q81."""
    from knapsack_ga.instances import load_instance

    path = ROOT / "instances" / f"{record.name}.json"
    assert (record.instance, record.seed) == (
        load_instance(path),
        json.loads(path.read_bytes())["seed"],
    )


@pytest.mark.parametrize("name", ["base-n10", "base-pequenas"])
def test_base_subsets_match_full_set(name):
    """O subconjunto muda só o nome do conjunto, não os dados. Ver Q81."""
    from dataclasses import replace

    base = InstanceSet.load(ROOT / "instances/base.jsonl")
    subset = InstanceSet.load(ROOT / "instances" / f"{name}.jsonl")
    assert all(
        replace(record, set_name="base") == base.get(record.name) for record in subset
    )
