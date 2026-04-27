from __future__ import annotations

import json
import traceback
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from montrix_bootstrap import wire
from platform.config.service import load_local_env
from platform.runtime.service import (
    assemble_binance_read_only_runtime_payload,
    assemble_binance_read_only_unavailable_payload,
)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        container = wire()
        parsed_url = urlparse(self.path)

        if parsed_url.path == "/healthz":
            self._write_json(200, {"status": "ok"})
            return

        if parsed_url.path == "/api/runtime/binance-market-candles":
            query = parse_qs(parsed_url.query)
            payload = container.binance_runtime_service.collect_ui_klines_payload(
                symbol=query.get("symbol", [container.settings.binance_primary_symbol])[0],
                interval=query.get("interval", ["1m"])[0],
                limit=query.get("limit", ["120"])[0],
            )
            self._write_json(200, payload)
            return

        if parsed_url.path == "/api/runtime/binance-read-only":
            try:
                payload = assemble_binance_read_only_runtime_payload(container)
                self._write_json(200, payload)
            except Exception as exc:
                print("MONTRIX runtime error:")
                traceback.print_exc()
                error_text = str(exc) or type(exc).__name__ or "BINANCE_RUNTIME_UNAVAILABLE"
                payload = assemble_binance_read_only_unavailable_payload(
                    container,
                    error=error_text,
                    error_type=type(exc).__name__,
                )
                self._write_json(503, payload)
            return

        self._write_json(404, {"error": "not_found"})

    def log_message(self, format: str, *args) -> None:
        return None

    def _write_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)


def main() -> int:
    loaded_env = load_local_env()
    server = ThreadingHTTPServer(("127.0.0.1", 8000), Handler)
    print("MONTRIX read-only API listening on http://127.0.0.1:8000")
    print(f"MONTRIX local .env: {loaded_env if loaded_env is not None else 'NOT FOUND'}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())