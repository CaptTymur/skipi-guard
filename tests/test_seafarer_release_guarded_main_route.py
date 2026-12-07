"""Seafarer route `release-guarded-main-61`: the release workflow alone.

Owner 07.12.2026 (case 61, item 806, option 2): «При выпуске проверять, что метка версии указывает на коммит из
main, для которого успешно прошла обязательная проверка Skipi Guard». The check lives in
`.github/workflows/release.yml`, a release-sensitive path no other route lets through. This route carries that one
file and nothing else: any second file falls back to the ordinary routes and is refused as before.
"""
import json
import unittest
from importlib.machinery import SourceFileLoader
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "bin" / "skipi-guard"
LOADER = SourceFileLoader("guard_release_guarded_main", str(GUARD))
SPEC = importlib.util.spec_from_loader(LOADER.name, LOADER)
MODULE = importlib.util.module_from_spec(SPEC)
LOADER.exec_module(MODULE)
TASK = "release-guarded-main-61"
FILE = ".github/workflows/release.yml"


class ReleaseGuardedMainRouteTests(unittest.TestCase):
    def setUp(self):
        self.config = json.loads((ROOT / "configs" / "homes" / "seafarer.json").read_text(encoding="utf-8"))

    def test_the_release_workflow_alone_routes_here(self):
        self.assertEqual(TASK, MODULE.resolve_task(self.config, [FILE])["task"])

    def test_a_second_file_does_not_ride_along(self):
        for extra in ("dist/index.html", "src-tauri/Cargo.toml", ".github/workflows/skipi-guard.yml", "scripts/deploy.sh"):
            self.assertNotEqual(TASK, MODULE.resolve_task(self.config, [FILE, extra])["task"], extra)

    def test_it_is_a_release_task_limited_to_that_file(self):
        self.assertTrue(MODULE.is_release_task(self.config, TASK))
        self.assertEqual([FILE], self.config["allowed_file_patterns"][TASK])
        rule = [r for r in self.config["task_routing"] if r["task"] == TASK]
        self.assertEqual(1, len(rule))
        self.assertEqual([FILE], rule[0]["when_all_files_in"])
        self.assertEqual([FILE], rule[0]["require_all_of"])

    def test_other_workflows_stay_out(self):
        for other in (".github/workflows/ci.yml", ".github/workflows/deploy.yml", ".github/workflows/release-ios.yml"):
            self.assertNotEqual(TASK, MODULE.resolve_task(self.config, [other])["task"], other)


if __name__ == "__main__":
    unittest.main()
