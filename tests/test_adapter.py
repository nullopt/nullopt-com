import unittest

from tests.helpers import build, read


class Adapter(unittest.TestCase):
    def test_project_and_release_urls(self):
        r = build("basic")
        self.assertEqual(r.code, 0, r.log)
        for p in ["projects/plug-live", "projects/plug-wip", "projects/tooly",
                  "projects/plug-live/releases/v1.0.0", "projects/tooly/releases/release-1.2"]:
            self.assertTrue((r.public / p / "index.html").exists(), p)

    def test_drafts_and_prereleases_excluded(self):
        r = build("basic")
        self.assertFalse((r.public / "projects/plug-live/releases/v1.1.0").exists())
        self.assertFalse((r.public / "projects/plug-live/releases/v1.1.0-rc1").exists())

    def test_release_body_rendered(self):
        html = read(build("basic").public, "projects/plug-live/releases/v1.0.0")
        self.assertIn("<h2", html)  # fixture body contains "## Changes"


if __name__ == "__main__":
    unittest.main()
