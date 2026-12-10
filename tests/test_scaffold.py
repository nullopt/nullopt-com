import unittest

from tests.helpers import build, read


class Scaffold(unittest.TestCase):
    def test_empty_site_builds(self):
        r = build("empty")
        self.assertEqual(r.code, 0, r.log)
        html = read(r.public, "")
        self.assertIn("<title>nullopt</title>", html)
        self.assertIn('lang="en"', html)


if __name__ == "__main__":
    unittest.main()
