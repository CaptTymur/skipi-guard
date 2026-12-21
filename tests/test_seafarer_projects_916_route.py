"""Seafarer route `projects-916`: Skipi Projects in the app (owner 20.12.2026, case 916; answers 131-card and 131-app).

«После одобрения карточку проекта видят в приложении подходящие моряки» — the approved projects the accounts server
addresses to this seafarer (ranks and vessel types the company named) are shown as cards; the app asks through a new
native command file (`projects.rs`, declared in `mod.rs`, registered in `lib.rs`). A Company account is the fourth
account type: the role of the login (`app_login.rs`) knows it, and the app shows the screen «Company works in the
browser» with a button that opens the workspace. The cards and the screen live in `dist/index.html` with their checks
in the bundled harness. Since 21.12.2026 (answer company-shell: «the interface inherits the Skipi family… the difference
is the set of tools») the Company account works in the app itself: it opens its own empty cache (`vault.rs` — no
document frameworks for it) and its two tools stand in the role modules (`tests/role_modules_harness.mjs`).
The route is narrow:
  * exactly eight files, no wildcard;
  * the page, the command file and the harness must all move (require_all_of): no code without its test;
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
LOADER = SourceFileLoader("guard_projects_916", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "projects-916"
REQUIRED = ["dist/index.html", "src-tauri/src/commands/projects.rs", "tests/bundled_plugin_isolation_harness.mjs"]
OPTIONAL = ["src-tauri/src/commands/mod.rs", "src-tauri/src/lib.rs", "src-tauri/src/commands/app_login.rs",
            "src-tauri/src/commands/vault.rs", "tests/role_modules_harness.mjs"]


class SeafarerProjects916RouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_change_with_the_required_files_routes_to_the_task(self):
        for diff in (REQUIRED + OPTIONAL, REQUIRED + OPTIONAL[:1], REQUIRED):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_change_without_a_required_file_is_not_routed(self):
        for diff in (OPTIONAL, REQUIRED[:2], REQUIRED[1:], [REQUIRED[0], REQUIRED[2]] + OPTIONAL):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_eight_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED + OPTIONAL))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "src-tauri/src/commands/documents.rs", "src-tauri/src/api.rs", "src-tauri/src/db.rs",
                      "src-tauri/gen/android/app/src/main/AndroidManifest.xml", "src-tauri/gen/apple/skipi_iOS/Info.plist"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + OPTIONAL + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        for path in ("src-tauri/src/commands/projects.rs", "src-tauri/src/commands/vault.rs", "tests/role_modules_harness.mjs"):
            self.assertFalse(self.allowed("plugin-host", path), path)

    def test_the_company_tools_change_of_21_12_routes_here(self):
        diff = ["dist/index.html", "src-tauri/src/commands/app_login.rs", "src-tauri/src/commands/projects.rs",
                "src-tauri/src/commands/vault.rs", "src-tauri/src/lib.rs", "tests/bundled_plugin_isolation_harness.mjs",
                "tests/role_modules_harness.mjs"]
        self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK)

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
