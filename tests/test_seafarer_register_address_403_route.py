"""Seafarer route `register-address-403` (owner 29.12.2026, case 403, answer 151c-first: «Делай обе: маршрут сторожа разрешаю»).

Case 403, the first-login walk of 29.12.2026: «Register» and «Forgot password?» of the first screen opened the former
assistant.skipi.app instead of account.skipi.app. The address was pinned by harnesses of several routes at once
(`plugin-host`, `entry-fork-187`, `chartering-031`), so no existing route could carry the fix in one change.
The route is narrow:
  * the page and four harnesses, no wildcard; no module file, no native code, no manifest;
  * all five files must move together (require_all_of is the whole set);
  * not a release task, no exact set; the default task `plugin-host` and `entry-fork-187` are not widened.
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
LOADER = SourceFileLoader("guard_register_address_403", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "register-address-403"
PAGE = "dist/index.html"
BUNDLED, CHARTERING = "tests/bundled_plugin_isolation_harness.mjs", "tests/chartering_harness.mjs"
GATE, PRESENCE = "tests/login_gate_first_screen_harness.mjs", "tests/seafarer_presence_contract_harness.mjs"
FILES = [PAGE, BUNDLED, CHARTERING, GATE, PRESENCE]


class SeafarerRegisterAddress403RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_whole_change_routes_to_the_task(self):
        self.assertEqual(MODULE.resolve_task(self.config, FILES)["task"], TASK)
        self.assertEqual(MODULE.resolve_task(self.config, list(reversed(FILES)))["task"], TASK)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_without_any_of_the_five_files_it_is_not_this_route(self):
        for missing in FILES:
            diff = [f for f in FILES if f != missing]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, missing)
        for alone in ([PAGE], [PAGE, BUNDLED], [PAGE, GATE], [GATE], [CHARTERING], [PAGE, BUNDLED, GATE]):
            self.assertNotEqual(MODULE.resolve_task(self.config, alone)["task"], TASK, alone)

    def test_file_set_is_exactly_five_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["when_all_files_in"], FILES)
        self.assertEqual(routing[0]["require_all_of"], FILES)
        for pattern in self.config["allowed_file_patterns"][TASK]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("dist/skipi-chartering.js", "dist/CHARTERING_VERSION", "dist/plugin-host-ui.js", "src-tauri/Cargo.toml", "src-tauri/src/lib.rs",
                      "src-tauri/src/commands/app_login.rs", "src-tauri/src/commands/chartering.rs", "presence-manifest.json",
                      ".github/workflows/skipi-guard.yml", "tests/role_modules_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_other_routes_are_not_widened(self):
        for other in (GATE, CHARTERING):
            self.assertFalse(self.allowed("plugin-host", other), other)
        self.assertEqual(MODULE.resolve_task(self.config, [PAGE, BUNDLED])["task"], "plugin-host")
        self.assertEqual(MODULE.resolve_task(self.config, [PAGE, GATE])["task"], "entry-fork-187")
        self.assertEqual(MODULE.resolve_task(self.config, [PAGE, BUNDLED, GATE])["task"], "entry-fork-187")

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config["release_tasks"])
        self.assertNotIn(TASK, self.config["exact_task_file_sets"])

    def test_every_harness_of_the_change_is_run(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        for harness in (BUNDLED, CHARTERING, GATE, PRESENCE):
            self.assertIn("node " + harness, commands)
        self.assertEqual(len(commands), len(set(commands)))


if __name__ == "__main__":
    unittest.main()
