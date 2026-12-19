"""Seafarer route `cv-layouts-882`: three layouts of one CV.

Owner 19.12.2026 (case 882, the decisions page: «Даю слово, заводи маршрут и открывай PR»): above the CV preview the
phone shows «Brief», «Detailed» and «Sea service». The file is drawn natively, so the change moves the page
(`dist/index.html`), the renderer (`cv.rs`), the two commands that hand the file out (`cv_commands.rs`, `packages.rs`)
and the page's harness together; `db.rs` may come along (its tests call those commands).
The route is narrow:
  * exactly six files, no wildcard;
  * the page, the renderer, both commands and the harness must move together (require_all_of);
  * it stands before the one-off `no-safe-cv-104`, whose native-only change keeps its route;
  * not a release task, no exact set; no workflow, no other native file.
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
LOADER = SourceFileLoader("guard_cv_layouts_882", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "cv-layouts-882"
REQUIRED = ["dist/index.html", "src-tauri/src/commands/cv_commands.rs", "src-tauri/src/commands/packages.rs", "src-tauri/src/cv.rs",
            "tests/bundled_plugin_isolation_harness.mjs"]
DB = "src-tauri/src/db.rs"
NATIVE = ["src-tauri/src/commands/cv_commands.rs", "src-tauri/src/commands/packages.rs", "src-tauri/src/cv.rs"]


class SeafarerCvLayouts882RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_page_the_renderer_the_commands_and_the_harness_route_to_the_task(self):
        for diff in (REQUIRED + [DB], REQUIRED):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_part_of_the_change_is_not_routed_here(self):
        for diff in (NATIVE, NATIVE + [DB], NATIVE + ["dist/index.html"], ["dist/index.html", "tests/bundled_plugin_isolation_harness.mjs"],
                     [r for r in REQUIRED if r != "src-tauri/src/cv.rs"], [DB]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_the_older_routes_keep_their_changes(self):
        self.assertEqual(MODULE.resolve_task(self.config, NATIVE)["task"], "no-safe-cv-104")
        self.assertEqual(MODULE.resolve_task(self.config, NATIVE + [DB, "src-tauri/src/lib.rs"])["task"], "no-safe-cv-104")
        self.assertEqual(MODULE.resolve_task(self.config, ["src-tauri/src/cv.rs"])["task"], "career-pattern-302")
        self.assertEqual(MODULE.resolve_task(self.config, ["dist/index.html", "tests/bundled_plugin_isolation_harness.mjs"])["task"], "plugin-host")

    def test_file_set_is_exactly_six_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED + [DB]))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(REQUIRED + [DB]))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/src/lib.rs", "src-tauri/src/commands/mod.rs", "src-tauri/src/commands/vault.rs",
                      "src-tauri/src/commands/mail_intent.rs", "src-tauri/Cargo.toml", "src-tauri/tauri.conf.json",
                      ".github/workflows/skipi-guard.yml", "dist/vessel-db.js", "tests/one_account_sync_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + [DB, extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for f in NATIVE + [DB]:
            self.assertFalse(self.allowed("plugin-host", f), f)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_harness_commands_run_the_harness_of_the_page(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        self.assertIn("node tests/bundled_plugin_isolation_harness.mjs", commands)
        self.assertIn("node tests/no_dead_tauri_invoke_harness.mjs", commands)


if __name__ == "__main__":
    unittest.main()
