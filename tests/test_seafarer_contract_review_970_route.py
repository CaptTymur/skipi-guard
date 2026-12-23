"""Seafarer route `contract-review-970`: the review after a contract (owner 22.12.2026, case 970: «беремся», «отлично. принимаю.
берем.»; 23.12.2026, answer 970-guard: «Да: старые формы удалить, кнопку переименовать, маршрут сторожа завести»).

One review screen replaces the phone's quick assessment and the computer's long form. Both forms lived in the page, and the
vessel-card harness (`tests/chartering_vessel_set_harness.mjs`, route `cards-733`) named their functions - so removing them
moves the page, the page's harness and that harness together. The module «My Vessel» is not in this route: its button comes
through `vessel-module-bump`.
The route is narrow:
  * exactly three files, no wildcard, no native code, no module file;
  * all three must move (require_all_of): the page never goes without both harnesses;
  * not a release task, no exact set;
  * no existing route - and not the default task `plugin-host` - is widened.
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
LOADER = SourceFileLoader("guard_contract_review_970", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "contract-review-970"
FILES = ["dist/index.html", "tests/bundled_plugin_isolation_harness.mjs", "tests/chartering_vessel_set_harness.mjs"]


class SeafarerContractReview970RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_three_files_route_to_the_task(self):
        self.assertEqual(MODULE.resolve_task(self.config, FILES)["task"], TASK)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_a_change_without_one_of_the_files_is_not_routed(self):
        for diff in (FILES[:2], FILES[1:], [FILES[0], FILES[2]], FILES[:1]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_the_page_with_its_harness_alone_still_goes_the_default_way(self):
        self.assertEqual(MODULE.resolve_task(self.config, FILES[:2])["task"], "plugin-host")

    def test_file_set_is_exactly_three_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], FILES)
        self.assertEqual(routing[0]["when_all_files_in"], FILES)
        for pattern in self.config["allowed_file_patterns"][TASK]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml", "dist/skipi-vessel.js",
                      "dist/vessel-db.js", "dist/VESSEL_VERSION", "src-tauri/src/commands/review.rs", "src-tauri/src/commands/documents.rs",
                      "src-tauri/src/lib.rs", "tests/my_vessel_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_and_the_cards_route_are_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", "tests/chartering_vessel_set_harness.mjs"))
        self.assertFalse(self.allowed("cards-733", "tests/bundled_plugin_isolation_harness.mjs"))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config["release_tasks"])
        self.assertNotIn(TASK, self.config["exact_task_file_sets"])

    def test_the_harnesses_that_name_the_forms_are_run(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        self.assertIn("node tests/bundled_plugin_isolation_harness.mjs", commands)
        self.assertIn("node tests/chartering_vessel_set_harness.mjs", commands)
        self.assertEqual(len(commands), len(set(commands)))


if __name__ == "__main__":
    unittest.main()
