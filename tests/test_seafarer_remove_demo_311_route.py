"""Seafarer route `remove-demo-311`: the demo is retired as a part of the architecture.

Owner 16.12.2026 (case 311: «убрать демо с развилки вообще и демо как часть архитектуры… не считать исполненным одно
лишь скрытие кнопки»; the decisions page for 17.12: «311 · приложение — 1», a new route of the guard, the demo profile
of the seafarer is deleted whole). One change deletes the Demo door and the choice of demo profiles from the page, the
native module that built the demo profile, its packaged archive and its two commands, and turns the demo contract
harness into the proof that there is no demo. The route is narrow:
  * exactly nine files, no wildcard, and all nine must move together (require_all_of) — a part of the removal is
    not a removal;
  * the demo contract harness is NOT dropped from any older route: they keep running it, now against «no demo»;
  * not a release task, no exact set; no workflow, no database layer, no existing route widened.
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
LOADER = SourceFileLoader("guard_remove_demo_311", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "remove-demo-311"
FILES = [
    "dist/index.html", "scripts/pre_release_smoke.py", "src-tauri/resources/demo-vault.zip",
    "src-tauri/src/commands/profile.rs", "src-tauri/src/demo.rs", "src-tauri/src/lib.rs",
    "tests/bundled_plugin_isolation_harness.mjs", "tests/demo_vault_contract_harness.mjs",
    "tests/login_gate_first_screen_harness.mjs",
]
DEMO_HARNESS = {"name": "seafarer_demo_vault_contract", "command": "node tests/demo_vault_contract_harness.mjs"}
OLDER_WITH_DEMO_HARNESS = ("consent193", "entry-fork-187", "mobile-ime-inset", "native-share", "mobile-189-native",
                           "demo-vault", "contract-sync", "ai-recognize-257", "one-account-sync-192")


class SeafarerRemoveDemo311RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_whole_removal_routes_to_the_task(self):
        self.assertEqual(MODULE.resolve_task(self.config, FILES)["task"], TASK)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_a_part_of_the_removal_is_not_routed_here(self):
        for missing in FILES:
            diff = [f for f in FILES if f != missing]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, missing)

    def test_the_older_routes_keep_their_changes(self):
        self.assertEqual(MODULE.resolve_task(self.config, ["dist/index.html", "tests/bundled_plugin_isolation_harness.mjs"])["task"], "plugin-host")
        self.assertEqual(MODULE.resolve_task(self.config, ["src-tauri/src/commands/ai.rs"])["task"], "ai-recognize-257")

    def test_file_set_is_exactly_nine_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(sorted(routing[0]["require_all_of"]), sorted(FILES))
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(FILES))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/src/db.rs", "src-tauri/src/commands/account_sync.rs", "src-tauri/src/commands/mod.rs",
                      "src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "presence-manifest.json", "tests/seafarer_presence_contract_harness.mjs", "dist/vessel-db.js"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for f in ("src-tauri/src/demo.rs", "src-tauri/resources/demo-vault.zip", "scripts/pre_release_smoke.py"):
            self.assertFalse(self.allowed("plugin-host", f), f)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_harness_commands_run_the_harnesses_of_the_change(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        for harness in ("bundled_plugin_isolation_harness", "login_gate_first_screen_harness", "demo_vault_contract_harness",
                        "seafarer_presence_contract_harness", "role_modules_harness", "no_dead_tauri_invoke_harness"):
            self.assertIn("node tests/%s.mjs" % harness, commands)

    def test_no_older_route_lost_the_demo_contract_harness(self):
        for task in OLDER_WITH_DEMO_HARNESS:
            self.assertIn(DEMO_HARNESS, self.config["harness_commands"][task], task)


if __name__ == "__main__":
    unittest.main()
