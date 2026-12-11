import re
import unittest

from tests.helpers import build, read


class MetaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = build("basic")

    def test_build_ok(self):
        self.assertEqual(self.r.code, 0, self.r.log)
        self.assertNotIn("WARN", self.r.log)

    def test_titles(self):
        pub = self.r.public
        self.assertIn("<title>nullopt</title>", read(pub, ""))
        self.assertIn("<title>Plug-Live \u00b7 nullopt</title>", read(pub, "projects/plug-live"))
        self.assertIn("<title>Plug-Live v1.0.0 \u00b7 nullopt</title>", read(pub, "projects/plug-live/releases/v1.0.0"))
        self.assertIn("<title>Why I built tooly \u00b7 nullopt</title>", read(pub, "notes/tooly-story"))
        for path, t in [("projects", "Projects"), ("notes", "Notes"), ("about", "About")]:
            self.assertIn("<title>%s \u00b7 nullopt</title>" % t, read(pub, path))

    def test_descriptions(self):
        pub = self.r.public
        self.assertIn('<meta name="description" content="A live plugin for testing">', read(pub, "projects/plug-live"))
        self.assertIn('<meta name="description" content="RuneScape 3 plugins and other tools by nullopt">', read(pub, "about"))
        self.assertIn('content="Releases and write-ups, newest first"', read(pub, ""))
        self.assertIn('<meta name="description" content="First public release.">', read(pub, "projects/plug-live/releases/v1.0.0"))

    def test_open_graph(self):
        live = read(self.r.public, "projects/plug-live")
        self.assertIn('<meta property="og:title" content="Plug-Live \u00b7 nullopt">', live)
        self.assertIn('<meta property="og:type" content="website">', live)
        self.assertIn('<meta property="og:url" content="https://nullopt.com/projects/plug-live/">', live)
        self.assertRegex(live, r'<meta property="og:image" content="https://nullopt\.com/[^"]+\.webp">')
        self.assertIn('content="summary_large_image"', live)
        tooly = read(self.r.public, "projects/tooly")
        self.assertNotIn("og:image", tooly)
        self.assertIn('name="twitter:card" content="summary"', tooly)

    def test_icon_and_rss_link(self):
        html = read(self.r.public, "")
        self.assertIn('<link rel="icon" href="/favicon.svg" type="image/svg+xml">', html)
        self.assertIn('<link rel="alternate" type="application/rss+xml" title="nullopt" href="/index.xml">', html)
        self.assertIn("<svg", read(self.r.public, "favicon.svg"))
        self.assertIn('lang="en"', html)

    def test_404(self):
        html = read(self.r.public, "404.html")
        self.assertIn("Page not found", html)
        self.assertIn('href="/"', html)
        self.assertIn('class="shelf"', html)

    def test_about_wrapped(self):
        html = read(self.r.public, "about")
        self.assertIn('<main class="main">', html)
        self.assertIn('class="prose"', html)
        self.assertNotIn('class="shelf"', html)

    def test_body_modifier(self):
        self.assertRegex(read(self.r.public, "projects/tooly"), r'<div class="body body-page">')
        self.assertRegex(read(self.r.public, "projects/plug-live/releases/v1.0.0"), r'<div class="body body-page">')
        self.assertNotIn("body-page", read(self.r.public, "").split("<footer")[0])

    def test_no_taxonomy_output(self):
        self.assertFalse((self.r.public / "categories").exists())
        self.assertFalse((self.r.public / "tags").exists())

    def test_readme_css(self):
        css = next((self.r.public / "css").glob("main.min.*.css")).read_text()
        self.assertIn(".readme .anchor{display:none}", css)
        self.assertIn("overflow-x:auto", css)


if __name__ == "__main__":
    unittest.main()
