"""Seafarer route `chartering-module-bump`: a new pinned build of @skipi/chartering, alone or with its wiring in the page.

Owner 05.12.2026 (case 349): the market card must name the time zone of «Published» — a change that lives wholly in the
module (`skipi-chartering` 1.4.1). The home takes the module as three files with a pin (CANON п.5, п.7); when the home
itself does not change, the only existing chartering route cannot carry the bump: it requires the native file
`src-tauri/src/commands/chartering.rs` to move. This route carries a bump alone:
  * exactly six files, no wildcard: the pin, the module's script and styles, the page that wires the module, and the
    two harnesses that check them (cases 349 and 567: a module change often needs a line in the page — a notification
    text, a tile — and still no native code);
  * the pin, the script and the chartering harness must move together: no bump without its check;
  * no native code, not a release task, no exact set;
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
LOADER = SourceFileLoader("guard_chartering_module_bump", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "chartering-module-bump"
FILES = ["dist/CHARTERING_VERSION", "dist/index.html", "dist/skipi-chartering.css", "dist/skipi-chartering.js",
         "tests/bundled_plugin_isolation_harness.mjs", "tests/chartering_harness.mjs"]
REQUIRED = ["dist/CHARTERING_VERSION", "dist/skipi-chartering.js", "tests/chartering_harness.mjs"]


class SeafarerCharteringModuleBumpRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_a_bump_of_the_pin_and_the_script_routes_to_the_task(self):
        self.assertEqual(MODULE.resolve_task(self.config, REQUIRED)["task"], TASK)
        self.assertEqual(MODULE.resolve_task(self.config, FILES)["task"], TASK)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_the_pin_the_script_and_the_harness_move_together(self):
        for i in range(len(REQUIRED)):
            diff = REQUIRED[:i] + REQUIRED[i + 1:]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_six_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_a_page_change_alone_is_not_a_bump(self):
        self.assertNotEqual(MODULE.resolve_task(self.config, ["dist/index.html", "tests/bundled_plugin_isolation_harness.mjs"])["task"], TASK)

    def test_native_code_or_a_foreign_file_is_not_a_bump(self):
        for extra in ("src-tauri/src/commands/chartering.rs", "src-tauri/src/lib.rs", "src-tauri/Cargo.toml",
                      "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml", "dist/chartering-map.js"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_the_full_chartering_change_still_goes_its_own_route(self):
        full = ["dist/CHARTERING_VERSION", "dist/index.html", "dist/skipi-chartering.js", "src-tauri/src/commands/chartering.rs",
                "tests/chartering_harness.mjs"]
        self.assertEqual(MODULE.resolve_task(self.config, full)["task"], "chartering-031")

    def test_default_task_is_not_widened(self):
        for path in ("dist/CHARTERING_VERSION", "dist/skipi-chartering.js", "dist/skipi-chartering.css"):
            self.assertFalse(self.allowed("plugin-host", path), path)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
