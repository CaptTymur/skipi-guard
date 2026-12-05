"""Seafarer route `experience-roles-516`: per-contract company roles on a sea service record.

Owner 04.12.2026 (case 516): in Experience let the seafarer name, apart from the common company field, the
technical manager (with its own optional IMO company number), the commercial manager and the crewing agency
of a contract. The record gains four columns (`db.rs`), the commands take them (`work_history.rs`), the sync
entity carries them (`account_sync.rs`), the forms and the contract row live in `dist/index.html` with their
checks in the bundled harness. The route is narrow:
  * exactly five files, no wildcard;
  * all five must move (require_all_of): no storage without the form, no code without its test;
  * not a release task, no exact set;
  * no existing route — and not the default task `plugin-host` — is widened.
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
LOADER = SourceFileLoader("guard_experience_roles", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "experience-roles-516"
REQUIRED = ["dist/index.html", "src-tauri/src/commands/account_sync.rs", "src-tauri/src/commands/work_history.rs",
            "src-tauri/src/db.rs", "tests/bundled_plugin_isolation_harness.mjs"]


class SeafarerExperienceRolesRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_change_with_the_five_files_routes_to_the_task(self):
        self.assertEqual(MODULE.resolve_task(self.config, REQUIRED)["task"], TASK)
        self.assertTrue(all(self.allowed(TASK, f) for f in REQUIRED))

    def test_a_change_without_one_of_the_files_is_not_routed(self):
        for i in range(len(REQUIRED)):
            diff = REQUIRED[:i] + REQUIRED[i + 1:]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_five_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "src-tauri/src/commands/documents.rs", "src-tauri/src/api.rs", "src-tauri/src/lib.rs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for path in ("src-tauri/src/db.rs", "src-tauri/src/commands/work_history.rs"):
            self.assertFalse(self.allowed("plugin-host", path), path)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
