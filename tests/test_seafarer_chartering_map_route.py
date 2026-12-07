"""Seafarer route `chartering-map-565`: the «Map» of the old Skipi Broker in the chartering profile.

Owner 05.12.2026 (case 565): «Найди существующий модуль „Карта“ в старом Skipi Broker и перенеси его в профиль
„Фрахтование“. Добавь плитку „Карта“ на главный экран профиля». The module travels as files of its own
(`dist/chartering-map.js`, `dist/chartering-map.css`) with the library it draws with (`dist/leaflet/leaflet.js`,
`dist/leaflet/leaflet.css`) and the outline of the world it shows instead of tiles (`dist/leaflet/world.geojson`);
the tile and the wiring live in `dist/index.html`; the checks are `tests/chartering_map_harness.mjs`, the list of role
modules in `tests/role_modules_harness.mjs` and the list of shipped assets in the bundled harness. The route is narrow:
  * exactly nine files, no wildcard;
  * the module, the page and the module's harness must move (require_all_of): no map without its checks;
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
LOADER = SourceFileLoader("guard_chartering_map", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "chartering-map-565"
FILES = ["dist/chartering-map.css", "dist/chartering-map.js", "dist/index.html", "dist/leaflet/leaflet.css",
         "dist/leaflet/leaflet.js", "dist/leaflet/world.geojson", "tests/bundled_plugin_isolation_harness.mjs",
         "tests/chartering_map_harness.mjs", "tests/role_modules_harness.mjs"]
REQUIRED = ["dist/chartering-map.js", "dist/index.html", "tests/chartering_map_harness.mjs"]


class SeafarerCharteringMapRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_first_delivery_with_all_nine_files_routes_to_the_task(self):
        self.assertEqual(MODULE.resolve_task(self.config, FILES)["task"], TASK)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_a_later_fix_of_the_module_with_its_page_and_harness_routes_too(self):
        self.assertEqual(MODULE.resolve_task(self.config, REQUIRED)["task"], TASK)

    def test_a_change_without_the_module_the_page_or_the_harness_is_not_routed(self):
        for i in range(len(REQUIRED)):
            diff = REQUIRED[:i] + REQUIRED[i + 1:]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_nine_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(FILES))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "src-tauri/src/commands/chartering.rs", "src-tauri/src/lib.rs", "dist/leaflet/images/marker-icon.png",
                      "dist/skipi-chartering.js"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for path in ("dist/chartering-map.js", "dist/leaflet/leaflet.js", "dist/leaflet/world.geojson", "tests/chartering_map_harness.mjs"):
            self.assertFalse(self.allowed("plugin-host", path), path)

    def test_the_modules_own_harness_is_run(self):
        commands = [c["command"] for c in self.config["harness_commands_by_task"][TASK]] if "harness_commands_by_task" in self.config else None
        if commands is None:
            section = next(v for k, v in self.config.items() if isinstance(v, dict) and TASK in v and isinstance(v[TASK], list) and v[TASK] and isinstance(v[TASK][0], dict))
            commands = [c["command"] for c in section[TASK]]
        self.assertIn("node tests/chartering_map_harness.mjs", commands)
        self.assertIn("node tests/role_modules_harness.mjs", commands)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
