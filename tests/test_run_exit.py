from __future__ import annotations

import contextlib
import io
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

from arete_evals.cli import main

ROOT = Path(__file__).resolve().parent.parent
STARTER = ROOT / "examples" / "recorded-responses"


class RunExitTests(unittest.TestCase):
    def test_recorded_example_retains_evidence_with_or_without_gate(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            example = root / "case"
            shutil.copytree(STARTER, example)
            args = [
                "run",
                "--suite",
                str(example / "suite.yaml"),
                "--mode",
                "replay",
                "--out",
                str(root / "runs"),
            ]
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(
                    main(args + ["--bundle-id", "pass", "--require-pass"]), 0
                )
            records = example / "recorded.yaml"
            data = yaml.safe_load(records.read_text())
            data["ready"]["candidate"] = data["ready"]["baseline"]
            records.write_text(yaml.safe_dump(data))
            with (
                contextlib.redirect_stdout(io.StringIO()),
                contextlib.redirect_stderr(io.StringIO()),
            ):
                self.assertEqual(main(args + ["--bundle-id", "legacy-fail"]), 0)
                self.assertEqual(
                    main(args + ["--bundle-id", "gated-fail", "--require-pass"]), 1
                )
            for name, verdict in (
                ("pass", "pass"),
                ("legacy-fail", "fail"),
                ("gated-fail", "fail"),
            ):
                bundle = root / "runs" / name
                manifest = json.loads((bundle / "manifest.json").read_text())
                self.assertEqual(manifest["verdict"], verdict)
                self.assertTrue((bundle / "report.md").is_file())

    def test_gate_rejects_warning_invalid_or_missing_verdict(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            bundle = Path(directory)
            args = ["run", "--suite", str(STARTER / "suite.yaml"), "--require-pass"]
            for content in ('{"verdict":"warn"}', '{}', '[]', 'not-json', None):
                with self.subTest(content=content):
                    manifest = bundle / "manifest.json"
                    if content is None:
                        manifest.unlink(missing_ok=True)
                    else:
                        manifest.write_text(content)
                    with (
                        patch("arete_evals.bundles.create_bundle", return_value=bundle),
                        contextlib.redirect_stdout(io.StringIO()),
                        contextlib.redirect_stderr(io.StringIO()),
                    ):
                        self.assertEqual(main(args), 1)
