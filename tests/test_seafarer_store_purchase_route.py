"""Seafarer route `store-purchase-035`: on an iPhone the paused chartering page sells the workplace through the App Store.

Owner 28.11.2026 (case 314, tasks/035): «само приложение бесплатное, но есть платные функции и оплату можно
проводить через App Store»; «Маршрут разрешаю» — for exactly the nine files of the change.

The change adds the native commands (src-tauri/src/commands/store.rs), the one Swift file StoreKit 2 needs
(src-tauri/gen/apple/Sources/skipi/StoreBridge.swift, registered in main.mm and in the Xcode project), and the
«Subscribe» / «Restore purchases» block of the paused page. Deliberately narrow:
  * exactly nine named files, no wildcard;
  * the commands and the Swift file always move together (require_all_of);
  * three files sit under the release-sensitive `src-tauri/gen/**`, so the task is a release task — the same
    way `plugin-motion-019` carries `MainActivity.kt`; it admits no version, manifest or signing file;
  * no exact set; no existing route — and not the default task `plugin-host` — is widened.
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
LOADER = SourceFileLoader("guard_store_purchase", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "store-purchase-035"
LATER = ("chartering-vessel-set-039", "chartering-port-set-040", "jobs-open-354", "messaging-proof-46", "port-reviews-feed-505", "notifications-536", "experience-roles-516", "chartering-module-bump", "academy-mobile-066", "chartering-map-565", "salary-survey-7", "add-several-213", "profile-sections-099", "document-links-100", "seafarer-profile-module-101", "cv-import-104", "no-safe-cv-104", "vessel-module-bump", "crewing-ui-106", "cards-733", "recognize-pages-575", "remove-demo-311", "chartering-map-module-782", "cv-layouts-882", "projects-916", "contract-review-970", "information-sync-973", "third-party-name-979", "settings-profile-1006", "register-address-403", "ios-min-version-637", "support-report-943", "release-guarded-main-61",)  # 29.11.2026, oracle in tests/test_seafarer_chartering_vessel_set_route.py
CORE = ["src-tauri/gen/apple/Sources/skipi/StoreBridge.swift", "src-tauri/src/commands/store.rs"]
OPTIONAL = ["dist/index.html", "src-tauri/gen/apple/Sources/skipi/main.mm", "src-tauri/gen/apple/skipi.xcodeproj/project.pbxproj",
            "src-tauri/src/commands/mod.rs", "src-tauri/src/lib.rs", "tests/bundled_plugin_isolation_harness.mjs",
            "tests/chartering_harness.mjs"]
GENERATED = [f for f in CORE + OPTIONAL if f.startswith("src-tauri/gen/")]


class SeafarerStorePurchaseRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_full_change_routes_to_the_task(self):
        for diff in (CORE + OPTIONAL, CORE + ["dist/index.html"], CORE):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_missing_core_file_is_not_routed(self):
        for missing in CORE:
            diff = [f for f in CORE + OPTIONAL if f != missing]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, missing)

    def test_file_set_is_exactly_the_nine_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(CORE + OPTIONAL))
        self.assertEqual(len(CORE + OPTIONAL), 9)
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(CORE + OPTIONAL))
        self.assertEqual(sorted(routing[0]["require_all_of"]), sorted(CORE))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/Cargo.lock", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "presence-manifest.json", "src-tauri/gen/apple/skipi_iOS/Info.plist", "src-tauri/gen/apple/project.yml",
                      "src-tauri/gen/apple/ExportOptions-appstore.plist", "src-tauri/gen/apple/skipi_iOS/skipi_iOS.entitlements",
                      "src-tauri/gen/android/app/src/main/java/app/skipi/seafarer/MainActivity.kt", "dist/skipi-chartering.js",
                      "src-tauri/src/commands/chartering.rs", "src-tauri/src/commands/plugin_reviews.rs", "src-tauri/src/db.rs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, CORE + OPTIONAL + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for path in CORE + GENERATED:
            self.assertFalse(self.allowed("plugin-host", path), path)

    def test_release_task_because_of_the_generated_ios_sources_and_no_exact_set(self):
        self.assertEqual(len(GENERATED), 3)
        self.assertEqual(self.config["release_tasks"].count(TASK), 1)
        self.assertEqual([t for t in self.config["release_tasks"] if t not in LATER][-1], TASK)
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_runs_the_default_harnesses_and_the_chartering_one(self):
        names = [h["command"] for h in self.config["harness_commands"][TASK]]
        for h in self.config["harness_commands"]["plugin-host"]:
            self.assertIn(h["command"], names)
        self.assertIn("node tests/chartering_harness.mjs", names)

    def test_appended_last(self):
        self.assertEqual([r["task"] for r in self.config["task_routing"] if r["task"] not in LATER][-1], TASK)
        self.assertEqual([t for t in self.config["allowed_file_patterns"] if t not in LATER][-1], TASK)
        self.assertEqual([t for t in self.config["harness_commands"] if t not in LATER][-1], TASK)


if __name__ == "__main__":
    unittest.main()
