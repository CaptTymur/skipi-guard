"""Seafarer route `settings-profile-1006` (owner 26.12.2026, case 1006, answer 1006-route: «Да, заводи маршрут и убирай пункт»).

Case 1006: «Remove the item Seafarer profile and the separate form from the settings. The only way in for a seafarer is
Profile.» The form of the settings was pinned by harnesses of three routes at once (`settings-adopt`, `plugin-host`,
`one-account-sync-192`) and by the Jobs harness, so no existing route could carry its removal in one change.
The route is narrow:
  * the page and five harnesses, no wildcard; no module file, no native code, no manifest;
  * the page and the two harnesses that pinned the form hardest must all move (require_all_of);
  * not a release task, no exact set; the default task `plugin-host` and `settings-adopt` are not widened.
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
LOADER = SourceFileLoader("guard_settings_profile_1006", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "settings-profile-1006"
PAGE = "dist/index.html"
SYNC, SETTINGS = "tests/one_account_sync_harness.mjs", "tests/unified_settings_fallback_harness.mjs"
PROFILE_SYNC, BUNDLED, JOBS = "tests/account_profile_sync_harness.mjs", "tests/bundled_plugin_isolation_harness.mjs", "tests/jobs_profile_visibility_harness.mjs"
MUST = [PAGE, SYNC, SETTINGS]
FILES = [PAGE, PROFILE_SYNC, BUNDLED, JOBS, SYNC, SETTINGS]


class SeafarerSettingsProfile1006RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_whole_change_and_its_core_route_to_the_task(self):
        for diff in (FILES, MUST, MUST + [BUNDLED], MUST + [JOBS, PROFILE_SYNC]):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
        self.assertTrue(all(self.allowed(TASK, f) for f in FILES))

    def test_without_any_of_the_three_core_files_it_is_not_this_route(self):
        for missing in MUST:
            diff = [f for f in FILES if f != missing]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, missing)
        for alone in ([PAGE], [PAGE, BUNDLED], [PAGE, SETTINGS], [SYNC], [JOBS]):
            self.assertNotEqual(MODULE.resolve_task(self.config, alone)["task"], TASK, alone)

    def test_file_set_is_exactly_six_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["when_all_files_in"], FILES)
        self.assertEqual(routing[0]["require_all_of"], MUST)
        for pattern in self.config["allowed_file_patterns"][TASK]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("dist/skipi-settings.js", "dist/SETTINGS_VERSION", "dist/plugin-host-ui.js", "src-tauri/Cargo.toml", "src-tauri/src/lib.rs",
                      "src-tauri/src/commands/account_sync.rs", "src-tauri/src/commands/jobs.rs", "presence-manifest.json",
                      ".github/workflows/skipi-guard.yml", "tests/role_modules_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, FILES + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_other_routes_are_not_widened(self):
        for other in (SYNC, JOBS, SETTINGS):
            self.assertFalse(self.allowed("plugin-host", other), other)
        for other in (SYNC, PROFILE_SYNC, JOBS, BUNDLED):
            self.assertFalse(self.allowed("settings-adopt", other), other)
        self.assertEqual(MODULE.resolve_task(self.config, [PAGE, SETTINGS])["task"], "settings-adopt")
        self.assertEqual(MODULE.resolve_task(self.config, [PAGE, BUNDLED])["task"], "plugin-host")

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config["release_tasks"])
        self.assertNotIn(TASK, self.config["exact_task_file_sets"])

    def test_every_harness_of_the_change_is_run(self):
        commands = [c["command"] for c in self.config["harness_commands"][TASK]]
        for harness in (PROFILE_SYNC, BUNDLED, JOBS, SYNC, SETTINGS):
            self.assertIn("node " + harness, commands)
        self.assertEqual(len(commands), len(set(commands)))


if __name__ == "__main__":
    unittest.main()
