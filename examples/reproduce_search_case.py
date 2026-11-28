#!/usr/bin/env python3
"""Run an invented search scenario against two temporary local HTTP providers.

This is a demonstration fixture, not a live search-provider benchmark.
No outbound network calls or file writes. JSON evidence is printed to stdout.
"""
import hashlib
import json
import socket
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import urlopen


class Provider(BaseHTTPRequestHandler):
    def log_message(self, *_args):
        pass

    def do_GET(self):
        if self.server.delayed:
            self.server.release.wait(10)
        payload = json.dumps({"results": [{"id": "fixture-document", "title": "Example knowledge document"}]}).encode()
        try:
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)
        except (BrokenPipeError, ConnectionResetError):
            pass


def request(server, timeout):
    started = time.perf_counter()
    try:
        with urlopen(f"http://127.0.0.1:{server.server_port}/search", timeout=timeout) as response:
            data = json.load(response)
        return {"outcome": "response", "elapsed_seconds": round(time.perf_counter() - started, 4), "data": data}
    except (TimeoutError, socket.timeout):
        return {"outcome": "timeout", "elapsed_seconds": round(time.perf_counter() - started, 4)}


def main():
    servers = []
    try:
        for delayed in (True, False):
            server = ThreadingHTTPServer(("127.0.0.1", 0), Provider)
            server.delayed = delayed
            server.release = threading.Event()
            threading.Thread(target=server.serve_forever, daemon=True).start()
            servers.append(server)
        baseline = request(servers[0], 0.15)
        raised = request(servers[0], 0.75)
        switched = request(servers[1], 0.75)
        expected_document = any(item.get("id") == "fixture-document" for item in switched.get("data", {}).get("results", []))
        checks = {
            "baseline_times_out": baseline["outcome"] == "timeout",
            "higher_timeout_still_times_out": raised["outcome"] == "timeout",
            "replacement_provider_responds": switched["outcome"] == "response",
            "expected_document_returned": expected_document,
        }
        now = datetime.now(timezone.utc)
        result = {
            "scenario": "invented local HTTP fixture; no production provider",
            "run_id": "search-demo-" + now.strftime("%Y%m%dT%H%M%SZ"),
            "executed_at": now.isoformat(),
            "fixture_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
            "baseline": baseline,
            "attempt_increase_timeout": {"observation": raised, "prediction_passed": raised["outcome"] == "response"},
            "attempt_switch_provider": {"observation": switched, "predictions": {"request_completes": switched["outcome"] == "response", "expected_document_returned": expected_document}},
            "fixture_checks": checks,
            "passed": sum(checks.values()),
            "total": len(checks),
        }
        print(json.dumps(result, indent=2))
        return 0 if all(checks.values()) else 1
    finally:
        for server in servers:
            server.release.set()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    raise SystemExit(main())
