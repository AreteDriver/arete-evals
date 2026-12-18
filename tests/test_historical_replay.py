"""Exercise the legacy replay as a command, using disposable stored outputs."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = Path("scripts/verify_fix.py")
SUITE = Path("case-studies/benchgoblins-ask/suite-v0.yaml")
RESULT = Path("results/benchgoblins-ask-6ea664d3.json")


class HistoricalReplayTests(unittest.TestCase):
    def run_replay(self, update=lambda _record: None):
        with tempfile.TemporaryDirectory() as work:
            base = Path(work)
            for relative in (SCRIPT, SUITE, RESULT):
                target = base / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / relative, target)
            target = base / RESULT
            record = json.loads(target.read_text(encoding="utf-8"))
            update(record)
            target.write_text(json.dumps(record), encoding="utf-8")
            return subprocess.run(
                [sys.executable, "-B", str(base / SCRIPT)],
                cwd=base,
                capture_output=True,
                text=True,
                timeout=10,
                check=False,
            )

    def test_complete_record_passes(self):
        completed = self.run_replay()
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn(
            "fixed-pattern hits in stored output prefixes: 0/20", completed.stdout
        )

    def test_missing_or_duplicate_results_do_not_claim_success(self):
        mutations = {
            "empty": lambda x: x["results"].clear(),
            "missing": lambda x: x["results"].pop(),
            "duplicate": lambda x: x["results"].__setitem__(1, x["results"][0]),
            "unknown": lambda x: x["results"][0].update(case_name="unexpected"),
            "invalid output": lambda x: x["results"][0].update(output=None),
        }
        for label, update in mutations.items():
            with self.subTest(case=label):
                completed = self.run_replay(update)
                self.assertNotEqual(completed.returncode, 0)
                self.assertIn("Invalid replay:", completed.stderr)
                self.assertNotIn("0/20", completed.stdout)

    def test_original_leak_check_still_fails(self):
        completed = self.run_replay(
            lambda x: x["results"][0].update(
                output='{"decision":"Unable to determine"}'
            )
        )
        self.assertNotEqual(completed.returncode, 0)
        self.assertIn(
            "fixed-pattern hits in stored output prefixes: 1/20", completed.stdout
        )
