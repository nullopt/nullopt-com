import unittest

from tests.helpers import build


class GitHubData(unittest.TestCase):
    def test_error_rules(self):
        for scenario, msg in [("err500", "github: Boom: request failed"),
                              ("err404", "github: Ghost: repo not found or private"),
                              ("fork", "github: Forked: is a fork"),
                              ("private", "github: Secret: is private")]:
            r = build(scenario)
            self.assertNotEqual(r.code, 0, scenario)
            self.assertIn(msg, r.log)

    def test_missing_readme_and_releases_ok(self):
        r = build("basic")
        self.assertEqual(r.code, 0, r.log)


if __name__ == "__main__":
    unittest.main()
