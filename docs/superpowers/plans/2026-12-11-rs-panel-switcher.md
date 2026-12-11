# RuneScape 3 Panel Switcher Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Let visitors switch between RuneScape 3 plugins in the home page panel. Each plugin's picture comes from its curated screenshot, its repo's `listing/` folder or a README code example.

**Architecture:** A new `media` key on each RuneScape 3 project dict holds the resolved picture or code example, filled at build time from `projects.yaml`, the GitHub contents API and the rendered README. The panel renders every plugin's media and details into the page. `assets/js/feed.js` gains a few lines that turn the row links into in-place switchers. Without JS the panel is unchanged.

**Tech Stack:** Hugo ≥ 0.166 (local 0.171, CI 0.172), Go templates, vanilla JS, Python stdlib unittest with the fixture GitHub API.

**Spec:** `docs/superpowers/specs/2026-12-11-rs-panel-switcher-design.md` (builds on `docs/superpowers/specs/2026-12-10-nullopt-site-design.md`).

## Global Constraints

- Media resolution order, first match wins: `screenshot` in `projects.yaml` → first image in the repo's `listing/` folder (`.png .jpg .jpeg .webp .gif`, alphabetical by name) → first `<pre>` in a README `div.highlight-source-<lang>` whose `<lang>` = the repo's primary language lowercased → none.
- A 404 on `contents/listing` means no listing image. A failed download of a listed image fails the build with a message naming the repo.
- Only `group: runescape` projects resolve media (no extra API calls for tools).
- Images are processed with `Fit "1200x1200 webp"`. Code examples are inserted as GitHub-rendered HTML, and are not shown on project pages.
- Initial featured plugin: the first RuneScape 3 project with media. If none has media, the first project, and the panel stays `rs-solo` (text only).
- Without JS the panel looks and behaves exactly as it does today: a featured block, with rows that link to plugin pages.
- With JS:
  - Rows switch in place. A row gets `role="button"`, `aria-expanded`, `aria-controls`, and responds to Enter and Space.
  - The name inside the expanded block stays a link to the plugin page.
  - Media fades over 150 ms with `cubic-bezier(.2,.8,.2,1)`, and there is no fade under `prefers-reduced-motion`.
- The media area has a fixed height: 320 px min on desktop, 220 px on phones as today. Images use `object-fit:cover`, and code panels scroll.
- Code panel: `--well` background, JetBrains Mono 13 px, 24 px padding. Visual tokens from the main design §6.3 apply: teal only on the mod.io button, released slots, the selected shelf project and focus rings.
- `^https://raw\.githubusercontent\.com/` is added to `security.http.urls` in `hugo.toml`.
- Commits end with the line `Claude-Session: https://claude.ai/code/session_01SMjLGWaPDEm47CwpYdgXSS`.

## Review Focus

1. A `listing/` folder that contains only non-image files (e.g. `README.md`) → no listing image, falls through to the code example. (Task 1 test.)
2. A README with code blocks only in other languages (e.g. only JSON for a Lua repo) → no code example, plugin shows text only. Not the JSON block. (Task 1 test.)
3. A listing image whose download fails (500) → the build fails naming the repo, not a broken `<img>`. (Task 1 test.)
4. Only one RuneScape 3 plugin, or none with media → no switcher UI, the panel renders as today (`rs-solo` when no media). (Task 2 test.)
5. Phone width → media on top, the switch still works, no horizontal overflow from long code lines. (Task 2 browser check.)

---

### Task 1: Media resolution (data layer and project pages)

**Files:**
- Modify: `layouts/_partials/github/repo.html`, `layouts/_partials/project/data.html`, `layouts/section.html` (Screenshot section), `hugo.toml`, `tests/hugo.test.toml` (if it overrides `urls`), `tests/fixture_server.py`
- Create: `layouts/_partials/project/media.html`; fixtures `tests/fixtures/api/media/…`, `tests/fixtures/sites/media/…`, `tests/fixtures/api/mediaerr/…`, `tests/fixtures/sites/mediaerr/…`
- Test: `tests/test_media.py`

