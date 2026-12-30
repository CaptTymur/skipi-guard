"""Seafarer route `chartering-port-set-040`: a chartering account keeps its ports in Port DB, no «Ports» tile of the module.

Owner 29.11.2026 (case 328, tasks/040): «нам нужно оставить только один модуль портов (наш) но забрать из модуля
портов который мы позаимствовали из шипнекста полезную структуру данных»; «следующее можно тоже самое сделать с
портами».

The change is page-only: the chartering block of a port lives in dist/index.html, dist/port-db.js takes two
optional deps to show it, and a new harness checks it. Deliberately narrow:
  * exactly six named files, no wildcard; no Rust, no manifest, no version, nothing generated;
  * dist/port-db.js and the new harness always move together (require_all_of);
  * not a release task, no exact set; no existing route — and not the default task `plugin-host` — is widened.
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
LOADER = SourceFileLoader("guard_chartering_port_set", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "chartering-port-set-040"
LATER = ("jobs-open-354", "messaging-proof-46", "port-reviews-feed-505", "notifications-536", "experience-roles-516", "chartering-module-bump", "academy-mobile-066", "chartering-map-565", "salary-survey-7", "add-several-213", "profile-sections-099", "document-links-100", "seafarer-profile-module-101", "cv-import-104", "no-safe-cv-104", "vessel-module-bump", "crewing-ui-106", "cards-733", "recognize-pages-575", "remove-demo-311", "chartering-map-module-782", "cv-layouts-882", "projects-916", "contract-review-970", "information-sync-973", "third-party-name-979", "settings-profile-1006", "register-address-403", "ios-min-version-637", "support-report-943", "release-guarded-main-61",)  # 30.11.2026, oracle in tests/test_seafarer_jobs_open_route.py
CORE = ["dist/port-db.js", "tests/chartering_port_set_harness.mjs"]
OPTIONAL = ["dist/index.html", "tests/chartering_harness.mjs", "tests/chartering_vessel_set_harness.mjs", "tests/role_modules_harness.mjs"]


class SeafarerCharteringPortSetRouteTests(unittest.TestCase):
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

    def test_file_set_is_exactly_the_six_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(CORE + OPTIONAL))
        self.assertEqual(len(CORE + OPTIONAL), 6)
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(CORE + OPTIONAL))
        self.assertEqual(sorted(routing[0]["require_all_of"]), sorted(CORE))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/Cargo.lock", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "presence-manifest.json", "dist/skipi-chartering.js", "dist/CHARTERING_VERSION", "dist/port-db.css", "dist/skipi-ports.js", "dist/vessel-db.js",
                      "src-tauri/src/commands/chartering.rs", "src-tauri/src/commands/jobs.rs", "src-tauri/src/lib.rs",
                      "src-tauri/gen/apple/skipi_iOS/Info.plist", "tests/port_db_harness.mjs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, CORE + OPTIONAL + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for path in CORE:
            self.assertFalse(self.allowed("plugin-host", path), path)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config["release_tasks"])
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_runs_the_default_harnesses_and_the_port_and_chartering_ones(self):
        names = [h["command"] for h in self.config["harness_commands"][TASK]]
        for h in self.config["harness_commands"]["plugin-host"]:
            self.assertIn(h["command"], names)
        for command in ("node tests/chartering_harness.mjs", "node tests/chartering_port_set_harness.mjs", "node tests/chartering_vessel_set_harness.mjs",
                        "node tests/port_db_harness.mjs", "node tests/role_modules_harness.mjs"):
            self.assertIn(command, names)

    def test_appended_last(self):
        self.assertEqual([r["task"] for r in self.config["task_routing"] if r["task"] not in LATER][-1], TASK)
        self.assertEqual([t for t in self.config["allowed_file_patterns"] if t not in LATER][-1], TASK)
        self.assertEqual([t for t in self.config["harness_commands"] if t not in LATER][-1], TASK)


if __name__ == "__main__":
    unittest.main()
