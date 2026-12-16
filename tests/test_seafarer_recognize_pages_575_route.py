"""Seafarer route `recognize-pages-575`: a scan of several pages is recognised whole.

Owner 16.12.2026 (case 575, the decisions page of the afternoon: «575 — 1», «завести маршрут стража и отправлять»):
«Scan several pages into one PDF» sent only page 1 to recognition. The fix hands every collected page to the
classifier (`dist/index.html`), which builds the same PDF that is saved (`ai.rs` calls the builder of `documents.rs`).
The route is narrow:
  * exactly four files, no wildcard;
  * the page, the classifier and the page's harness must move together (require_all_of);
  * not a release task, no exact set; no workflow, no other native file, no existing route widened.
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
LOADER = SourceFileLoader("guard_recognize_pages_575", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "recognize-pages-575"
REQUIRED = ["dist/index.html", "src-tauri/src/commands/ai.rs", "tests/bundled_plugin_isolation_harness.mjs"]
BUILDER = "src-tauri/src/commands/documents.rs"


class SeafarerRecognizePages575RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_page_the_classifier_and_the_harness_route_to_the_task(self):
        for diff in (REQUIRED + [BUILDER], REQUIRED):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_part_of_the_change_is_not_routed_here(self):
        for diff in (["src-tauri/src/commands/ai.rs", BUILDER], ["dist/index.html", BUILDER, "tests/bundled_plugin_isolation_harness.mjs"],
                     ["dist/index.html", "src-tauri/src/commands/ai.rs"], [BUILDER]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_the_older_routes_keep_their_changes(self):
        self.assertEqual(MODULE.resolve_task(self.config, ["src-tauri/src/commands/ai.rs"])["task"], "ai-recognize-257")
        self.assertEqual(MODULE.resolve_task(self.config, ["dist/index.html", "tests/bundled_plugin_isolation_harness.mjs"])["task"], "plugin-host")

    def test_file_set_is_exactly_four_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED + [BUILDER]))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(REQUIRED + [BUILDER]))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/src/lib.rs", "src-tauri/src/db.rs", "src-tauri/src/commands/mod.rs", "src-tauri/src/commands/vault.rs",
                      "src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "dist/vessel-db.js", "tests/one_account_sync_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + [BUILDER, extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for f in ("src-tauri/src/commands/ai.rs", BUILDER):
            self.assertFalse(self.allowed("plugin-host", f), f)
        self.assertEqual(self.config["allowed_file_patterns"]["ai-recognize-257"], ["src-tauri/src/commands/ai.rs"])

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_harness_commands_run_the_harness_of_the_page(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        self.assertIn("node tests/bundled_plugin_isolation_harness.mjs", commands)
        self.assertIn("node tests/no_dead_tauri_invoke_harness.mjs", commands)


if __name__ == "__main__":
    unittest.main()
