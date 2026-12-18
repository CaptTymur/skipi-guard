"""Seafarer route `chartering-map-module-782`: the map module alone.

Owner 16.12.2026 (case 782, step 2, the decisions page for 17.12: «782 · шаг 2 — 1» — a guard route for a change of the
map alone): marks that stand close together become one mark with their number, and on a phone the card of a mark
comes up from the bottom. That lives in `dist/chartering-map.js` and its styles; the older route `chartering-map-565`
demands the page `dist/index.html` to move with the map, which this change does not touch. The route is narrow:
  * exactly four files, no wildcard: the script, the styles, the outline of the world, the harness;
  * the script and its harness must move together (require_all_of);
  * not a release task, no exact set; the page, the Leaflet library and every native file stay outside.

Owner 18.12.2026 (the decisions page, «map-outline — 1: добавь файл контуров в правило карты и выпускай»): the outline of
the world `dist/leaflet/world.geojson` is the map's own data — a finer outline is a change of the map alone, so the file
joins the route. The Leaflet library files do not.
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
LOADER = SourceFileLoader("guard_chartering_map_module_782", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "chartering-map-module-782"
REQUIRED = ["dist/chartering-map.js", "tests/chartering_map_harness.mjs"]
STYLES = "dist/chartering-map.css"
OUTLINE = "dist/leaflet/world.geojson"


class SeafarerCharteringMapModule782RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_script_and_its_harness_route_to_the_task_with_or_without_styles(self):
        for diff in (REQUIRED + [STYLES], REQUIRED, REQUIRED + [OUTLINE], REQUIRED + [STYLES, OUTLINE]):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_part_of_the_change_is_not_routed_here(self):
        for diff in (["dist/chartering-map.js"], ["dist/chartering-map.js", STYLES], [STYLES], ["tests/chartering_map_harness.mjs"], [OUTLINE],
                     ["dist/chartering-map.js", OUTLINE]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_the_older_map_route_keeps_a_change_that_moves_the_page(self):
        diff = REQUIRED + ["dist/index.html"]
        self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], "chartering-map-565")
        self.assertEqual(MODULE.resolve_task(self.config, diff + [STYLES])["task"], "chartering-map-565")

    def test_file_set_is_exactly_four_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED + [STYLES, OUTLINE]))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(REQUIRED + [STYLES, OUTLINE]))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_is_outside_the_route(self):
        for extra in ("dist/index.html", "dist/leaflet/leaflet.js", "dist/leaflet/leaflet.css", "dist/skipi-chartering.js",
                      "src-tauri/src/lib.rs", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "tests/bundled_plugin_isolation_harness.mjs", "tests/role_modules_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + [STYLES, extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_harness_commands_run_the_harness_of_the_map(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        self.assertIn("node tests/chartering_map_harness.mjs", commands)
        self.assertIn("node tests/bundled_plugin_isolation_harness.mjs", commands)


if __name__ == "__main__":
    unittest.main()
