import re
import unittest

from tests.helpers import build, read


def section(html, heading):
    i = html.index(">%s<" % heading)
    return html[i:html.index("</section>", i)]


class NotesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = build("basic")

    def test_build_ok(self):
        self.assertEqual(self.r.code, 0, self.r.log)

    def test_note_page_links_project(self):
        html = read(self.r.public, "notes/tooly-story")
        self.assertIn('href="/projects/tooly/"', html)
        self.assertRegex(html, r"\d+ min read")
        self.assertIn('<h1 class="ph">Why I built tooly</h1>', html)
        self.assertIn('<article class="prose">', html)
        self.assertIn("Notes", html[html.index('class="crumb"'):html.index("</div>", html.index('class="crumb"'))])

    def test_unlinked_note_has_no_project_link(self):
        html = read(self.r.public, "notes/general")
        self.assertNotIn('href="/projects/', html[html.index('class="ph"'):])

    def test_story_on_project_page(self):
        html = read(self.r.public, "projects/tooly")
        self.assertIn(">Why I built it<", html)
        story = section(html, "Why I built it")
        self.assertIn('href="/notes/tooly-story/"', story)
        self.assertIn("Why I built tooly", story)
        self.assertNotIn(">Why I built it<", read(self.r.public, "projects/plug-live"))

    def test_story_between_updates_and_readme(self):
        html = read(self.r.public, "projects/tooly")
        self.assertLess(html.index(">Updates<"), html.index(">Why I built it<"))
        self.assertLess(html.index(">Why I built it<"), html.index('id="readme"'))

    def test_note_in_project_updates(self):
        upd = section(read(self.r.public, "projects/tooly"), "Updates")
        self.assertIn("Why I built tooly", upd)
        self.assertNotIn('<p class="txt"><p>', upd)

    def test_notes_list(self):
        html = read(self.r.public, "notes")
        self.assertIn('<h1 class="ph">Notes</h1>', html)
        self.assertLess(html.index("tooly-story"), html.index("general"))
        self.assertIn('data-entry="note"', html)

    def test_unknown_project_fails(self):
        r = build("badnote")
        self.assertNotEqual(r.code, 0)
        self.assertIn('note "orphan" links to unknown project "nope"', r.log)
