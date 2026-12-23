"""Seafarer route `third-party-name-979` (owner 23.12.2026, case 979, answer 979-guard: «Да, добавь разрешение и отправь проверку»).

Case 979 took the name of a third-party service out of Skipi. The page was cleaned through the default route; what had no route
is the guard against its return: a check in the port-set harness that no shipped file names that service, and the comments of
the two chartering-set harnesses that quoted it.
The route is narrow:
  * two test files, no wildcard; no page, no module file, no native code;
  * the harness that carries the check must move (require_any_of);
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
LOADER = SourceFileLoader("guard_third_party_name_979", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "third-party-name-979"
PORT, VESSEL = "tests/chartering_port_set_harness.mjs", "tests/chartering_vessel_set_harness.mjs"
FILES = [PORT, VESSEL]


class SeafarerThirdPartyName979RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_check_alone_or_with_the_other_harness_routes_to_the_task(self):
        for diff in ([PORT], FILES):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_the_vessel_harness_alone_is_not_this_route(self):
        self.assertNotEqual(MODULE.resolve_task(self.config, [VESSEL])["task"], TASK)

    def test_file_set_is_exactly_two_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["when_all_files_in"], FILES)
        self.assertEqual(routing[0]["require_any_of"], [PORT])
        for pattern in self.config["allowed_file_patterns"][TASK]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("dist/index.html", "dist/port-db.js", "dist/skipi-chartering.js", "src-tauri/Cargo.toml", "src-tauri/src/lib.rs",
                      ".github/workflows/skipi-guard.yml", "tests/bundled_plugin_isolation_harness.mjs", "tests/role_modules_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", PORT))
        self.assertFalse(self.allowed("plugin-host", VESSEL))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config["release_tasks"])
        self.assertNotIn(TASK, self.config["exact_task_file_sets"])

    def test_both_harnesses_are_run(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        self.assertIn("node tests/chartering_port_set_harness.mjs", commands)
        self.assertIn("node tests/chartering_vessel_set_harness.mjs", commands)
        self.assertEqual(len(commands), len(set(commands)))


if __name__ == "__main__":
    unittest.main()
