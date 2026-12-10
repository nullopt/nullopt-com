# nullopt.com Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and deploy nullopt.com: a Hugo site that pulls project data from GitHub at build time and shows a RuneScape 3 plugins panel, a release/notes feed and a projects shelf in the approved "H" look.

**Architecture:** Hugo content adapters read `data/projects.yaml`, fetch each repo's metadata, README (rendered HTML) and releases from the GitHub REST API via `resources.GetRemote`, and add project and release pages. Hand-written notes are ordinary Markdown pages. Templates are written from scratch in the visual system of the mockup. Tests are Python stdlib `unittest`: they build the site against a local fixture API server and assert on the output HTML.

**Tech Stack:** Hugo extended ≥ v0.166.0 (CI pinned to v0.172.0), Go templates using the v0.146+ template layout (`layouts/_partials`, `home.html`, `page.html`, `section.html`), Python 3 stdlib (tests only), GitHub Actions + GitHub Pages, Cloudflare DNS.

**Spec:** `docs/superpowers/specs/2026-12-10-nullopt-site-design.md`. The visual reference is `docs/superpowers/specs/2026-12-10-nullopt-site-mockup.html` (open it in a browser; its CSS is the source for colours, sizes and layout).

## Global Constraints

- `baseURL = "https://nullopt.com/"`; `module.hugoVersion.min = "0.166.0"`, `extended = true`.
- No Node/npm. No third-party Hugo theme. No request to Google Fonts or any other font host at runtime: Inter and JetBrains Mono are self-hosted woff2.
- Only public, non-fork repos of the `nullopt` account appear. A fork, a private repo, a missing repo or any fetch error other than a 404 on README/releases fails the build with a message naming the repo.
- No releases or no README is not an error.
- Releases: drafts and pre-releases are excluded.
- Colours: page `#141519`, raised `#1b1c22`, raised step `#23242b`, code wells `#0f1013`, hairline `rgba(231,231,234,.08)`, strong hairline `rgba(231,231,234,.14)`, text `#e7e7ea` / `#a9aab3` / `#80818b`, accent `#2dd4bf` with `#062420` text on it.
- Teal appears only on: the mod.io button, the filled status slot of released plugins, the selected shelf project, focus rings.
- Type: Inter (body and headings), JetBrains Mono (versions, commands, code). Sizes 13 / 15 / 17 / 32 px (32 → 28 on phones). Weights 400 and 500; 600 only for the wordmark. `font-feature-settings: 'tnum' 1`. Sentence case, no trailing periods on labels or one-line sublines.
- Spacing on a 4 px grid: page edges 32 (20 under 720 px), panel padding 24, feed rows 16 vertical. Radii: controls/code 8, cards 12, panels 16. Shelf column 240 px, on the **left**. Feed items are "lines" (hairline-separated, no card background).
- Motion: colour transitions only, 150 ms, `cubic-bezier(.2,.8,.2,1)`; none under `prefers-reduced-motion`.
- Phone breakpoint: 720 px. One column: header → intro → plugin panel (image on top) → shelf as a horizontal scroll-snap row → feed.
- Copy (Claude's drafts, owner may change): headline "RuneScape 3 plugins, and the other things I build"; sub-line "Releases and write-ups, newest first"; panel heading "RuneScape 3 plugins · my main focus right now, installed from mod.io"; empty feed "No releases or notes yet. New plugin releases show up here."; project with no updates "No updates yet"; unreleased install text "Not released yet. When there is something to install, it shows up here and in the updates below."
- Default branch: `main`.

## Review Focus

1. A repo in `projects.yaml` that is mistyped, private or a fork → the build fails naming the repo, never a blank page. (Task 3 tests.)
2. README with relative images and links (`docs/shot.png`, `./CHANGELOG.md`, `#usage`) → images point at `raw.githubusercontent.com/nullopt/<repo>/HEAD/…`, links at `github.com/nullopt/<repo>/blob/HEAD/…`, in-page anchors untouched. (Task 5 test.)
3. Release tags that aren't URL-safe (`release/1.2`, `v1.0.0+build`) → stable, valid release URLs. (Task 4 test.)
4. A project with no install, no quick start, no README, no releases → those sections are omitted or show their empty-state line; no empty headings. (Task 5 test.)
5. A note whose `project:` names a slug not in `projects.yaml` → the build fails naming the note and the slug, instead of a dead link. (Task 6 test.)

---

## File Structure

```
hugo.toml                              site config, params, caches, security
data/projects.yaml                     featured projects (owner edits)
content/_index.md                      home front matter (headline, sub-line)
content/projects/_index.md             /projects/ list page
content/projects/_content.gotmpl       content adapter: project + release pages
content/notes/_index.md                notes section; cascade entry: note
content/about.md                       about page (placeholder text)
assets/css/main.css                    the whole visual system
assets/js/feed.js                      filter tabs + copy buttons (progressive)
assets/screenshots/<slug>.png          curated screenshots
static/fonts/{inter,jetbrains-mono}-latin-wght.woff2, OFL.txt
layouts/baseof.html                    shell: head, header, footer
layouts/home.html                      intro, plugin panel, feed, shelf
layouts/home.rss.xml                   RSS of feed entries
layouts/page.html                      notes, about, release posts (by .Params.entry)
layouts/section.html                   /projects/, /notes/, and project pages (by .Params.layout)
layouts/_partials/github/fetch.html    one GitHub API call with the error rules
layouts/_partials/github/repo.html     repo + readme + releases for one repo
layouts/_partials/project/data.html    merged, normalized project dict
layouts/_partials/project/all.html     all projects, ordered, grouped
layouts/_partials/readme/rewrite.html  relative-URL rewrite for README HTML
layouts/_partials/feed/entries.html    feed entries (releases + notes), newest first
layouts/_partials/ui/*.html            slot, shelf, feed-item, install, rs-panel
tests/fixture_server.py                local fake GitHub API
tests/helpers.py                       build(scenario) and read() helpers
tests/fixtures/api/<scenario>/<repo>/  repo.json, readme.html, releases.json, *.status
tests/fixtures/sites/<scenario>/       data/projects.yaml, content/notes/*.md, assets/…
tests/test_*.py                        one file per task
.github/workflows/deploy.yml           test → build → deploy Pages
```

---

### Task 1: Scaffold, test harness, first build

**Files:**
- Create: `hugo.toml`, `.gitignore`, `content/_index.md`, `layouts/baseof.html`, `layouts/home.html`, `data/projects.yaml` (`[]`), `tests/fixture_server.py`, `tests/helpers.py`, `tests/fixtures/sites/empty/data/projects.yaml` (`[]`), `tests/test_scaffold.py`

**Interfaces:**
- Produces:
  - `tests/fixture_server.py`: `start() -> tuple[str, Callable[[], None]]` returns `("http://127.0.0.1:<port>", stop)`. Serves `GET /<scenario>/repos/nullopt/<repo>` → `tests/fixtures/api/<scenario>/<repo>/repo.json`, `…/<repo>/readme` → `readme.html` (`text/html`), `…/<repo>/releases` → `releases.json`. Query strings ignored. If `<file-stem>.status` exists (e.g. `repo.status` containing `500`), respond with that status and an empty body. Missing file → 404.
  - `tests/helpers.py`: `build(scenario: str, env: dict | None = None) -> BuildResult` where `BuildResult = namedtuple("BuildResult", "code log public")`. It copies `hugo.toml, assets, content, data, layouts, static` into a temp dir, overlays `tests/fixtures/sites/<scenario>/` on top, runs `hugo --source <tmp> --destination <tmp>/public --ignoreCache --cacheDir <tmp>/cache` with `HUGO_PARAMS_GITHUBAPI=<server>/<scenario>` and without `HUGO_GITHUB_TOKEN`. `read(public: Path, url_path: str) -> str` reads `<public>/<url_path>/index.html` (or the file itself if `url_path` has an extension).
  - `hugo.toml` params: `githubAPI = "https://api.github.com"`, `owner = "nullopt"`; `[caches.getresource] maxAge = "10m"`.

- [ ] **Step 1: Rename the branch and install Hugo**

Run: `git branch -m master main` then `winget install Hugo.Hugo.Extended` (ask the owner before installing).
Expected: `hugo version` prints `hugo v0.1xx.x+extended` with xx ≥ 66.

- [ ] **Step 2: Write the failing test** in `tests/test_scaffold.py`

```python
class Scaffold(unittest.TestCase):
    def test_empty_site_builds(self):
        r = build("empty")
        self.assertEqual(r.code, 0, r.log)
        html = read(r.public, "")
        self.assertIn("<title>nullopt</title>", html)
        self.assertIn('lang="en"', html)
```

- [ ] **Step 3: Run it to verify it fails**

Run: `python -m unittest tests.test_scaffold -v`
Expected: FAIL (no `hugo.toml` / no output).

- [ ] **Step 4: Implement the fixture server, helpers, `hugo.toml`, a minimal `baseof.html` + `home.html`**, `.gitignore` (`public/`, `resources/_gen/`, `.hugo_build.lock`, `.superpowers/`, `__pycache__/`). Set `title = "nullopt"`, `languageCode = "en"`, `module.hugoVersion` as in Global Constraints.

- [ ] **Step 5: Run it to verify it passes**

Run: `python -m unittest tests.test_scaffold -v`
Expected: PASS

- [ ] **Step 6: Commit** (include `docs/` so the spec, mockup and plan are versioned)

```bash
git add -A
git commit -m "chore: scaffold Hugo site and test harness"
```

---

### Task 2: Visual shell (fonts, CSS, header, footer)

**Files:**
- Create: `static/fonts/inter-latin-wght.woff2`, `static/fonts/jetbrains-mono-latin-wght.woff2`, `static/fonts/OFL.txt`, `assets/css/main.css`
- Modify: `layouts/baseof.html`
- Test: `tests/test_shell.py`

**Interfaces:**
- Produces: CSS class names later tasks use, all defined in `main.css` from the mockup: `.top .logo .name .nav .intro .rs .rs-img .rs-body .rs-h .feat .who .mod .rs-rows .rs-row .body .main .shelf .lbl .tabs .item .meta .ttl .ver .txt .inst .links .grp-l .proj .foot .crumb .ph .facts .sec .steps .shot .quiet .story .slot .slot.live .empty`. Layout grid areas `shelf main`, shelf 240 px left.

- [ ] **Step 1: Download the fonts** (ask the owner first; both OFL-1.1): `https://cdn.jsdelivr.net/fontsource/fonts/inter:vf@latest/latin-wght-normal.woff2` and `https://cdn.jsdelivr.net/fontsource/fonts/jetbrains-mono:vf@latest/latin-wght-normal.woff2` into `static/fonts/` with the names above. Write `OFL.txt` with the SIL OFL 1.1 text and both copyright lines.

- [ ] **Step 2: Write the failing tests**

```python
def test_shell(self):
    r = build("empty"); html = read(r.public, "")
    self.assertNotIn("fonts.googleapis.com", html)
    self.assertRegex(html, r'<link[^>]+href="/css/main\.min\.[0-9a-f]{64}\.css"[^>]+integrity=')
    for label, href in [("Projects", "/projects/"), ("Notes", "/notes/"), ("About", "/about/"),
                        ("RSS", "/index.xml")]:
        self.assertRegex(html, rf'<a[^>]+href="{href}"[^>]*>{label}</a>')
    self.assertIn('href="https://github.com/nullopt"', html)
    self.assertIn('class="logo"', html)
    self.assertIn("Built with Hugo", html)
def test_css_tokens(self):
    css = next((build("empty").public / "css").glob("main.min.*.css")).read_text()
    for token in ["#141519", "#2dd4bf", "#062420", "font-display:swap", "prefers-reduced-motion"]:
        self.assertIn(token, css)
    self.assertNotIn("gradient", css)
```

- [ ] **Step 3: Run to verify they fail** — `python -m unittest tests.test_shell -v` → FAIL.

- [ ] **Step 4: Implement `main.css`** by porting the mockup's `.s …` rules (drop the prototype controls, the `data-*` theme switches, cards mode and the Google Fonts link). `@font-face` for both fonts with `font-display: swap`, `unicode-range` latin. Pipe through `resources.Minify | resources.Fingerprint` with SRI in `baseof.html`. Header and footer markup as in the mockup; `ø` logo inside the outlined square; GitHub link text `GitHub ↗`. Replace `@container` rules with `@media (max-width:720px)`.

- [ ] **Step 5: Run to verify they pass** — PASS.

- [ ] **Step 6: Commit** — `git commit -m "feat: visual shell, self-hosted fonts"`

---

### Task 3: GitHub data layer with the error rules

**Files:**
- Create: `layouts/_partials/github/fetch.html`, `layouts/_partials/github/repo.html`, `layouts/_partials/project/data.html`, `layouts/_partials/project/all.html`
- Create fixtures: `tests/fixtures/api/{basic,err500,err404,fork,private}/…`, `tests/fixtures/sites/{basic,err500,err404,fork,private}/data/projects.yaml`
- Test: `tests/test_github.py`

**Interfaces:**
- Produces:
  - `partial "github/fetch.html" (dict "url" string "accept" string "repo" string "required" bool)` → the `resources.Resource` or `nil`. Sends `Accept` and, when `getenv "HUGO_GITHUB_TOKEN"` is non-empty, `Authorization: Bearer <token>`. Uses `try`. On `.Err`: `errorf "github: %s: request failed: %s" repo err`. On nil (404) with `required`: `errorf "github: %s: repo not found or private" repo`.
  - `partialCached "github/repo.html" repoName repoName` → `dict "meta" map "readme" string "releases" slice`. `meta` is the repo JSON; `errorf "github: %s: is a fork, forks are not featured"` if `meta.fork`; `errorf "github: %s: is private"` if `meta.private`. `readme` = body of `/readme` with `Accept: application/vnd.github.html+json`, `""` on 404. `releases` = `/releases?per_page=30` JSON minus `draft` and `prerelease`, each `dict "tag" "name" "date" (time) "body" (markdown) "url"`, newest first; `[]` on 404.
  - `partialCached "project/data.html" entry entry.repo` → normalized dict with exactly these keys: `slug name repo group audience summary modio install quickstart status screenshot released version language license updated repoURL homepage readme releases`. Defaults: `slug = lower repo`, `name = repo`, `summary = meta.description`, `released = modio != ""`, `version = (index releases 0).tag | strings.TrimPrefix "v"` or `""`, `updated` = later of latest release date and `meta.pushed_at`, `status` default `"Not released yet"`. `errorf` if `group` not in `runescape|tools`, or `group = runescape` without `audience` in `players|developers`.
  - `partial "project/all.html" .` → slice of project dicts: `runescape` group first, then `tools`; within a group by `order` ascending (entries without `order` after those with it), then `updated` descending.

- [ ] **Step 1: Create fixtures.** `basic`: repos `Plug-Live` (runescape, players, `modio` set, `screenshot: screenshots/plug-live.png`, releases: `v1.0.0` 2026-12-01, a draft `v1.1.0`, a pre-release `v1.1.0-rc1`), `Plug-Wip` (runescape, developers, `status: "Design stage"`, no readme/releases files → 404s), `tooly` (tools, `install: "cargo install tooly"`, `quickstart` a code block, README containing `<img src="docs/shot.png">`, `<a href="./CHANGELOG.md">`, `<a href="#usage">`, release `release/1.2` 2026-11-20). Error scenarios each have one repo: `err500` (`repo.status` = `500`), `err404` (no files), `fork` (`"fork": true`), `private` (`"private": true`). Add a 16×16 PNG at `tests/fixtures/sites/basic/assets/screenshots/plug-live.png`.

- [ ] **Step 2: Write the failing tests**

```python
def test_error_rules(self):
    for scenario, msg in [("err500", "github: Boom: request failed"),
                          ("err404", "github: Ghost: repo not found or private"),
                          ("fork", "github: Forked: is a fork"),
                          ("private", "github: Secret: is private")]:
        r = build(scenario)
        self.assertNotEqual(r.code, 0, scenario)
        self.assertIn(msg, r.log)
def test_missing_readme_and_releases_ok(self):
    self.assertEqual(build("basic").code, 0)
```

The data-shape assertions (drafts excluded, versions, order) are pinned through the rendered pages in Tasks 4, 5 and 7.

- [ ] **Step 3: Run to verify they fail** — the error scenarios currently exit 0 → FAIL.

- [ ] **Step 4: Implement the four partials** to the Interfaces above. Call `project/all.html` from `home.html` (temporarily render the names in a list) so the fetches run during the build.

- [ ] **Step 5: Run to verify they pass** — PASS.

- [ ] **Step 6: Commit** — `git commit -m "feat: GitHub data layer with build-failing error rules"`

---

### Task 4: Content adapter (project and release pages)

**Files:**
- Create: `content/projects/_index.md` (title "Projects"), `content/projects/_content.gotmpl`, `layouts/_partials/project/bySlug.html`
- Modify: `layouts/section.html`, `layouts/page.html` (bare placeholders: title + `.Content`)
- Test: `tests/test_adapter.py`

**Interfaces:**
- Consumes: `project/all.html`, project dict keys (Task 3).
- Produces:
  - Project page: path `<slug>`, `kind: "section"`, title `name`, `params: dict "layout" "project" "project" <slug>` → URL `/projects/<slug>/`.
  - Release page: path `<slug>/releases/<urlize tag>`, `kind: "page"`, title `"<name> <tag>"`, `dates.date = release.date`, `content = dict "mediaType" "text/markdown" "value" release.body`, `params: dict "entry" "release" "project" <slug> "tag" tag "version" (TrimPrefix "v" tag) "summary" (first paragraph of body, plain text, ≤ 240 chars) "url" release.url`.
  - `partial "project/bySlug.html" slug` → the matching dict from `project/all.html`, or `errorf "unknown project %q"`.

- [ ] **Step 1: Write the failing tests**

```python
def test_project_and_release_urls(self):
    r = build("basic")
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
```

- [ ] **Step 2: Run to verify they fail** — FAIL (pages missing).

- [ ] **Step 3: Implement the adapter** to the Interfaces. Release URL slug: `urlize` the tag after replacing `/` with `-` (`release/1.2` → `release-1.2`, `v1.0.0+build` → `v1.0.0build` is acceptable; assert only the two fixture tags).

- [ ] **Step 4: Run to verify they pass** — PASS.

- [ ] **Step 5: Commit** — `git commit -m "feat: content adapter for project and release pages"`

---

### Task 5: Project page and release page templates

**Files:**
- Create: `layouts/_partials/feed/entries.html`, `layouts/_partials/readme/rewrite.html`, `layouts/_partials/ui/slot.html`, `layouts/_partials/ui/install.html`, `layouts/_partials/ui/feed-item.html`, `layouts/_partials/ui/shelf.html`
- Modify: `layouts/section.html` (branch on `.Params.layout = "project"`), `layouts/page.html` (branch on `.Params.entry = "release"`)
- Test: `tests/test_project_page.py`

**Interfaces:**
- Consumes: project dict, `project/bySlug.html`, `feed/entries.html` filtered by project (create here: `partial "feed/entries.html" (dict "project" slug)` → release + note pages, newest first; `""` project = all).
- Produces:
  - `partial "readme/rewrite.html" (dict "html" string "repo" string)` → string. Two `replaceRE`s (RE2, no lookahead): `src="([^"#:][^":]*)"` → `src="https://raw.githubusercontent.com/nullopt/<repo>/HEAD/$1"`; `href="([^"#:][^":]*)"` → `href="https://github.com/nullopt/<repo>/blob/HEAD/$1"`. Leading `./` is fine.
  - `partial "ui/slot.html" bool` → `<span class="slot[ live]" aria-hidden="true"></span>`.
  - `partial "ui/install.html" project` → first match wins: `modio` set → "Subscribe on mod.io and it appears in the game's plugin list" + `a.mod` "Get it on mod.io"; `install` set and `audience = developers` → "Add it to your plugin's `plugin.json`" + `<pre>` snippet; `install` set otherwise → `.inst` well with `$` and Copy; else the unreleased text from Global Constraints. Copy is a `<button type="button" data-copy>` that does nothing without JS.
  - `partial "ui/feed-item.html" page` → one `.item` article (`data-entry="release|note"`), markup as the mockup.
  - `partial "ui/shelf.html" (dict "current" slug)` → the shelf `aside`; current project gets `.proj.on`.

- [ ] **Step 1: Write the failing tests**

```python
def setUpClass(cls): cls.r = build("basic")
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
    self.assertIn("$", read(self.r.public, "projects/tooly"))  # inside .inst
    self.assertIn("cargo install tooly", read(self.r.public, "projects/tooly"))
    wip = read(self.r.public, "projects/plug-wip")
    self.assertIn("Not released yet. When there is something to install", wip)
def test_empty_sections_omitted(self):
    wip = read(self.r.public, "projects/plug-wip")
    self.assertNotIn(">Quick start<", wip); self.assertNotIn('id="readme"', wip)
    self.assertIn("No updates yet", wip)
    self.assertIn("Design stage", wip)
def test_screenshot_and_slot(self):
    live = read(self.r.public, "projects/plug-live")
    self.assertRegex(live, r'<img[^>]+class="shot"[^>]+alt="[^"]+')
    self.assertIn('class="slot live"', live)
    self.assertIn('class="slot"', read(self.r.public, "projects/plug-wip"))
def test_facts_row(self):
    html = read(self.r.public, "projects/tooly")
    self.assertIn("release/1.2", html)  # version = tag with a leading "v" trimmed
    self.assertIn('href="https://github.com/nullopt/tooly"', html)
def test_release_page(self):
    html = read(self.r.public, "projects/plug-live/releases/v1.0.0")
    self.assertIn('href="/projects/plug-live/"', html)
```

- [ ] **Step 2: Run to verify they fail** — FAIL.

- [ ] **Step 3: Implement** the partials and the two templates. Project page order: breadcrumb → `h1.ph` name → summary → facts (slot + status for runescape; version, language, license SPDX id, "Updated <Jan 2, 2006>", GitHub ↗) → Install → Quick start / How it works (omit if no `quickstart`; a YAML list renders as `ol.steps`, a string as `<pre>`) → Screenshot (if `screenshot`; process with `resources.Get` then `.Fit "1200x1200 webp"`) → Docs (README `#readme`, homepage if set, `<repoURL>/releases`, `<repoURL>/issues`) → Updates (feed items or "No updates yet") → story notes (Task 6 fills) → README in `<section id="readme">` (omit if `""`). Shelf in the left column, as on the home page.

- [ ] **Step 4: Run to verify they pass** — PASS.

- [ ] **Step 5: Commit** — `git commit -m "feat: project and release page templates"`

---

### Task 6: Notes

**Files:**
- Create: `content/notes/_index.md` (`title: Notes`, `cascade: {params: {entry: note}}`), fixtures `tests/fixtures/sites/basic/content/notes/{tooly-story.md,general.md}`, `tests/fixtures/sites/badnote/…`
- Modify: `layouts/page.html` (note branch), `layouts/section.html` (`/notes/` list), project page story section
- Test: `tests/test_notes.py`

**Interfaces:**
- Consumes: `project/bySlug.html`, `ui/feed-item.html`, `feed/entries.html`.
- Produces: note pages at `/notes/<slug>/` with `.Params.entry = "note"`, optional `.Params.project`, `.Params.story`. Summary = `.Params.summary` or Hugo's `.Summary` (plain). Reading time `"<n> min read"` from `.ReadingTime` (min 1).

- [ ] **Step 1: Write the failing tests**

```python
def test_note_page_links_project(self):
    html = read(build("basic").public, "notes/tooly-story")
    self.assertIn('href="/projects/tooly/"', html)
    self.assertRegex(html, r"\d+ min read")
def test_story_on_project_page(self):
    html = read(build("basic").public, "projects/tooly")
    self.assertIn(">Why I built it<", html); self.assertIn("tooly-story", html)
def test_notes_list(self):
    html = read(build("basic").public, "notes")
    self.assertLess(html.index("tooly-story"), html.index("general"))  # newer first
def test_unknown_project_fails(self):
    r = build("badnote")
    self.assertNotEqual(r.code, 0)
    self.assertIn('note "orphan" links to unknown project "nope"', r.log)
```

- [ ] **Step 2: Run to verify they fail** — FAIL.

- [ ] **Step 3: Implement.** The unknown-project check runs for every note during the build (e.g. in `page.html`'s note branch): `errorf "note %q links to unknown project %q" .File.ContentBaseName .Params.project`.

- [ ] **Step 4: Run to verify they pass** — PASS.

- [ ] **Step 5: Commit** — `git commit -m "feat: hand-written notes linked to projects"`

---

### Task 7: Home page, projects list, about, RSS, feed script

**Files:**
- Create: `layouts/_partials/ui/rs-panel.html`, `layouts/home.rss.xml`, `assets/js/feed.js`, `content/about.md`
- Modify: `layouts/home.html`, `layouts/section.html` (`/projects/` list), `content/_index.md` (`params.headline`, `params.subline` from Global Constraints)
- Test: `tests/test_home.py`

**Interfaces:**
- Consumes: everything above.
- Produces: `partial "ui/rs-panel.html" projects` — featured = first `runescape` project with a `screenshot`; if none, the panel renders without the image column (text column only, full width). Rows for the other `runescape` projects. No panel at all if there are no `runescape` projects.
- `feed.js` (fingerprinted, `defer`): filter tabs toggle `hidden` on `.item[data-entry]` and set `aria-pressed`; Copy buttons call `navigator.clipboard.writeText` on the sibling `code` text and show "Copied" for 1.2 s. The tabs container is rendered with `hidden` and un-hidden by the script, so without JS there are no dead tabs and all items show.

- [ ] **Step 1: Write the failing tests**

```python
def test_empty_state(self):
    html = read(build("empty").public, "")
    self.assertIn("No releases or notes yet. New plugin releases show up here.", html)
    self.assertNotIn('class="tabs"', html)
    self.assertNotIn('class="rs"', html)
def test_feed_order_and_kinds(self):
    html = read(build("basic").public, "")
    # fixture dates: tooly-story 2026-12-05, Plug-Live v1.0.0 2026-12-01, tooly release/1.2 2026-11-20, general 2026-11-01
    order = [html.index(s) for s in ["tooly-story", "/projects/plug-live/releases/v1.0.0/",
                                      "/projects/tooly/releases/release-1.2/", "/notes/general/"]]
    self.assertEqual(order, sorted(order))
    self.assertEqual(html.count('data-entry="release"'), 2)
def test_rs_panel(self):
    html = read(build("basic").public, "")
    panel = html[html.index('class="rs"'):html.index('class="body"')]
    self.assertIn("Plug-Live", panel); self.assertIn('class="mod"', panel)
    self.assertIn("Plug-Wip", panel); self.assertIn("Design stage", panel)
    self.assertRegex(panel, r'<img[^>]+alt="[^"]+')
def test_shelf_groups(self):
    html = read(build("basic").public, "")
    self.assertLess(html.index(">RuneScape 3<"), html.index(">Other tools<"))
def test_install_in_feed(self):
    self.assertIn("cargo install tooly", read(build("basic").public, ""))
def test_rss(self):
    xml = read(build("basic").public, "index.xml")
    self.assertIn("/projects/plug-live/releases/v1.0.0/", xml)
    self.assertIn("/notes/general/", xml)
def test_pages_exist(self):
    r = build("basic")
    self.assertIn("Plug-Live", read(r.public, "projects"))
    self.assertTrue((r.public / "about/index.html").exists())
```

- [ ] **Step 2: Run to verify they fail** — FAIL.

- [ ] **Step 3: Implement** to the mockup's home layout and the Interfaces. Feed items for releases show the project's `install` (if any) in the `.inst` well; links "Release notes" (release page), "Docs" (project page `#readme` when it has one), "<slug> →" (project page). `/projects/` lists all projects with the same shelf-entry markup, grouped. `about.md`: title "About", one line "About page coming soon".

- [ ] **Step 4: Run to verify they pass** — PASS. Then run the whole suite: `python -m unittest discover tests -v` → all PASS.

- [ ] **Step 5: Check it in a browser against the mockup**

Run: `hugo server --source <tmp copy of the basic fixture site>` (or point `HUGO_PARAMS_GITHUBAPI` at the fixture server and run `hugo server`). Compare `/` and `/projects/plug-live/` with the mockup at 1280 px and 390 px wide: shelf left, phone order (header → intro → panel with image on top → horizontal shelf → feed), teal only in the allowed places, keyboard focus rings visible, tabs filter, Copy works.
Expected: matches the mockup apart from content.

- [ ] **Step 6: Commit** — `git commit -m "feat: home page, projects list, about, RSS"`

---

### Task 8: Real content and a live build

**Files:**
- Modify: `data/projects.yaml`
- Create: `assets/screenshots/dance-dance-rotation.png` (crop of the in-game screenshot from the Dance-Dance-Rotation README: `https://github.com/user-attachments/assets/2cf344d1-bb74-42ee-a5ef-b7f57d25f52e`, crop box `(76,170,1018,981)`, saved as PNG)

**Interfaces:**
- Consumes: the content model (Task 3).

- [ ] **Step 1: Write `data/projects.yaml`**

```yaml
- repo: Dance-Dance-Rotation
  name: Dance Dance Rotation
  group: runescape
  audience: players
  summary: Turns a PvM rotation into a rhythm game on your own action bars. Practise at the War's Retreat dummies and get ranked from AAA to E.
  status: Not on mod.io yet
  screenshot: screenshots/dance-dance-rotation.png
  quickstart:
    - Open the plugin from its ribbon icon and pick a rotation
    - It finds every ability of that rotation on your action bars and lists anything missing
    - Press Start, then use the first ability; squares fall onto your slots
    - Afterwards, Results shows your rank, accuracy and best combo
- repo: Noticeboard
  group: runescape
  audience: players
  summary: Form boss groups. A host pins a notice with requirements, and players see at a glance whether they qualify.
  status: Design stage
- repo: menukit
  name: MenuKit
  group: runescape
  audience: developers
  summary: Shared right-click menus for RuneScape 3 Client API plugins. Add an entry in about 8 lines.
  status: 1.0 not released yet
  install: '"requiredDependencies": { "menukit": "menukit" }'
```

- [ ] **Step 2: Add the screenshot** (crop with Python PIL: `python -P -c ...`).

- [ ] **Step 3: Live build against real GitHub**

Run: `hugo --gc --minify` (unauthenticated; 3 repos ≈ 9 requests), then `python -m unittest discover tests -v`.
Expected: build exit 0; `public/projects/dance-dance-rotation/index.html` contains "Dance Dance Rotation" and the README; all tests PASS.

- [ ] **Step 4: Look at it in a browser** (`hugo server`) at 1280 px and 390 px. Expected: the plugin panel leads with the screenshot; the feed shows the empty-state line.

- [ ] **Step 5: Commit** — `git commit -m "content: RuneScape 3 plugins"`

---

### Task 9: CI/CD and going live

**Files:**
- Create: `.github/workflows/deploy.yml`

**Interfaces:**
- Consumes: the test suite and the site.

- [ ] **Step 1: Write the workflow**

Triggers: `push` to `main`, `schedule: - cron: "17 5 * * *"`, `workflow_dispatch`. `permissions: {contents: read, pages: write, id-token: write}`; `concurrency: {group: pages, cancel-in-progress: false}`. Job `build` on `ubuntu-latest`, `env: HUGO_VERSION: 0.172.0`: `actions/checkout@v5` → install `hugo_extended_${HUGO_VERSION}_linux-amd64.deb` from the GitHub release with `wget` + `sudo dpkg -i` → `actions/setup-python@v6` (3.x) → `python -m unittest discover tests -v` → `actions/configure-pages@v5` → `hugo --gc --minify` with `env: HUGO_GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}, HUGO_ENVIRONMENT: production` → `actions/upload-pages-artifact@v4` (`path: ./public`). Job `deploy` (`needs: build`, `environment: github-pages`) → `actions/deploy-pages@v4`.

- [ ] **Step 2: Validate the YAML**

Run: `python -P -c "import yaml,sys; yaml.safe_load(open('.github/workflows/deploy.yml'))"` (or `actionlint` if installed).
Expected: no error.

- [ ] **Step 3: Commit** — `git commit -m "ci: test, build and deploy to GitHub Pages"`

- [ ] **Step 4: Create the GitHub repo and push** (ask the owner first: this creates a public repo)

Run: `gh repo create nullopt/nullopt-com --public --source . --remote origin --push`
Expected: repo exists, `main` pushed.

- [ ] **Step 5: Turn on Pages with Actions and set the domain** (ask the owner first)

Run: `gh api -X POST repos/nullopt/nullopt-com/pages -f build_type=workflow`, then `gh api -X PUT repos/nullopt/nullopt-com/pages -f cname=nullopt.com`.
Expected: `gh api repos/nullopt/nullopt-com/pages --jq '{build_type,cname}'` → `{"build_type":"workflow","cname":"nullopt.com"}`.

- [ ] **Step 6: Owner does DNS in Cloudflare** (hand them this list)

Apex `nullopt.com` A → `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`; AAAA → `2606:50c0:8000::153`, `2606:50c0:8001::153`, `2606:50c0:8002::153`, `2606:50c0:8003::153`; `www` CNAME → `nullopt.github.io`. All **DNS only** (grey cloud). Then verify the domain under the account's Settings → Pages → Verified domains.

- [ ] **Step 7: Verify it's live**

Run: `gh run watch` on the first deploy run; then `curl -sI https://nullopt.com/` once DNS resolves.
Expected: run succeeds; `HTTP/2 200` from GitHub. Then turn on Enforce HTTPS: `gh api -X PUT repos/nullopt/nullopt-com/pages -F https_enforced=true` (works once the certificate is issued; retry later if it errors).
