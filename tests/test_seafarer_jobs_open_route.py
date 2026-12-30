"""Seafarer route `jobs-open-354`: Jobs is open to everyone — no «ready for offers» switch, nothing to fill in first.

Owner 30.11.2026 (case 354, skipi-ops-v2 tasks/046): «вакансии будут приходить независимо от того поставил эту галочку
или нет. нужно вообще ее убрать»; «эти требования убрать»; «это ненужный барьер, у нас нету юзеров, но мы уже ставим
барьер»; «пускай их отсеивает skipi crewing» — «compliance profiles».

The change is page-only: the switch and its requirements live in dist/index.html; the rule «readiness off → no feed»
is pinned by tests/jobs_profile_visibility_harness.mjs, the static markup of the first-run form by
tests/bundled_plugin_isolation_harness.mjs. Deliberately narrow:
  * exactly three named files, no wildcard; no Rust, no manifest, no version, nothing generated;
  * the page and the Jobs harness always move together (require_all_of);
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
LOADER = SourceFileLoader("guard_jobs_open", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "jobs-open-354"
LATER = ("messaging-proof-46", "port-reviews-feed-505", "notifications-536", "experience-roles-516", "chartering-module-bump", "academy-mobile-066", "chartering-map-565", "salary-survey-7", "add-several-213", "profile-sections-099", "document-links-100", "seafarer-profile-module-101", "cv-import-104", "no-safe-cv-104", "vessel-module-bump", "crewing-ui-106", "cards-733", "recognize-pages-575", "remove-demo-311", "chartering-map-module-782", "cv-layouts-882", "projects-916", "contract-review-970", "information-sync-973", "third-party-name-979", "settings-profile-1006", "register-address-403", "ios-min-version-637", "support-report-943", "release-guarded-main-61",)  # 03.12.2026, oracle in tests/test_seafarer_messaging_proof_route.py
CORE = ["dist/index.html", "tests/jobs_profile_visibility_harness.mjs"]
OPTIONAL = ["tests/bundled_plugin_isolation_harness.mjs"]


class SeafarerJobsOpenRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_full_change_routes_to_the_task(self):
        for diff in (CORE + OPTIONAL, CORE):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_missing_core_file_is_not_routed(self):
        for missing in CORE:
            diff = [f for f in CORE + OPTIONAL if f != missing]
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, missing)

    def test_the_page_alone_stays_on_the_default_task(self):
        self.assertEqual(MODULE.resolve_task(self.config, ["dist/index.html"])["task"], "plugin-host")
        self.assertEqual(MODULE.resolve_task(self.config, ["dist/index.html", "tests/bundled_plugin_isolation_harness.mjs"])["task"], "plugin-host")

    def test_file_set_is_exactly_the_three_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(CORE + OPTIONAL))
        self.assertEqual(len(CORE + OPTIONAL), 3)
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(sorted(routing[0]["when_all_files_in"]), sorted(CORE + OPTIONAL))
        self.assertEqual(sorted(routing[0]["require_all_of"]), sorted(CORE))
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/Cargo.lock", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "presence-manifest.json", "src-tauri/src/commands/jobs.rs", "src-tauri/src/commands/profile.rs", "src-tauri/src/profiles.rs",
                      "src-tauri/src/lib.rs", "src-tauri/gen/apple/skipi_iOS/Info.plist", "tests/role_modules_harness.mjs", "dist/plugin-host-ui.js"):
            self.assertNotEqual(MODULE.resolve_task(self.config, CORE + OPTIONAL + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", "tests/jobs_profile_visibility_harness.mjs"))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config["release_tasks"])
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))

    def test_runs_the_default_harnesses_and_the_jobs_one(self):
        names = [h["command"] for h in self.config["harness_commands"][TASK]]
        for h in self.config["harness_commands"]["plugin-host"]:
            self.assertIn(h["command"], names)
        self.assertIn("node tests/jobs_profile_visibility_harness.mjs", names)

    def test_appended_last(self):
        self.assertEqual([r["task"] for r in self.config["task_routing"] if r["task"] not in LATER][-1], TASK)
        self.assertEqual([t for t in self.config["allowed_file_patterns"] if t not in LATER][-1], TASK)
        self.assertEqual([t for t in self.config["harness_commands"] if t not in LATER][-1], TASK)


if __name__ == "__main__":
    unittest.main()
