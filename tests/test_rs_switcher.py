import re
import unittest

from tests.helpers import build, read


def figure(panel, slug):
    m = re.search(r'<figure[^>]*id="rs-media-%s".*?</figure>' % slug, panel, re.S)
    return m.group(0) if m else None


class Switcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = build("media")
        assert r.code == 0, r.log
        cls.html = read(r.public, "")

    def panel(self):
        h = self.html
        return h[h.index('class="rs'):h.index('class="body')]

    def test_switch_attribute(self):
        self.assertIn("data-rs-switch", self.panel())

    def test_media_for_every_project_with_media(self):
        p = self.panel()
        for slug in ["shot", "lister", "coder", "gif", "jpeg", "cpp"]:
            self.assertIn(f'id="rs-media-{slug}"', p)
        self.assertNotIn('id="rs-media-bare"', p)

    def test_only_first_active(self):
        p = self.panel()
        self.assertRegex(p, r'<figure class="rs-media[^"]*" id="rs-media-shot"(?![^>]*hidden)')
        self.assertRegex(p, r'id="rs-media-lister"[^>]*hidden')
        self.assertRegex(p, r'id="rs-feat-coder"[^>]*hidden')
        self.assertNotRegex(p, r'id="rs-feat-shot"[^>]*hidden')
        self.assertRegex(p, r'data-rs="shot"[^>]*hidden')

    def test_code_panel(self):
        self.assertRegex(self.panel(), r'id="rs-media-coder"[\s\S]*?<div class="rs-code"[\s\S]*?menukit\.For')

    def test_code_picks_language_block(self):
        f = figure(self.panel(), "coder")
        self.assertIn("menukit.For", f)
        self.assertNotIn('{"a": 1}', f)
        self.assertNotIn("{&#34;a&#34;: 1}", f)
        c = figure(self.panel(), "cpp")
        self.assertIn("int main() {}", c)
        self.assertNotIn("a&#34;: 1", c)
        self.assertNotIn('"a": 1', c)

    def test_image_figures(self):
        for slug in ["shot", "lister", "gif", "jpeg"]:
            self.assertIn("<img", figure(self.panel(), slug), slug)

    def test_rows_link_to_pages(self):
        for slug in ["lister", "coder", "bare"]:
            self.assertRegex(self.panel(), rf'<a class="rs-row" href="/projects/{slug}/" data-rs="{slug}"')


class FirstHasNoMedia(unittest.TestCase):
    def test_second_is_featured(self):
        h = read(build("mediaorder").public, "")
        p = h[h.index('class="rs'):h.index('class="body')]
        self.assertIn("data-rs-switch", p)
        self.assertRegex(p, r'id="rs-media-lister"(?![^>]*hidden)')
        self.assertRegex(p, r'id="rs-feat-lister"(?![^>]*hidden)')
        self.assertRegex(p, r'id="rs-feat-bare"[^>]*hidden')
        self.assertRegex(p, r'data-rs="lister"[^>]*hidden')


class SwitcherFallbacks(unittest.TestCase):
    def test_no_switch_when_no_media(self):
        p = read(build("unreleased").public, "")
        self.assertNotIn("data-rs-switch", p)
        self.assertIn("rs-solo", p)

    def test_single_runescape_project_has_no_switch(self):
        p = read(build("unreleased").public, "")
        self.assertEqual(p.count('class="rs-row"'), 0)
        self.assertNotIn("data-rs-switch", p)

    def test_basic_still_has_featured_link(self):
        self.assertIn('href="/projects/plug-live/"', read(build("basic").public, ""))

    def test_empty_has_no_panel(self):
        self.assertNotIn("data-rs-switch", read(build("empty").public, ""))


if __name__ == "__main__":
    unittest.main()
