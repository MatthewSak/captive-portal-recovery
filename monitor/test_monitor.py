from collections import deque
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from threading import Thread
import unittest


SCRIPT = Path(__file__).with_name("check-connectivity.sh")


@contextmanager
def local_probe(*responses):
    statuses = deque(responses)
    requests = []

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            requests.append(self.path)
            status = statuses.popleft() if statuses else 500
            self.send_response(status)
            if status == 302:
                self.send_header("Location", "/unexpected-redirect")
            self.end_headers()

        def log_message(self, _format, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), Handler) as server:
        thread = Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02})
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}/probe", requests
        finally:
            server.shutdown()
            thread.join()


class MonitorTest(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.lock = Path(temporary.name) / "probe.lock"

    def run_monitor(self, url, attempts=2):
        return subprocess.run(
            ["sh", str(SCRIPT)],
            env={
                **os.environ,
                "PROBE_URL": url,
                "PROBE_ATTEMPTS": str(attempts),
                "PROBE_DELAY": "0",
                "LOCK_DIR": str(self.lock),
            },
            capture_output=True,
            text=True,
            timeout=30,
        )

    def test_healthy(self):
        with local_probe(204) as (url, requests):
            result = self.run_monitor(url)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(requests, ["/probe"])
        self.assertIn("Upstream reachable", result.stdout)
        self.assertFalse(self.lock.exists())

    def test_retry_after_unavailable_probe(self):
        with local_probe(503, 204) as (url, requests):
            result = self.run_monitor(url)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(requests, ["/probe", "/probe"])
        self.assertIn("attempt 2", result.stdout)

    def test_portal_redirect_is_not_followed(self):
        with local_probe(302, 302) as (url, requests):
            result = self.run_monitor(url)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(requests, ["/probe", "/probe"])
        self.assertIn("authorized sign-in", result.stderr)
        self.assertFalse(self.lock.exists())

    def test_http_success_without_expected_status_is_not_healthy(self):
        with local_probe(200) as (url, requests):
            result = self.run_monitor(url, attempts=1)
        self.assertEqual(result.returncode, 1)
        self.assertEqual(requests, ["/probe"])

    def test_concurrent_check_uses_lock(self):
        self.lock.mkdir()
        with local_probe(204) as (url, requests):
            result = self.run_monitor(url)
        self.assertEqual(result.returncode, 3)
        self.assertEqual(requests, [])
        self.assertTrue(self.lock.is_dir())

    def test_invalid_probe_never_makes_request(self):
        result = self.run_monitor("file:///etc/hosts")
        self.assertEqual(result.returncode, 2)
        self.assertFalse(self.lock.exists())


if __name__ == "__main__":
    unittest.main()
