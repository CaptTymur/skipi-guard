"""Seafarer route `port-reviews-feed-505`: Port DB opens on the feed of the latest port reviews.

Owner 04.12.2026 (case 505): «в модуле портов моряк должен видеть ленту из добавленных отзывов». The feed
needs one more native command next to the existing port review commands (`port_reviews.rs`, registered in
`lib.rs`) and the screen `dist/port-db.js` with its harness. The older route `port-db-024` asks for a new
`dist/PORTS_VERSION` (a new release of the port list), which this change does not have. The route is narrow:
  * exactly five files, no wildcard;
  * the screen, the command file and the harness must all move (require_all_of): no code without its test;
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
LOADER = SourceFileLoader("guard_port_reviews_feed", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "port-reviews-feed-505"
REQUIRED = ["dist/port-db.js", "src-tauri/src/commands/port_reviews.rs", "tests/port_db_harness.mjs"]
OPTIONAL = ["dist/port-db.css", "src-tauri/src/lib.rs"]


class SeafarerPortReviewsFeedRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_change_with_the_required_files_routes_to_the_task(self):
        for diff in (REQUIRED, REQUIRED + OPTIONAL, REQUIRED + OPTIONAL[:1]):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_change_without_a_required_file_is_not_routed(self):
        for diff in (OPTIONAL, REQUIRED[:2], REQUIRED[1:], [REQUIRED[0], REQUIRED[2]] + OPTIONAL):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_five_files_without_wildcards(self):
        self.assertEqual(sorted(self.config["allowed_file_patterns"][TASK]), sorted(REQUIRED + OPTIONAL))
        routing = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(routing), 1)
        self.assertEqual(routing[0]["require_all_of"], REQUIRED)
        for pattern in self.config["allowed_file_patterns"][TASK] + routing[0]["when_all_files_in"]:
            self.assertFalse(any(ch in pattern for ch in "*?["), pattern)

    def test_foreign_file_breaks_the_route(self):
        for extra in ("src-tauri/Cargo.toml", "src-tauri/tauri.conf.json", ".github/workflows/skipi-guard.yml",
                      "src-tauri/src/commands/documents.rs", "src-tauri/src/api.rs", "src-tauri/src/db.rs"):
            self.assertNotEqual(MODULE.resolve_task(self.config, REQUIRED + OPTIONAL + [extra])["task"], TASK, extra)
            self.assertFalse(self.allowed(TASK, extra), extra)

    def test_default_task_is_not_widened(self):
        self.assertFalse(self.allowed("plugin-host", "src-tauri/src/commands/port_reviews.rs"))
        self.assertFalse(self.allowed("plugin-host", "dist/port-db.js"))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
