"""Seafarer route `messaging-proof-46`: messaging requests carry a proof of key ownership.

Owner 03.12.2026 (case 46, answer «1» to «разрешить правку файла переписки»). The server stops
serving threads to anyone who merely knows a user id; the app must sign each messaging request with
the user's key. That code lives in `src-tauri/src/commands/messaging.rs`, which the default task
`plugin-host` does not let through. The route is deliberately narrow:
  * exactly three files, no wildcard (`messaging.rs`, the command list `lib.rs`, the page);
  * the route exists for `messaging.rs`: a change without it is not this task (require_all_of);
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
LOADER = SourceFileLoader("guard_messaging_proof", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "messaging-proof-46"
REQUIRED = ["src-tauri/src/commands/messaging.rs"]
OPTIONAL = ["dist/index.html", "src-tauri/src/lib.rs"]


class SeafarerMessagingProofRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads(CONFIG.read_text())

    def allowed(self, task, path):
        return any(MODULE.pattern_matches(path, p) for p in self.config["allowed_file_patterns"][task])

    def test_change_with_messaging_routes_to_the_task(self):
        for diff in (REQUIRED, REQUIRED + OPTIONAL, REQUIRED + OPTIONAL[:1]):
            self.assertEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)
            self.assertTrue(all(self.allowed(TASK, f) for f in diff))

    def test_a_change_without_messaging_is_not_routed(self):
        for diff in (OPTIONAL, OPTIONAL[:1], OPTIONAL[1:]):
            self.assertNotEqual(MODULE.resolve_task(self.config, diff)["task"], TASK, diff)

    def test_file_set_is_exactly_three_files_without_wildcards(self):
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
        self.assertFalse(self.allowed("plugin-host", "src-tauri/src/commands/messaging.rs"))

    def test_not_a_release_task_and_no_exact_set(self):
        self.assertNotIn(TASK, self.config.get("release_tasks", []))
        self.assertNotIn(TASK, self.config.get("exact_task_file_sets", {}))


if __name__ == "__main__":
    unittest.main()
