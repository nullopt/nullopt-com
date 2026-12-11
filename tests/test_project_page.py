import re
import unittest

from tests.helpers import build, read


class ProjectPageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = build("basic")

    def test_build_ok(self):
        self.assertEqual(self.r.code, 0, self.r.log)

    def test_section_order(self):
        html = read(self.r.public, "projects/tooly")
        idx = [html.index(h) for h in [">Install<", ">Quick start<", ">Docs<", ">Updates<", 'id="readme"']]
        self.assertEqual(idx, sorted(idx))

    def test_readme_relative_urls(self):
        html = read(self.r.public, "projects/tooly")
        self.assertIn('src="https://raw.githubusercontent.com/nullopt/tooly/HEAD/docs/shot.png"', html)
        self.assertIn('href="https://github.com/nullopt/tooly/blob/HEAD/./CHANGELOG.md"', html)
        self.assertIn('href="#usage"', html)

    def test_install_variants(self):
        self.assertIn('class="mod"', read(self.r.public, "projects/plug-live"))
        tooly = read(self.r.public, "projects/tooly")
        self.assertRegex(tooly, r'class="inst"[\s\S]*?cargo install tooly')
        wip = read(self.r.public, "projects/plug-wip")
        self.assertIn("Not released yet. When there is something to install", wip)

    def test_quickstart_variants(self):
        live = read(self.r.public, "projects/plug-live")
        self.assertIn(">How it works<", live)
        self.assertIn('<ol class="steps">', live)
        tooly = read(self.r.public, "projects/tooly")
        self.assertRegex(tooly, r"<pre><code>[\s\S]*tooly init")

    def test_empty_sections_omitted(self):
        wip = read(self.r.public, "projects/plug-wip")
        self.assertNotIn(">Quick start<", wip)
        self.assertNotIn('id="readme"', wip)
        self.assertIn("No updates yet", wip)
        self.assertIn("Design stage", wip)

    def test_screenshot_and_slot(self):
        live = read(self.r.public, "projects/plug-live")
        self.assertRegex(live, r'<img[^>]+class="shot"[^>]+alt="[^"]+')
        self.assertIn('class="slot live"', live)
        self.assertIn('class="slot"', read(self.r.public, "projects/plug-wip"))

    def test_facts_row(self):
        html = read(self.r.public, "projects/tooly")
        self.assertIn("release/1.2", html)
        self.assertIn('href="https://github.com/nullopt/tooly"', html)
        self.assertNotIn("<span></span>", html)

    def test_shelf(self):
        html = read(self.r.public, "projects/tooly")
        self.assertIn('<div class="grp-l">RuneScape 3</div>', html)
        self.assertIn('<div class="grp-l">Other tools</div>', html)
        self.assertRegex(html, r'class="proj on" href="/projects/tooly/"')
        self.assertRegex(html, r'class="proj" href="/projects/plug-live/"')

    def test_release_page(self):
        html = read(self.r.public, "projects/plug-live/releases/v1.0.0")
        self.assertIn('href="/projects/plug-live/"', html)
        self.assertIn("View on GitHub", html)
        self.assertIn("Feature one", html)

    def test_release_summary_plain(self):
        html = read(self.r.public, "projects/plug-live")
        self.assertIn('<p class="txt">First public release.</p>', html)

    def test_release_summary_github_generated(self):
        html = read(self.r.public, "projects/tooly")
        self.assertIn('<p class="txt">Add X by @u in #3</p>', html)
        self.assertEqual(len(re.findall(r'data-entry="release"', html)), 2)
        # newest first
        self.assertLess(html.index("Bug fixes."), html.index("Add X by @u in #3"))

    def test_single_readme_id(self):
        html = read(self.r.public, "projects/tooly")
        self.assertEqual(html.count('id="readme"'), 1)
