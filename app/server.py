"""Servidor da interface: a API em JSON e as páginas do React (Q39, Q43).

Usa só ``http.server``, da biblioteca padrão. As rotas são:

- ``/api/instances``: os nomes das 18 instâncias dos experimentos;
- ``/api/run?...``: roda o GA com os parâmetros da URL e devolve o histórico;
- ``/api/tables``: as tabelas T1 a T5 de ``results/tabelas.json`` e a T6 de
  ``results/dominance.json``;
- ``/results/figures/<arquivo>.png``: os gráficos G1 a G5 (Q65);
- qualquer outro caminho: os arquivos do React já construídos em ``app/web/dist``.

Uso: ``python app/server.py``, depois de ``npm run build`` em ``app/web``. O
endereço é http://127.0.0.1:8000.
"""

import argparse
import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

from api import list_instances, parse_run_params, read_tables, run_with_history

ROOT = Path(__file__).resolve().parent.parent
INSTANCES_DIR = ROOT / "instances"
RESULTS_DIR = ROOT / "results"
WEB_DIR = ROOT / "app" / "web" / "dist"


def safe_file(base: Path, relative: str) -> Path | None:
    """O arquivo dentro de ``base``, ou ``None`` se o caminho tentar sair dela."""
    path = (base / relative.lstrip("/")).resolve()
    if path.is_file() and path.is_relative_to(base.resolve()):
        return path
    return None


class Handler(BaseHTTPRequestHandler):
    """Atende as rotas da API e os arquivos estáticos."""

    def do_GET(self) -> None:  # noqa: N802 (nome exigido pelo http.server)
        """Escolhe a rota e passa a pasta de referências. Ver Q63."""
        url = urlparse(self.path)
        api = {
            "/api/instances": lambda: list_instances(INSTANCES_DIR),
            "/api/tables": lambda: read_tables(RESULTS_DIR),
            "/api/run": lambda: run_with_history(
                parse_run_params(dict(parse_qsl(url.query))), INSTANCES_DIR, RESULTS_DIR
            ),
        }
        if url.path in api:
            self.answer_api(api[url.path])
        elif url.path.startswith("/results/"):
            self.answer_file(safe_file(RESULTS_DIR, url.path.removeprefix("/results/")))
        else:
            page = safe_file(WEB_DIR, url.path) or safe_file(WEB_DIR, "index.html")
            self.answer_file(page)

    def answer_api(self, produce) -> None:
        """Responde JSON; parâmetro inválido vira erro 400 com a mensagem (Q46)."""
        try:
            status, body = HTTPStatus.OK, produce()
        except ValueError as error:
            status, body = HTTPStatus.BAD_REQUEST, {"error": str(error)}
        except FileNotFoundError:
            status, body = HTTPStatus.NOT_FOUND, {
                "error": "Resultados ausentes: gere os CSVs com run_experiments.py; "
                "para as tabelas, execute também make_report.py"
            }
        self.send(status, json.dumps(body).encode(), "application/json")

    def answer_file(self, path: Path | None) -> None:
        """Entrega um arquivo, ou 404 se ele não existir."""
        if path is None:
            self.send(HTTPStatus.NOT_FOUND, b"nao encontrado", "text/plain")
            return
        kind = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        self.send(HTTPStatus.OK, path.read_bytes(), kind)

    def send(self, status: HTTPStatus, body: bytes, kind: str) -> None:
        """Escreve o status, os cabeçalhos e o corpo."""
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def main() -> None:
    """Sobe o servidor na porta pedida (8000 por padrão)."""
    parser = argparse.ArgumentParser(description="Servidor da interface do TP2.")
    parser.add_argument("--port", type=int, default=8000)
    port = parser.parse_args().port
    print(f"Interface em http://127.0.0.1:{port}")
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()


if __name__ == "__main__":
    main()
