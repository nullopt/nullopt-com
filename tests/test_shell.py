import unittest

from tests.helpers import build, read


class Shell(unittest.TestCase):
    def test_shell(self):
        r = build("empty")
        html = read(r.public, "")
        self.assertNotIn("fonts.googleapis.com", html)
        self.assertRegex(html, r'<link[^>]+href="/css/main\.min\.[0-9a-f]{64}\.css"[^>]+integrity=')
        for label, href in [("Projects", "/projects/"), ("Notes", "/notes/"),
                            ("About", "/about/"), ("RSS", "/index.xml")]:
            self.assertRegex(html, rf'<a[^>]+href="{href}"[^>]*>{label}</a>')
        self.assertIn('href="https://github.com/nullopt"', html)
        self.assertIn('class="logo"', html)
        self.assertIn("Built with Hugo", html)

    def test_css_tokens(self):
        css = next((build("empty").public / "css").glob("main.min.*.css")).read_text()
        for token in ["#141519", "#2dd4bf", "#062420", "font-display:swap", "prefers-reduced-motion"]:
            self.assertIn(token, css)
        self.assertNotIn("gradient", css)


if __name__ == "__main__":
    unittest.main()
