"""Standalone HTTP regression checks for a running local AI service."""

import os
import unittest
from urllib.error import HTTPError
from urllib.request import Request, urlopen


TIMEOUT_SECONDS = 5
EXPECTED_HEALTH_BODY = b'{"status":"ok"}'


def service_port() -> int:
    """Read the explicit loopback port without falling back to a default."""
    value = os.environ.get("AI_SERVICE_PORT")
    if value is None or not value.isdecimal():
        raise RuntimeError("AI_SERVICE_PORT must be an explicit numeric port")

    port = int(value)
    if not 1 <= port <= 65535:
        raise RuntimeError("AI_SERVICE_PORT must be between 1 and 65535")
    return port


class HealthHttpTests(unittest.TestCase):
    """Exercise the actual local Uvicorn service over loopback HTTP."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.base_url = f"http://127.0.0.1:{service_port()}"

    def request(self, path: str, method: str = "GET") -> tuple[int, str, str | None, bytes]:
        request = Request(f"{self.base_url}{path}", method=method)
        try:
            response = urlopen(request, timeout=TIMEOUT_SECONDS)
        except HTTPError as error:
            response = error

        try:
            return (
                response.status,
                response.headers.get_content_type(),
                response.headers.get("Allow"),
                response.read(),
            )
        finally:
            response.close()

    def assert_health_is_preserved(self) -> None:
        status, content_type, _allow, body = self.request("/health")
        self.assertEqual(status, 200)
        self.assertEqual(content_type, "application/json")
        self.assertEqual(body, EXPECTED_HEALTH_BODY)

    def test_health_returns_ok(self) -> None:
        status, content_type, _allow, body = self.request("/health")

        self.assertEqual(status, 200)
        self.assertEqual(content_type, "application/json")
        self.assertEqual(body, EXPECTED_HEALTH_BODY)

    def test_unknown_route_returns_http_baseline_not_found(self) -> None:
        status, content_type, _allow, body = self.request("/__baseline_missing__")

        self.assertEqual(status, 404)
        self.assertEqual(content_type, "application/json")
        self.assertEqual(body, b'{"detail":"Not Found"}')
        self.assert_health_is_preserved()

    def test_health_post_returns_http_baseline_method_not_allowed(self) -> None:
        status, content_type, allow, body = self.request("/health", method="POST")

        self.assertEqual(status, 405)
        self.assertEqual(content_type, "application/json")
        self.assertEqual(allow, "GET")
        self.assertEqual(body, b'{"detail":"Method Not Allowed"}')
        self.assert_health_is_preserved()


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(HealthHttpTests)
    if suite.countTestCases() != 3:
        raise SystemExit("integration suite must contain exactly three tests")

    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if (
        result.testsRun != 3
        or not result.wasSuccessful()
        or result.skipped
        or result.expectedFailures
    ):
        raise SystemExit(1)
