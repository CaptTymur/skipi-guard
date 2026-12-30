"""Seafarer routes `ios-min-version-637` and `support-report-943` (owner 30.12.2026, answer 152b-guard: «Разрешаю оба маршрута»).

Case 637: Apple accepts no build with a minimum iOS below 15 from April 2027. The deployment target stands in three files of
the Apple project (`project.yml`, two build settings of `project.pbxproj`, the platform line of the `Podfile`). Every file under
`src-tauri/gen/**` is release-sensitive, and the only route that knew them — `ios-apple-project-265b` — is the one-shot save of
all 34 files. The new route is its narrow sibling: a release task with an exact set of exactly these three files, so nothing
else release-sensitive rides along (finding Н-1, RISKS №224b).

Cases 943 and 697: the button «I have a problem» sends a report from the app. It needs a native command of its own; a new file
`src-tauri/src/commands/support.rs` fits no existing route. The route is the shape of `academy-mobile-066`: the page, the new
command file, its registration (`mod.rs`, `lib.rs`) and the shared harness — no module file, no manifest, not a release task.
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
LOADER = SourceFileLoader("guard_ios_min_637_support_943", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
IOS, SUPPORT = "ios-min-version-637", "support-report-943"
PODFILE, YML, PBX = "src-tauri/gen/apple/Podfile", "src-tauri/gen/apple/project.yml", "src-tauri/gen/apple/skipi.xcodeproj/project.pbxproj"
APPLE = [PODFILE, YML, PBX]
PAGE, BUNDLED = "dist/index.html", "tests/bundled_plugin_isolation_harness.mjs"
RS, MOD, LIB = "src-tauri/src/commands/support.rs", "src-tauri/src/commands/mod.rs", "src-tauri/src/lib.rs"
SUPPORT_FILES = [PAGE, MOD, RS, LIB, BUNDLED]
SUPPORT_NEEDED = [PAGE, RS, LIB, BUNDLED]


class SeafarerIosMinVersion637RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def test_the_three_files_route_to_the_task_in_any_order(self):
        self.assertEqual(MODULE.resolve_task(self.config, APPLE)["task"], IOS)
        self.assertEqual(MODULE.resolve_task(self.config, list(reversed(APPLE)))["task"], IOS)

    def test_fewer_files_or_a_foreign_file_is_not_this_route(self):
        for missing in APPLE:
            self.assertNotEqual(MODULE.resolve_task(self.config, [f for f in APPLE if f != missing])["task"], IOS, missing)
        for extra in ("src-tauri/gen/apple/skipi_iOS/Info.plist", "src-tauri/gen/apple/ExportOptions-appstore.plist", "src-tauri/tauri.conf.json",
                      "src-tauri/Cargo.toml", "dist/index.html", "src-tauri/gen/android/app/build.gradle.kts", ".github/workflows/skipi-guard.yml"):
            self.assertNotEqual(MODULE.resolve_task(self.config, APPLE + [extra])["task"], IOS, extra)

    def test_release_task_with_an_exact_set_of_exactly_three_files(self):
        self.assertIn(IOS, self.config["release_tasks"])
        self.assertEqual(sorted(self.config["exact_task_file_sets"][IOS]), sorted(APPLE))
        self.assertEqual(sorted(self.config["allowed_file_patterns"][IOS]), sorted(APPLE))
        routing = [r for r in self.config["task_routing"] if r["task"] == IOS]
        self.assertEqual(len(routing), 1)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(APPLE))
        self.assertEqual(sorted(routing[0]["require_all_of"]), sorted(APPLE))
        for pattern in self.config["allowed_file_patterns"][IOS]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_the_exact_set_adds_nothing_release_sensitive(self):
        # a release task without an exact set glues every release-sensitive path onto its patterns; with one — nothing
        effective = MODULE.effective_allowed_patterns(self.config, IOS, [])
        self.assertEqual(sorted(effective), sorted(APPLE))
        for other in ("src-tauri/tauri.conf.json", "src-tauri/Cargo.lock", "src-tauri/gen/apple/skipi_iOS/Info.plist", "latest.json"):
            self.assertFalse(any(MODULE.pattern_matches(other, p) for p in effective), other)

    def test_the_one_shot_route_of_the_whole_project_is_not_widened(self):
        self.assertEqual(len(self.config["exact_task_file_sets"]["ios-apple-project-265b"]), 34)
        self.assertNotEqual(MODULE.resolve_task(self.config, APPLE)["task"], "ios-apple-project-265b")
        self.assertEqual(MODULE.resolve_task(self.config, self.config["exact_task_file_sets"]["ios-apple-project-265b"])["task"], "ios-apple-project-265b")

    def test_the_stack_metadata_harnesses_are_run(self):
        commands = [c["command"] for c in self.config["harness_commands"][IOS]]
        self.assertIn("node tests/stack_build_metadata_harness.mjs", commands)
        self.assertIn("node tests/stack_verification_negative_control_harness.mjs", commands)
        self.assertEqual(len(commands), len(set(commands)))


class SeafarerSupportReport943RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_the_change_routes_to_the_task_with_or_without_mod_rs(self):
        self.assertEqual(MODULE.resolve_task(self.config, SUPPORT_NEEDED)["task"], SUPPORT)
        self.assertEqual(MODULE.resolve_task(self.config, SUPPORT_FILES)["task"], SUPPORT)
        self.assertEqual(MODULE.resolve_task(self.config, list(reversed(SUPPORT_FILES)))["task"], SUPPORT)
        self.assertTrue(all(self.allowed(SUPPORT, f) for f in SUPPORT_FILES))

    def test_without_the_page_the_command_its_registration_or_the_harness_it_is_not_this_route(self):
        for missing in SUPPORT_NEEDED:
            self.assertNotEqual(MODULE.resolve_task(self.config, [f for f in SUPPORT_FILES if f != missing])["task"], SUPPORT, missing)

    def test_file_set_is_exactly_five_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][SUPPORT]), sorted(SUPPORT_FILES))
        routing = [r for r in self.config["task_routing"] if r["task"] == SUPPORT]
        self.assertEqual(len(routing), 1)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(SUPPORT_FILES))
        self.assertEqual(sorted(routing[0]["require_all_of"]), sorted(SUPPORT_NEEDED))
        for pattern in self.config["allowed_file_patterns"][SUPPORT]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/src/commands/notifications.rs", "src-tauri/src/commands/app_login.rs", "src-tauri/src/feedback.rs", "src-tauri/Cargo.toml",
                      "src-tauri/tauri.conf.json", "dist/skipi-vessel.js", "dist/plugin-host-ui.js", "presence-manifest.json", ".github/workflows/skipi-guard.yml",
                      "tests/chartering_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, SUPPORT_FILES + [extra])["task"], SUPPORT, extra)
            self.assertFalse(self.allowed(SUPPORT, extra), extra)

    def test_other_routes_are_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", RS))
        self.assertFalse(self.allowed("notifications-536", RS))
        self.assertFalse(self.allowed("academy-mobile-066", RS))
        self.assertEqual(MODULE.resolve_task(self.config, [PAGE, BUNDLED])["task"], "plugin-host")
        self.assertEqual(MODULE.resolve_task(self.config, [PAGE, "src-tauri/src/commands/academy.rs", BUNDLED])["task"], "academy-mobile-066")

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(SUPPORT, self.config["release_tasks"])
        self.assertNotIn(SUPPORT, self.config["exact_task_file_sets"])

    def test_the_shared_harness_and_the_dead_invoke_check_are_run(self):
        commands = [c["command"] for c in self.config["harness_commands"][SUPPORT]]
        self.assertIn("node " + BUNDLED, commands)
        self.assertIn("node tests/no_dead_tauri_invoke_harness.mjs", commands)
        self.assertEqual(len(commands), len(set(commands)))


if __name__ == "__main__":
    unittest.main()
