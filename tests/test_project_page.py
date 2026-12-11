import re
import unittest

from tests.helpers import build, read


def facts(html):
    i = html.index('class="facts"')
    return html[i:html.index("</div>", i)]


def section(html, heading):
    i = html.index(">%s<" % heading)
    return html[i:html.index("</section>", i)]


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
        live = read(self.r.public, "projects/plug-live")
        inst = section(live, "Install")
        self.assertIn("Subscribe on mod.io and it appears in the game's plugin list", inst)
        self.assertIn('class="mod" href="https://mod.io/g/runescape/m/plug-live"', inst)
        tooly = section(read(self.r.public, "projects/tooly"), "Install")
        self.assertRegex(tooly, r'class="inst"[\s\S]*?cargo install tooly')
        self.assertRegex(tooly, r"<button type=\"button\" data-copy>")
        wip = section(read(self.r.public, "projects/plug-wip"), "Install")
        self.assertIn("Add it to your plugin", wip)
        self.assertRegex(wip, r"<pre>[^<]*requiredDependencies")
        self.assertNotIn("Not released yet", wip)

    def test_docs_links(self):
        docs = section(read(self.r.public, "projects/tooly"), "Docs")
        for href in ['href="#readme"', 'href="https://tooly.example"',
                     'href="https://github.com/nullopt/tooly/releases"',
                     'href="https://github.com/nullopt/tooly/issues"']:
            self.assertIn(href, docs)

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
        self.assertIn("Plug-Wip <span class=\"ver\">0.2.0</span>", wip)
        self.assertIn("No updates yet", read(build("norel").public, "projects/bare"))
        self.assertIn("Design stage", facts(wip))

    def test_screenshot_and_slot(self):
        live = read(self.r.public, "projects/plug-live")
        self.assertRegex(live, r'<img[^>]+class="shot"[^>]+alt="[^"]+')
        self.assertIn('class="slot live"', facts(live))
        self.assertIn('class="slot"', facts(read(self.r.public, "projects/plug-wip")))

    def test_facts_row(self):
        html = read(self.r.public, "projects/tooly")
        f = facts(html)
        self.assertIn('<span class="mono">release/1.2</span>', f)
        self.assertIn("<span>MIT</span>", f)
        self.assertIn('href="https://github.com/nullopt/tooly"', f)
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


class UnreleasedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = build("unreleased")

    def test_idle_page(self):
        self.assertEqual(self.r.code, 0, self.r.log)
        html = read(self.r.public, "projects/plug-idle")
        self.assertIn("Not released yet. When there is something to install, it shows up here and in the updates below.", html)
        self.assertNotIn('id="readme"', html)
        self.assertNotIn('href="#readme"', html)
        self.assertIn("Design stage", facts(html))
        self.assertNotRegex(facts(html), r"<span>(MIT|[A-Z][\w-]*-\d)")
        self.assertNotIn("<span></span>", facts(html))

    def test_empty_group_label_omitted(self):
        html = read(self.r.public, "projects/plug-idle")
        self.assertIn(">RuneScape 3<", html)
        self.assertNotIn(">Other tools<", html)
        self.assertIn('aria-current="page"', html)

    def test_release_without_url_omits_github_link(self):
        html = read(self.r.public, "projects/plug-idle/releases/v0.1.0")
        self.assertNotIn("View on GitHub", html)
        self.assertNotIn('href=""', html)
        self.assertIn('href="/projects/plug-idle/"', html)
