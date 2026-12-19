import unittest

from dataclasses import replace
from subprocess import CompletedProcess
from unittest.mock import patch

from verify import AFTER, check, decide, demo, proposal_demo


class PostCheckTests(unittest.TestCase):
    def test_exact_post_check(self):
        self.assertEqual(demo()["exact post-check"], "accept")

    def test_missing_post_check(self):
        self.assertEqual(demo()["omitted"], "hold: missing post-check")

    def test_receipt_from_earlier_run(self):
        self.assertEqual(demo()["earlier run"], "hold: wrong run")

    def test_receipt_for_different_artifact(self):
        self.assertEqual(demo()["different artifact"], "hold: wrong artifact")

    def test_unhealthy_receipt_even_if_binding_matches(self):
        self.assertEqual(demo()["unhealthy despite matching evidence"], "hold: unhealthy")

    def test_both_proposals_exit_zero_but_evidence_controls_acceptance(self):
        self.assertEqual(proposal_demo(omit_required_check=False), (0, "accept"))
        self.assertEqual(proposal_demo(omit_required_check=True), (0, "hold: missing required post-check"))

    def test_empty_check_collection_holds(self):
        receipt = replace(check("current", AFTER), results=())
        self.assertEqual(decide("current", AFTER, receipt), "hold: missing required post-check")

    def test_duplicate_check_cannot_replace_missing_check(self):
        receipt = replace(check("current", AFTER), results=(("valid-json", True), ("valid-json", True)))
        self.assertEqual(decide("current", AFTER, receipt), "hold: duplicate post-check")

    def test_unexpected_check_cannot_replace_missing_check(self):
        receipt = replace(check("current", AFTER), results=(("valid-json", True), ("lint", True)))
        self.assertEqual(decide("current", AFTER, receipt), "hold: unexpected post-check")

    def test_nonzero_proposal_never_gets_checked(self):
        result = CompletedProcess(args=[], returncode=2, stdout=AFTER, stderr=b"")
        with patch("verify.subprocess.run", return_value=result), patch("verify.check") as checker:
            self.assertEqual(proposal_demo(omit_required_check=False), (2, "hold: proposal process failed"))
            checker.assert_not_called()
