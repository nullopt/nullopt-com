import re
import unittest

from tests.helpers import build, read


class HomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = build("basic")
        cls.html = read(cls.r.public, "")

    def test_build_ok(self):
        self.assertEqual(self.r.code, 0, self.r.log)

    def test_intro(self):
        self.assertIn("<h1>RuneScape 3 plugins, and the other things I build</h1>", self.html)
        self.assertIn("Releases and write-ups, newest first", self.html)

    def test_empty_state(self):
        html = read(build("empty").public, "")
        self.assertIn("No releases or notes yet. New plugin releases show up here.", html)
        self.assertNotIn('class="tabs"', html)
        self.assertNotIn('class="rs"', html)

    def test_feed_order_and_kinds(self):
        order = [self.html.index('href="%s"' % s) for s in [
            "/notes/tooly-story/", "/projects/plug-live/releases/v1.0.0/",
            "/projects/tooly/releases/release-1.2/", "/notes/general/",
            "/projects/tooly/releases/v0.9.0/", "/projects/plug-wip/releases/v0.2.0/"]]
        self.assertEqual(order, sorted(order))
        self.assertEqual(self.html.count('data-entry="release"'), 4)

    def test_tabs_hidden_by_default(self):
        self.assertRegex(self.html, r'class="tabs"[^>]*\bhidden\b')
        self.assertIn('data-f="release"', self.html)
        self.assertIn('aria-pressed', self.html)
        self.assertRegex(self.html, r'<script[^>]+src="[^"]*feed[^"]*\.js"[^>]*defer|<script[^>]+defer[^>]+feed')

    def test_rs_panel(self):
        html = self.html
        panel = html[html.index('class="rs"'):html.index('class="body"')]
        self.assertIn("Plug-Live", panel)
        self.assertIn('class="mod"', panel)
        self.assertIn("Plug-Wip", panel)
        self.assertIn("Design stage", panel)
        self.assertIn("<b>RuneScape 3 plugins</b> · my main focus right now, installed from mod.io", panel)
        self.assertRegex(panel, r'<img[^>]+alt="[^"]+')
        self.assertIn('href="/projects/plug-wip/"', panel)

    def test_shelf_groups(self):
        self.assertLess(self.html.index(">RuneScape 3<"), self.html.index(">Other tools<"))

    def test_install_in_feed(self):
        self.assertIn("cargo install tooly", self.html)

    def test_no_install_well_for_developer_project(self):
        i = self.html.index('href="/projects/plug-wip/releases/v0.2.0/"')
        start = self.html.rindex("<article", 0, i)
        item = self.html[start:self.html.index("</article>", i)]
        self.assertNotIn('class="inst"', item)
        self.assertNotIn("requiredDependencies", item)

    def test_tabs_group_labelled(self):
        self.assertIn('role="group" aria-label="Filter updates"', self.html)

    def test_rss(self):
        xml = read(self.r.public, "index.xml")
        self.assertIn("/projects/plug-live/releases/v1.0.0/", xml)
        self.assertIn("/notes/general/", xml)
        self.assertEqual(xml.count("<item>"), 6)
        self.assertIn("<title>tooly release/1.2</title>", xml)

    def test_pages_exist(self):
        self.assertIn("Plug-Live", read(self.r.public, "projects"))
        self.assertTrue((self.r.public / "about/index.html").exists())
        self.assertIn("About page coming soon", read(self.r.public, "about"))

    def test_projects_page_groups_once(self):
        html = read(self.r.public, "projects")
        self.assertIn('<h1 class="ph">Projects</h1>', html)
        main = html[html.index('<main'):html.index('</main>')]
        self.assertIn(">RuneScape 3<", main)
        self.assertIn(">Other tools<", main)
        for name in ["Plug-Live", "Plug-Wip", "tooly"]:
            self.assertEqual(len(re.findall(r'class="proj[ "][^>]*href="/projects/%s/"' % name.lower(), main)), 1)


class NoScreenshotTests(unittest.TestCase):
    def test_panel_without_image(self):
        r = build("unreleased")
        self.assertEqual(r.code, 0, r.log)
        html = read(r.public, "")
        panel = html[html.index('class="rs'):html.index('class="body"')]
        self.assertNotIn("rs-img", panel)
        self.assertIn("rs-solo", panel)


if __name__ == "__main__":
    unittest.main()
