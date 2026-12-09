#!/usr/bin/env python3
"""Check narrow, public CI workflow invariants without parsing YAML."""

from __future__ import annotations

from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/ci.yml"


class CiWorkflowContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.workflow = WORKFLOW.read_text(encoding="utf-8")

    def test_runs_for_every_pull_request_without_path_filters(self) -> None:
        self.assertIn("  pull_request:\n  push:", self.workflow)
        self.assertNotIn("paths:", self.workflow)
        self.assertNotIn("paths-ignore:", self.workflow)

    def test_verify_invokes_this_workflow_contract(self) -> None:
        self.assertIn(
            "run: PYTHONDONTWRITEBYTECODE=1 python3 scripts/test_ci_workflow_contract.py",
            self.workflow,
        )

    def test_verify_is_read_only_and_uses_immutable_checkout(self) -> None:
        self.assertIn("permissions:\n  contents: read", self.workflow)
        self.assertNotIn("pull_request_target:", self.workflow)
        self.assertIn(
            "uses: actions/checkout@fbc6f3992d24b796d5a048ff273f7fcc4a7b6c09",
            self.workflow,
        )
        self.assertIn("persist-credentials: false", self.workflow)

    def test_verify_runs_fail_closed_container_checks_and_runtime_diagnostics(self) -> None:
        self.assertIn(
            "COMPOSE_DISABLE_ENV_FILE=1 docker compose -f compose.yaml config --quiet",
            self.workflow,
        )
        self.assertIn(
            "COMPOSE_DISABLE_ENV_FILE=1 python3 scripts/test_compose_contract.py",
            self.workflow,
        )
        self.assertIn(
            "COMPOSE_DISABLE_ENV_FILE=1 docker compose -p ai-ci-check -f compose.yaml run --build --rm --no-deps ai-check",
            self.workflow,
        )
        self.assertIn("if: failure()", self.workflow)
        self.assertIn("logs --no-color --tail 80 ai-service", self.workflow)
        self.assertIn("if: always()", self.workflow)
        self.assertIn("down --remove-orphans", self.workflow)
        self.assertNotIn("continue-on-error: true", self.workflow)

    def test_every_compose_command_disables_implicit_environment_files(self) -> None:
        for line in self.workflow.splitlines():
            if "docker compose" in line:
                self.assertIn("COMPOSE_DISABLE_ENV_FILE=1", line)


if __name__ == "__main__":
    unittest.main()
