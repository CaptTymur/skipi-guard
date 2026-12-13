"""Seafarer route `profile-sections-099`: the sections of the single seafarer profile.

Owner 13.12.2026 (tasks/099, the answer to the proposal: «да, номер 1»). A section saved in the pilot profile —
location, next-of-kin address, summary, header status and avatar, languages, shore jobs, education, and the tonnage,
engine and power of a contract — is written to the vault and reaches the account by the ordinary sync. The screen is
`dist/index.html`; the keys travel in `account_sync.rs`; the form names and limits are in `profile.rs`; the contract
columns are in `work_history.rs` and `db.rs`, with their checks in the Rust tests of the same files.
The route is narrow:
  * exactly six files, no wildcard;
  * the screen, the sync and the profile commands must all move (require_all_of);
  * not a release task, no exact set;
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
LOADER = SourceFileLoader("guard_profile_sections", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "profile-sections-099"
REQUIRED = ["dist/index.html", "src-tauri/src/commands/account_sync.rs", "src-tauri/src/commands/profile.rs"]
OPTIONAL = ["src-tauri/src/commands/work_history.rs", "src-tauri/src/db.rs", "tests/bundled_plugin_isolation_harness.mjs"]


class SeafarerProfileSectionsRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_change_with_the_required_files_routes_to_the_task(self):
        for diff in (REQUIRED + OPTIONAL, REQUIRED + OPTIONAL[:1], REQUIRED):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_change_without_a_required_file_is_not_routed(self):
        for diff in (OPTIONAL, REQUIRED[1:] + OPTIONAL, [REQUIRED[0], REQUIRED[2]] + OPTIONAL):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_six_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED + OPTIONAL))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "src-tauri/src/commands/documents.rs", "src-tauri/src/commands/app_login.rs", "src-tauri/src/api.rs", "src-tauri/src/lib.rs",
                      "src-tauri/gen/android/app/src/main/AndroidManifest.xml", "src-tauri/gen/apple/skipi_iOS/Info.plist"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + OPTIONAL + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", "src-tauri/src/commands/work_history.rs"))
        self.assertFalse(self.allowed("plugin-host", "src-tauri/src/db.rs"))
        self.assertFalse(self.allowed(TASK, "src-tauri/src/commands/documents.rs"))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
