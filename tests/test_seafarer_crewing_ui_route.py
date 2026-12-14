"""Seafarer route `crewing-ui-106`: the crewing workplace dashboard and the Crew Flow redesign (concept A).

Owner 14.12.2026 (tasks/106): «Экран крю флоу.. ужасный дизайн… сначала даем сжато все необходимое чтобы сделать вывод
и дальше работать с кандидатом (смотреть его доки), связаться с ним.. и все.. минимум… а когда открывается рабочее место,
пока пользователь не кликнул на один из модулей — ему нужно показать дашборд»; concept A chosen on the Claude Design
canvas; the word for this route: «даю слово на новое правило». No native code: the screen is `dist/index.html`, and the
three page harnesses that pin the old card's order move with it.
The route is narrow:
  * exactly four files, no wildcard;
  * the page and the role-modules harness must both move (require_all_of);
  * not a release task, no exact set;
  * no native file, no workflow, no existing route widened.
"""
from __future__ import annotations

import importlib.util
import json
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "bin/skipi-guard"
CONFIG = ROOT / "configs/homes/seafarer.json"
LOADER = SourceFileLoader("guard_crewing_ui", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "crewing-ui-106"
REQUIRED = ["dist/index.html", "tests/role_modules_harness.mjs"]
OPTIONAL = ["tests/bundled_plugin_isolation_harness.mjs", "tests/jobs_profile_visibility_harness.mjs"]


class SeafarerCrewingUiRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_change_with_the_required_files_routes_to_the_task(self):
        for diff in (REQUIRED + OPTIONAL, REQUIRED + OPTIONAL[:1], REQUIRED + OPTIONAL[1:], REQUIRED):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_change_without_a_required_file_is_not_routed(self):
        for diff in (OPTIONAL, REQUIRED[1:] + OPTIONAL, REQUIRED[:1] + OPTIONAL[1:]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_four_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED + OPTIONAL))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/src/commands/crewing_intake.rs", "src-tauri/src/commands/crewing.rs", "src-tauri/src/lib.rs",
                      "src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "src-tauri/src/commands/documents.rs", "dist/plugin-host-ui.js", "tests/one_account_sync_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + OPTIONAL + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", "tests/role_modules_harness.mjs"))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_harness_commands_run_the_three_page_harnesses(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        for f in ["tests/role_modules_harness.mjs"] + OPTIONAL:
            self.assertIn("node " + f, commands)


if __name__ == "__main__":
    unittest.main()
