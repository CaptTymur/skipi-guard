"""Bounded one-account sync route; synthetic Git and stubbed harness effects.

This is policy validation, not proof of native sync behavior. The unchanged
pre-push/verify implementation is exercised without product or external effects.
"""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import os
import subprocess
import tempfile
import unittest
from importlib.machinery import SourceFileLoader
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "bin/skipi-guard"
CONFIG = ROOT / "configs/homes/seafarer.json"
LOADER = SourceFileLoader("guard_one_account_sync", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "one-account-sync-192"
FILES = [
    "dist/index.html",
    "src-tauri/src/commands/account_sync.rs",
    "src-tauri/src/commands/ai.rs",
    "src-tauri/src/commands/app_login.rs",
    "src-tauri/src/commands/account_delete.rs",
    "src-tauri/src/commands/vault.rs",
    "src-tauri/src/commands/profile.rs",
    "src-tauri/src/commands/documents.rs",
    "src-tauri/src/commands/work_history.rs",
    "src-tauri/src/db.rs",
    "src-tauri/src/lib.rs",
    "tests/account_profile_sync_harness.mjs",
    "tests/one_account_sync_harness.mjs",
]
SYNC_HARNESSES = [
    {"name": "seafarer_account_profile_sync", "command": "node tests/account_profile_sync_harness.mjs"},
    {"name": "seafarer_one_account_sync", "command": "node tests/one_account_sync_harness.mjs"},
]
EXTRAS = [
    "src-tauri/Cargo.toml", "src-tauri/tauri.conf.json",
    ".github/workflows/skipi-guard.yml", "src-tauri/src/cv.rs",
    "src-tauri/src/commands/mod.rs", "contracts/test.json",
    "keys/demo.pem", "src-tauri/gen/android/app/build.gradle.kts",
]


def without_sync(config):
    config = copy.deepcopy(config)
    config["task_routing"] = [r for r in config["task_routing"] if r["task"] not in (TASK, "consent193", "jobs-profile-visibility-s2", "seafarer-rank-alias-table", "plugins-unbundle", "role-modules-018", "crew-flow-018b", "crew-pilot-modules-018c", "crew-compliance-018d", "plugin-motion-019", "plugin-capabilities-020", "plugin-reviews-021", "empty-slots-212", "port-db-024", "app-name-skipi", "my-vessel-029", "chartering-031", "store-purchase-035", "chartering-vessel-set-039", "chartering-port-set-040", "jobs-open-354", "messaging-proof-46", "port-reviews-feed-505", "notifications-536", "experience-roles-516", "chartering-module-bump", "academy-mobile-066", "chartering-map-565", "salary-survey-7", "add-several-213", "profile-sections-099", "document-links-100", "seafarer-profile-module-101", "cv-import-104", "no-safe-cv-104", "vessel-module-bump", "crewing-ui-106", "cards-733", "recognize-pages-575", "remove-demo-311", "chartering-map-module-782", "cv-layouts-882", "projects-916", "contract-review-970", "information-sync-973", "third-party-name-979", "settings-profile-1006", "register-address-403", "ios-min-version-637", "support-report-943", "release-guarded-main-61")]
    config["release_tasks"] = [t for t in config["release_tasks"] if t not in ("plugin-motion-019", "plugin-capabilities-020", "app-name-skipi", "store-purchase-035", "release-guarded-main-61", "ios-min-version-637")]  # 25.11.2026: the motion route is a release task (src-tauri/gen/**), oracle in tests/test_seafarer_plugin_motion_route.py
    for section in ("exact_task_file_sets", "allowed_file_patterns", "harness_commands"):
        config[section].pop(TASK, None)
        config[section].pop("consent193", None)
        config[section].pop("jobs-profile-visibility-s2", None)
        config[section].pop("seafarer-rank-alias-table", None)
        config[section].pop("plugins-unbundle", None)
        config[section].pop("role-modules-018", None)
        config[section].pop("crew-flow-018b", None)
        config[section].pop("crew-pilot-modules-018c", None)
        config[section].pop("crew-compliance-018d", None)
        config[section].pop("plugin-motion-019", None)
        config[section].pop("plugin-capabilities-020", None)
        config[section].pop("plugin-reviews-021", None)
        config[section].pop("empty-slots-212", None)
        config[section].pop("port-db-024", None)
        config[section].pop("app-name-skipi", None)
        config[section].pop("my-vessel-029", None)
        config[section].pop("chartering-031", None)
        config[section].pop("store-purchase-035", None)
        config[section].pop("chartering-vessel-set-039", None)
        config[section].pop("chartering-port-set-040", None)
        config[section].pop("jobs-open-354", None)
        config[section].pop("messaging-proof-46", None)
        config[section].pop("port-reviews-feed-505", None)
        config[section].pop("notifications-536", None)
        config[section].pop("experience-roles-516", None)
        config[section].pop("chartering-module-bump", None)
        config[section].pop("academy-mobile-066", None)
        config[section].pop("chartering-map-565", None)
        config[section].pop("salary-survey-7", None)
        config[section].pop("add-several-213", None)
        config[section].pop("profile-sections-099", None)
        config[section].pop("document-links-100", None)
        config[section].pop("seafarer-profile-module-101", None)
        config[section].pop("cv-import-104", None)
        config[section].pop("no-safe-cv-104", None)
        config[section].pop("vessel-module-bump", None)
        config[section].pop("crewing-ui-106", None)
        config[section].pop("cards-733", None)
        config[section].pop("recognize-pages-575", None)
        config[section].pop("remove-demo-311", None)
        config[section].pop("chartering-map-module-782", None)
        config[section].pop("cv-layouts-882", None)
        config[section].pop("projects-916", None)
        config[section].pop("contract-review-970", None)
        config[section].pop("information-sync-973", None)
        config[section].pop("third-party-name-979", None)
        config[section].pop("settings-profile-1006", None)
        config[section].pop("register-address-403", None)
        config[section].pop("ios-min-version-637", None)
        config[section].pop("support-report-943", None)
        config[section].pop("release-guarded-main-61", None)
    return config


class SeafarerOneAccountSyncRouteTests(unittest.TestCase):
    def load_config(self):
        return json.loads(CONFIG.read_text())

    def assert_contract(self, config):
        rules = [r for r in config["task_routing"] if r["task"] == TASK]
        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0], {
            "name": "seafarer one account profile sea service and scans sync (192)",
            "task": TASK, "when_all_files_in": FILES, "require_all_of": FILES,
        })
        self.assertEqual(config["exact_task_file_sets"][TASK], FILES)
        self.assertEqual(config["allowed_file_patterns"][TASK], FILES)
        self.assertEqual(MODULE.resolve_task(config, FILES)["task"], TASK)
        self.assertFalse(MODULE.is_release_task(config, TASK))
        for section in ("protected_paths", "release_sensitive_paths"):
            self.assertEqual(MODULE.classify_paths(FILES, config[section], section), [])
        self.assertEqual(MODULE.effective_allowed_patterns(config, TASK, []), FILES)
        self.assertEqual(MODULE.scope_check_for_task(config, TASK, FILES, FILES)["scope_violations"], [])
        exact = MODULE.exact_file_set_check(config, TASK, FILES)
        self.assertEqual(exact["missing"], [])
        self.assertEqual(exact["unexpected"], [])
        retained = config["harness_commands"]["mobile-189-native"]
        self.assertEqual(len(retained), 10)
        self.assertEqual(MODULE.configured_harnesses(config, TASK), retained + SYNC_HARNESSES)

    def test_exact_route_and_retained_ten_plus_two_harnesses(self):
        self.assert_contract(self.load_config())

    def test_only_new_task_delta_preserves_live_pr60_baseline(self):
        baseline = without_sync(self.load_config())
        # Full parsed config at a6904f6, including PR60's iOS plist route.
        self.assertEqual(hashlib.sha256(json.dumps(baseline, sort_keys=True, separators=(",", ":")).encode()).hexdigest(),
                         "90494abb14bd68b69a829892111d7890a7bf068fd78ab457636e9f0f840bd8c7")
        old_task = MODULE.resolve_task(baseline, FILES)["task"]
        self.assertNotEqual(old_task, TASK)
        self.assertTrue(MODULE.scope_check_for_task(baseline, old_task, FILES,
                            MODULE.effective_allowed_patterns(baseline, old_task, []))["scope_violations"])

    def verify_fixture(self, files, explicit=False):
        scratch = ROOT / "scratchpad/one-account-sync-20260913"
        scratch.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="fixture-", dir=scratch) as tmp:
            repo = Path(tmp)
            env = os.environ.copy()
            env.pop("SKIPI_GUARD_OVERRIDE_TOKEN", None)
            def git(*args):
                subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, env=env)
            git("init", "-q")
            git("config", "user.name", "Sync route fixture")
            git("config", "user.email", "guard@example.invalid")
            (repo / "seed.txt").write_text("seed\n")
            git("add", "seed.txt")
            git("commit", "-qm", "seed")
            for relative in files:
                path = repo / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text("synthetic candidate\n")
            git("add", "-A")
            git("commit", "--allow-empty", "-qm", "candidate")
            result = repo / "result.json"
            command = [str(GUARD), "verify", "--home", "seafarer", "--repo", str(repo),
                       "--base", "HEAD~1", "--head", "HEAD", "--json", str(result)]
            command += ["--task", TASK] if explicit else ["--auto-task"]
            proc = subprocess.run(command, text=True, capture_output=True, env=env)
            return proc.returncode, json.loads(result.read_text())

    def test_real_cli_exact_auto_and_explicit_are_green_without_override(self):
        for explicit in (False, True):
            code, result = self.verify_fixture(FILES, explicit)
            self.assertEqual(code, 0, result)
            self.assertEqual(result["task"], TASK)
            self.assertEqual(result["effective_tasks"], [TASK])
            self.assertEqual(result["errors"], [])
            self.assertFalse(result["override_present"])
            self.assertFalse(result["release_changes"])
            self.assertEqual(result["allowed_file_patterns"], FILES)
            self.assertEqual([{k: t[k] for k in ("name", "command")} for t in result["tests"]],
                             MODULE.configured_harnesses(self.load_config(), TASK))
            self.assertTrue(all(t["status"] == "not_run" for t in result["tests"]))

    def test_real_cli_each_missing_and_empty_auto_and_explicit_are_red(self):
        for absent in FILES + [None]:
            files = [p for p in FILES if p != absent] if absent else []
            for explicit in (False, True):
                with self.subTest(absent=absent, explicit=explicit):
                    code, result = self.verify_fixture(files, explicit)
                    if explicit:
                        self.assertEqual(code, 1, result)
                        self.assertEqual(result["exact_file_set_missing"], [absent] if absent else FILES)
                    elif files:
                        self.assertEqual(code, 1, result)
                        self.assertNotEqual(result["task"], TASK)
                    else:
                        self.assertNotEqual(result["task"], TASK)

    def test_real_cli_each_unrelated_protected_release_extra_is_red(self):
        for extra in EXTRAS:
            for explicit in (False, True):
                with self.subTest(extra=extra, explicit=explicit):
                    code, result = self.verify_fixture(FILES + [extra], explicit)
                    self.assertEqual(code, 1, result)
                    self.assertTrue(result["scope_violations"], result)
                    self.assertFalse(result["override_present"])
                    if explicit:
                        self.assertEqual(result["scope_violations"], [extra])
                        self.assertEqual(result["exact_file_set_unexpected"], [extra])
                    else:
                        self.assertNotEqual(result["task"], TASK)

    def test_every_harness_failure_propagates_with_spawn_stub(self):
        config = self.load_config()
        self.assert_contract(config)
        commands = MODULE.configured_harnesses(config, TASK)
        for fail_index in range(12):
            with self.subTest(fail_index=fail_index):
                returns = [subprocess.CompletedProcess([], int(i == fail_index), "stub", "") for i in range(12)]
                with patch.object(MODULE.subprocess, "run", side_effect=returns) as spawn:
                    results, errors = MODULE.run_harness_commands(ROOT, commands, True)
                self.assertEqual([c.args[0] for c in spawn.call_args_list], [h["command"] for h in commands])
                self.assertEqual(len(errors), 1)
                self.assertEqual(results[fail_index]["status"], "fail")

    def test_contract_detects_route_scope_exact_harness_and_release_mutations(self):
        for mutation in ("remove_rule", "partial_route", "widen_scope", "remove_exact", "widen_exact", "drop_harness", "release"):
            with self.subTest(mutation=mutation):
                config = self.load_config()
                self.assert_contract(config)
                if mutation == "remove_rule":
                    config["task_routing"] = [r for r in config["task_routing"] if r["task"] != TASK]
                elif mutation == "partial_route":
                    next(r for r in config["task_routing"] if r["task"] == TASK)["require_all_of"].pop()
                elif mutation == "widen_scope":
                    config["allowed_file_patterns"][TASK].append("src-tauri/src/**")
                elif mutation == "remove_exact":
                    config["exact_task_file_sets"][TASK] = []
                elif mutation == "widen_exact":
                    config["exact_task_file_sets"][TASK].append(EXTRAS[0])
                elif mutation == "drop_harness":
                    config["harness_commands"][TASK].pop()
                else:
                    config["release_tasks"].append(TASK)
                with self.assertRaises(AssertionError):
                    self.assert_contract(config)


if __name__ == "__main__":
    unittest.main()
