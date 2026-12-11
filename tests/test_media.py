import unittest

from tests.helpers import build, build_cached, read
from tests.test_project_page import section


class Media(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.r = build_cached("media")

    def test_builds(self):
        self.assertEqual(self.r.code, 0, self.r.log)

    def test_curated_screenshot_wins(self):
        sec = section(read(self.r.public, "projects/shot"), "Screenshot")
        self.assertRegex(sec, r'<img[^>]+class="shot"')

    def test_listing_image_alphabetical_first_image(self):
        # b.png and notes.md return 500, so a passing build proves a.webp was the one fetched
        sec = section(read(self.r.public, "projects/lister"), "Screenshot")
        self.assertRegex(sec, r'<img[^>]+class="shot"')

    def test_gif_and_jpeg_listing_images(self):
        # b.png returns 500, so passing proves the .gif / .jpeg file was the one fetched
        for slug in ("gif", "jpeg"):
            sec = section(read(self.r.public, "projects/" + slug), "Screenshot")
            self.assertRegex(sec, r'<img[^>]+class="shot"')

    def test_cpp_language_builds(self):
        self.assertNotIn(">Screenshot<", read(self.r.public, "projects/cpp"))

    def test_code_example_not_on_project_page(self):
        self.assertNotIn(">Screenshot<", read(self.r.public, "projects/coder"))

    def test_bare_has_no_media(self):
        self.assertNotIn(">Screenshot<", read(self.r.public, "projects/bare"))


class MediaErr(unittest.TestCase):
    def test_failed_listing_download_fails_build(self):
        r = build("mediaerr")
        self.assertNotEqual(r.code, 0)
        self.assertIn("github: Broken:", r.log)


class MediaBadImage(unittest.TestCase):
    def test_non_image_listing_file_fails_build(self):
        r = build("mediabadimg")
        self.assertNotEqual(r.code, 0)
        self.assertIn('github: Badimg: listing file "x.png" is not an image', r.log)
