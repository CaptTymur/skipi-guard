"""Seafarer route `information-sync-973` (owner 23.12.2026, case 973, answer guard-2: «Да, оба разрешения»).

Two small repairs had no route. The screen «Information» lives in its own file (`dist/intelligence.js`): taking away its intro
card and repeated title - what case 973 did on the other phone screens - touched that file alone, and the routes that know it
(`salary-survey-7`) demand native files. And the harness of one-account sync went red on main after the documents list of
case 973: its sandbox lacks a function the page now calls; repairing the harness alone fitted no route either.
The route is narrow:
  * four files, no wildcard: the screen's file, its styles, the page's harness and the sync harness; no page, no native code;
  * one of the two subjects must move (require_any_of): the screen's file or the sync harness;
  * not a release task, no exact set; the default task `plugin-host` is not widened.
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
LOADER = SourceFileLoader("guard_information_sync_973", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "information-sync-973"
FILES = ["dist/intelligence.css", "dist/intelligence.js", "tests/bundled_plugin_isolation_harness.mjs", "tests/one_account_sync_harness.mjs"]
SCREEN, SYNC = "dist/intelligence.js", "tests/one_account_sync_harness.mjs"


class SeafarerInformationSync973RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_each_repair_alone_routes_to_the_task(self):
        for diff in ([SYNC], [SCREEN], [SCREEN, "dist/intelligence.css"], [SCREEN, "tests/bundled_plugin_isolation_harness.mjs"], FILES):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_styles_or_the_page_harness_alone_are_not_this_route(self):
        for diff in (["dist/intelligence.css"], ["tests/bundled_plugin_isolation_harness.mjs"], ["dist/intelligence.css", "tests/bundled_plugin_isolation_harness.mjs"]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_four_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["when_all_files_in"], FILES)
        self.assertEqual(routing[0]["require_any_of"], [SCREEN, SYNC])
        for pattern in self.config["allowed_file_patterns"][TASK]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("dist/index.html", "src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "src-tauri/src/commands/salary_survey.rs", "src-tauri/src/commands/vault.rs", "src-tauri/src/lib.rs",
                      "dist/vessel-db.js", "tests/role_modules_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, [SCREEN, SYNC, extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", SYNC))
        self.assertFalse(self.allowed("plugin-host", SCREEN))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config["release_tasks"])
        self.assertNotIn(TASK, self.config["exact_task_file_sets"])

    def test_the_harnesses_of_both_repairs_are_run(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        self.assertIn("node tests/bundled_plugin_isolation_harness.mjs", commands)
        self.assertIn("node tests/one_account_sync_harness.mjs", commands)
        self.assertEqual(len(commands), len(set(commands)))


if __name__ == "__main__":
    unittest.main()
