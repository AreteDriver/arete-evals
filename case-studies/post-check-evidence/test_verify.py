import unittest

from verify import demo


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