**Interfaces:**
- Consumes: `partial "github/fetch.html" (dict "url" "accept" "repo" "required")` and `partialCached "github/repo.html" repo repo` → `dict "meta" "readme" "releases"`. Both exist.
- Produces:
  - `github/repo.html` gains the key `"listing"`, a slice of `dict "name" string "url" string` for files in `contents/listing` (`[]` on 404). It is fetched only when the caller passes the group: change the call to `partialCached "github/repo.html" (dict "repo" $repo "listing" (eq $group "runescape")) $repo`. Update every call site.
  - `partial "project/media.html" (dict "screenshot" string "repo" string "language" string "readme" string "listing" slice)` → `dict "kind" ("image"|"code"|"") "image" (resource or nil) "code" (string)`.
  - The project dict gains the key `media`, set from `project/media.html` for runescape projects and `dict "kind" ""` otherwise. Keep `screenshot` as is.
  - `tests/fixture_server.py`:
    - New routes: `GET /<scenario>/repos/nullopt/<repo>/contents/listing` → `<repo>/listing.json`, and `GET /<scenario>/raw/<repo>/<file>` → `<repo>/raw/<file>` (content type by extension).
    - In every JSON body, the literal `{{SERVER}}` is replaced with `http://127.0.0.1:<port>/<scenario>`, so `download_url` points at the fixture server.
    - The `<stem>.status` convention applies to raw files too (`raw/<file>.status`).

- [ ] **Step 1: Create the `media` fixture scenario**

`tests/fixtures/sites/media/data/projects.yaml` lists four runescape projects, all `audience: players`, in this order:
- `Shot`: `screenshot: screenshots/shot.png`, plus a `listing/` folder that must be ignored.
- `Lister`: listing has `b.png`, `a.webp` and `notes.md` → picks `a.webp`. Give `raw/b.png` a `raw/b.png.status` of `500` and `raw/notes.md` a `raw/notes.md.status` of `500`, so picking the wrong file fails the build.
- `Coder`: no listing (404). Language `Lua`. The README has a `div.highlight-source-json` block, then a `div.highlight-source-lua` block containing `menukit.For` → picks the Lua block.
- `Bare`: listing has only `README.md`. The README has only a JSON code block → no media.

Use tiny real PNG/WebP files (Pillow) for raw images and the screenshot. `tests/fixtures/sites/mediaerr/`: one runescape project `Broken` whose listing has `x.png` with `raw/x.png.status` = `500`.

- [ ] **Step 2: Write the failing tests** in `tests/test_media.py`

```python
class Media(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.r = build("media")
    def test_builds(self): self.assertEqual(self.r.code, 0, self.r.log)
    def test_curated_screenshot_wins(self):
        sec = section(read(self.r.public, "projects/shot"), ">Screenshot<")
        self.assertRegex(sec, r'<img[^>]+class="shot"')
    def test_listing_image_alphabetical_first_image(self):
        # b.png and notes.md return 500, so a passing build proves a.webp was the one fetched
        self.assertRegex(section(read(self.r.public, "projects/lister"), ">Screenshot<"), r'<img[^>]+class="shot"')
    def test_code_example_not_on_project_page(self):
        self.assertNotIn(">Screenshot<", read(self.r.public, "projects/coder"))
    def test_bare_has_no_media(self):
        self.assertNotIn(">Screenshot<", read(self.r.public, "projects/bare"))
class MediaErr(unittest.TestCase):
    def test_failed_listing_download_fails_build(self):
        r = build("mediaerr"); self.assertNotEqual(r.code, 0); self.assertIn("github: Broken:", r.log)
```

`section()` is the slicing helper already used in `tests/test_project_page.py`; import it or move it into `tests/helpers.py`.

- [ ] **Step 3: Run them to verify they fail**

Run: `python -m unittest tests.test_media -v`
Expected: FAIL (no media scenario output / no Screenshot section for Lister).

- [ ] **Step 4: Implement the fixture server routes, `listing` in `github/repo.html`, `project/media.html`, `media` in `project/data.html`, the Screenshot section using `media` when `media.kind = "image"`, and the security allow-list entry.**

Code-example extraction: use `findRE` with the (RE2) pattern `(?s)<div class="highlight highlight-source-` + `lower language` + `[^"]*"[^>]*>\s*<pre[^>]*>.*?</pre>`, take the first match, then keep only its `<pre…</pre>` part. If the language is `""`, there is no code example.

- [ ] **Step 5: Run the tests to verify they pass, then the full suite**

Run: `python -m unittest tests.test_media -v`, then `python -m unittest discover tests -v`
Expected: all PASS. Existing tests are unchanged except for call-site updates.

- [ ] **Step 6: Commit**

```bash
git add layouts hugo.toml tests
git commit -m "feat: resolve plugin media from screenshot, listing folder or README code"
```

---

### Task 2: Panel switcher (markup, CSS, JS)

**Files:**
- Modify: `layouts/_partials/ui/rs-panel.html`, `assets/css/main.css`, `assets/js/feed.js`
- Test: `tests/test_rs_switcher.py`

