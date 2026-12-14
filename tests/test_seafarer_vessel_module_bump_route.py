"""Seafarer route `vessel-module-bump`: a new pinned build of @skipi/vessel, alone or with its wiring in the page.

Owner 14.12.2026 (tasks/105, notes on the phone photos): the pill next to the vessel name says «I am active crew member»
instead of «Checked in» — a change that lives wholly in the module (`skipi-vessel` 0.2.1). The only existing My Vessel
route requires the native file `src-tauri/src/commands/vessel_space.rs` to move. This route carries a bump alone:
  * exactly six files, no wildcard: the pin, the module's script and styles, the page that wires it, and the two
    harnesses that check them;
  * the pin, the script and the My Vessel harness must move together: no bump without its check;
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
LOADER = SourceFileLoader("guard_vessel_module_bump", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "vessel-module-bump"
FILES = ["dist/VESSEL_VERSION", "dist/index.html", "dist/skipi-vessel.css", "dist/skipi-vessel.js",
         "tests/bundled_plugin_isolation_harness.mjs", "tests/my_vessel_harness.mjs"]
REQUIRED = ["dist/VESSEL_VERSION", "dist/skipi-vessel.js", "tests/my_vessel_harness.mjs"]


class SeafarerVesselModuleBumpRouteTests(unittest.TestCase):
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
        for extra in ("src-tauri/src/commands/vessel_space.rs", "src-tauri/src/lib.rs", "src-tauri/Cargo.toml",
                      "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml", "dist/skipi-chartering.js"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_the_full_my_vessel_change_still_goes_its_own_route(self):
        full = ["dist/VESSEL_VERSION", "dist/index.html", "dist/skipi-vessel.js", "src-tauri/src/commands/vessel_space.rs",
                "tests/my_vessel_harness.mjs"]
        self.assertEqual(MODULE.resolve_task(self.config, full)["task"], "my-vessel-029")

    def test_default_task_is_not_widened(self):
        for path in ("dist/VESSEL_VERSION", "dist/skipi-vessel.js", "dist/skipi-vessel.css"):
            self.assertFalse(self.allowed("plugin-host", path), path)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
