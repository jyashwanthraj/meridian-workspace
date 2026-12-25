"""Integration tests for the BackfillSim local HTTP UI handler."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from pathlib import Path

from src.ui.server import BackfillSimState, make_handler


class _FakeSocket:
    """Minimal in-memory socket shim for testing BaseHTTPRequestHandler without TCP."""

    def __init__(self, raw_request: bytes) -> None:
        self._rfile = io.BytesIO(raw_request)
        self._wfile = io.BytesIO()

    def makefile(self, mode: str, *args: object, **kwargs: object) -> io.BytesIO:
        return self._rfile if "r" in mode else self._wfile

    def sendall(self, data: bytes) -> None:
        self._wfile.write(data)

    def raw_response(self) -> bytes:
        return self._wfile.getvalue()


def _dispatch(
    handler_cls: type,
    method: str,
    path: str,
    body: dict[str, object] | None = None,
) -> tuple[int, str]:
    payload = json.dumps(body).encode("utf-8") if body is not None else b""
    headers = [f"{method} {path} HTTP/1.1", "Host: 127.0.0.1"]
    if payload:
        headers.append("Content-Type: application/json")
        headers.append(f"Content-Length: {len(payload)}")
    raw = ("\r\n".join(headers) + "\r\n\r\n").encode("utf-8") + payload
    sock = _FakeSocket(raw)
    handler_cls(sock, ("127.0.0.1", 0), None)
    resp_bytes = sock.raw_response()
    head, _, resp_body = resp_bytes.partition(b"\r\n\r\n")
    status_line = head.splitlines()[0].decode("utf-8")
    status_code = int(status_line.split(" ", 2)[1])
    return status_code, resp_body.decode("utf-8")


class TestUIServer(unittest.TestCase):
    def test_ui_and_api_endpoints(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            state = BackfillSimState(
                samples_dir=tmp_path / "samples",
                gold_dir=tmp_path / "gold",
            )
            handler_cls = make_handler(state)

            status, html = _dispatch(handler_cls, "GET", "/")
            self.assertEqual(status, 200)
            self.assertIn("BackfillSim", html)

            status, raw = _dispatch(handler_cls, "GET", "/api/health")
            self.assertEqual(status, 200)
            self.assertEqual(json.loads(raw)["status"], "ok")

            status, raw = _dispatch(handler_cls, "GET", "/api/catalog")
            self.assertEqual(status, 200)
            catalog = json.loads(raw)
            self.assertGreaterEqual(len(catalog["tables"]), 1)

            status, raw = _dispatch(
                handler_cls,
                "POST",
                "/api/simulate",
                {
                    "table": "raw_orders",
                    "start": catalog["min_date"],
                    "end": catalog["max_date"],
                    "workers": 4,
                    "worker_memory_gb": 64,
                    "max_wave_gb": 50,
                },
            )
            self.assertEqual(status, 200)
            sim = json.loads(raw)
            self.assertIn("report", sim)
            self.assertGreater(sim["report"]["total_partitions"], 0)

            status, raw = _dispatch(handler_cls, "GET", "/api/audit")
            self.assertEqual(status, 200)
            self.assertEqual(len(json.loads(raw)["runs"]), 1)

            status, _ = _dispatch(handler_cls, "GET", "/api/does-not-exist")
            self.assertEqual(status, 404)


if __name__ == "__main__":
    unittest.main()