**Interfaces:**
- Consumes: the project dict key `media` from Task 1 (`kind`, `image`, `code`).
- Produces this panel markup contract, which the JS relies on:
  - `section.rs[data-rs-switch]` is present only when there are ≥ 2 RuneScape 3 projects and ≥ 1 has media.
  - The media column `div.rs-img` contains one `figure.rs-media[id="rs-media-<slug>"]` per project that has media (`<img>` for an image, `<pre class="rs-code">` for code). Only the active one lacks the `hidden` attribute.
  - The text column contains one `div.feat[id="rs-feat-<slug>"]` per project (hidden unless active), and one `a.rs-row[href="/projects/<slug>/"][data-rs="<slug>"]` per project (the active project's row hidden).
  - When the active project has no media, every figure is hidden and the media column shows its empty `--well` background. A stale picture never stays visible.

- [ ] **Step 1: Write the failing tests** in `tests/test_rs_switcher.py`, against the `media` scenario and the existing `basic` and `empty` scenarios

```python
class Switcher(unittest.TestCase):
    @classmethod
    def setUpClass(cls): cls.html = read(build("media").public, "")
    def panel(self): h = self.html; return h[h.index('class="rs'):h.index('class="body')]
    def test_switch_attribute(self): self.assertIn("data-rs-switch", self.panel())
    def test_media_for_every_project_with_media(self):
        p = self.panel()
        for slug in ["shot", "lister", "coder"]: self.assertIn(f'id="rs-media-{slug}"', p)
        self.assertNotIn('id="rs-media-bare"', p)
    def test_only_first_active(self):
        p = self.panel()
        self.assertRegex(p, r'<figure class="rs-media[^"]*" id="rs-media-shot"(?![^>]*hidden)')
        self.assertRegex(p, r'id="rs-media-lister"[^>]*hidden')
        self.assertRegex(p, r'id="rs-feat-coder"[^>]*hidden')
    def test_code_panel(self): self.assertRegex(self.panel(), r'id="rs-media-coder"[\s\S]*?<pre class="rs-code"[\s\S]*?menukit\.For')
    def test_rows_link_to_pages(self):
        for slug in ["lister", "coder", "bare"]: self.assertRegex(self.panel(), rf'<a class="rs-row" href="/projects/{slug}/" data-rs="{slug}"')
class SwitcherFallbacks(unittest.TestCase):
    def test_no_switch_when_no_media(self):
        p = read(build("unreleased").public, "")
        self.assertNotIn("data-rs-switch", p); self.assertIn("rs-solo", p)
    def test_basic_still_has_featured_link(self):
        self.assertIn('href="/projects/plug-live/"', read(build("basic").public, ""))
```

Existing `tests/test_home.py` panel tests must keep passing. Adjust only selectors that change because the featured block now carries an `id`.

- [ ] **Step 2: Run them to verify they fail**

Run: `python -m unittest tests.test_rs_switcher -v`
Expected: FAIL.

- [ ] **Step 3: Implement the markup in `rs-panel.html`, the CSS (`.rs-media`, `.rs-code`, fade, fixed media height, phone rules, `prefers-reduced-motion`), and the JS in `feed.js`.**

The JS goes inside the existing IIFE and only acts when `section.rs[data-rs-switch]` exists. For each `a.rs-row[data-rs]` it sets `role="button"`, `aria-controls="rs-feat-<slug>"` and `aria-expanded="false"`. On click or Enter/Space it calls `preventDefault`, then:
1. unhides `#rs-media-<slug>` (if it exists) and hides the other figures;
2. unhides `#rs-feat-<slug>` and hides the other feats;
3. hides the clicked row, and unhides the previously active project's row;
4. moves focus to the new feat's name link.

The fade is CSS-driven (opacity transition on a class added one frame after unhiding).

- [ ] **Step 4: Run the tests to verify they pass, then the full suite**

Run: `python -m unittest tests.test_rs_switcher tests.test_home -v`, then `python -m unittest discover tests -v`
Expected: all PASS.

- [ ] **Step 5: Browser check (controller)**

Build `media` and the live site, serve them, and check at 1280 px and 390 px:
- click each row: the media swaps, the details expand, and the previous item becomes a row;
- Tab, Enter and Space work;
- the name link still navigates;
- there is no layout jump;
- long code lines scroll inside the panel;
- the console shows no errors.

On the live build: Noticeboard shows `listing/banner.png`, and MenuKit shows its Lua example.

- [ ] **Step 6: Commit**

```bash
git add layouts assets tests
git commit -m "feat: switch between RuneScape 3 plugins in the home panel"
```
