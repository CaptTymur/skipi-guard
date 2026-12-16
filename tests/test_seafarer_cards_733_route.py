"""Seafarer route `cards-733`: the card of a port, the search of Port DB and the card of a vessel.

Owner 16.12.2026 (case 733): chose the mock-up 733-30 «Сводка сверху» — a short head, three tiles by profile, two
buttons and the one tab rail — and on the decisions page of the day answered «733 — 1»: «завести маршрут стража и
отправлять». No native code: the screens are `dist/port-db.js` and `dist/vessel-db.js` with their styles, the home's
side is `dist/index.html`, and the three harnesses that pin the old cards move with them.
The route is narrow:
  * exactly eight files, no wildcard;
  * one of the two screens must move (require_any_of);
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
LOADER = SourceFileLoader("guard_cards_733", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "cards-733"
SCREENS = ["dist/port-db.js", "dist/vessel-db.js"]
OTHER = ["dist/index.html", "dist/port-db.css", "dist/vessel-db.css", "tests/port_db_harness.mjs",
         "tests/chartering_port_set_harness.mjs", "tests/chartering_vessel_set_harness.mjs"]


class SeafarerCards733RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_cards_with_their_styles_and_harnesses_route_to_the_task(self):
        port = ["dist/index.html", "dist/port-db.js", "dist/port-db.css", "tests/port_db_harness.mjs", "tests/chartering_port_set_harness.mjs"]
        vessel = ["dist/index.html", "dist/vessel-db.js", "dist/vessel-db.css", "tests/chartering_vessel_set_harness.mjs"]
        for diff in (SCREENS + OTHER, port, vessel):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_change_without_a_screen_is_not_routed(self):
        for diff in (OTHER, ["dist/index.html", "dist/port-db.css", "tests/port_db_harness.mjs"], ["dist/vessel-db.css"]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_the_narrower_routes_keep_their_changes(self):
        self.assertEqual(MODULE.resolve_task(self.config, ["dist/index.html", "dist/port-db.js", "tests/chartering_port_set_harness.mjs"])["task"], "chartering-port-set-040")

    def test_file_set_is_exactly_eight_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(SCREENS + OTHER))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_any_of"], SCREENS)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(SCREENS + OTHER))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/src/commands/port_reviews.rs", "src-tauri/src/commands/chartering.rs", "src-tauri/src/lib.rs",
                      "src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "dist/skipi-ports.js", "dist/PORTS_VERSION", "dist/skipi-vessel.js", "dist/plugin-host-ui.js",
                      "tests/one_account_sync_harness.mjs", "tests/bundled_plugin_isolation_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, SCREENS + OTHER + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for f in SCREENS + ["dist/port-db.css", "dist/vessel-db.css", "tests/port_db_harness.mjs"]:
            self.assertFalse(self.allowed("plugin-host", f), f)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_harness_commands_run_the_harnesses_of_both_screens(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        for f in ("tests/port_db_harness.mjs", "tests/chartering_port_set_harness.mjs", "tests/chartering_vessel_set_harness.mjs",
                  "tests/vessel_db_contract_harness.mjs", "tests/bundled_plugin_isolation_harness.mjs"):
            self.assertIn("node " + f, commands)


if __name__ == "__main__":
    unittest.main()
