# nullopt.com: design

Date: 2026-12-10 · Status: approved 2026-12-10
Mockup: [`2026-12-10-nullopt-site-mockup.html`](2026-12-10-nullopt-site-mockup.html), a clickable prototype of the chosen look. Open it in a browser and click a shelf project to see a project page. Its controls are already set to the chosen settings. The "Other tools" projects in it are made up.

## 1. Intent

A public site at **nullopt.com** listing the projects the owner (GitHub user `nullopt`) is building. It reads almost like a blog: newest activity first. It is mainly for **people who want to use the tools**, and secondly for people judging the work (employers, collaborators).

The owner's current main focus is **RuneScape 3 plugins** (Lua, built on the official RuneScape 3 Client API, distributed through mod.io). These get a prominent place on the home page.

Success: someone arriving from a link can tell within seconds what a project does and how to install it. The site stays current without the owner editing it every time they ship a release.

## 2. Goals, non-goals, anti-goals

**Goals**
- Project information is pulled automatically from GitHub: description, README, latest release and release notes.
- The owner can write optional posts in Markdown in this repo and link each one to a project.
- A highlighted RuneScape 3 plugins section on the home page.
- A new release appears on the site within about 24 hours, with no manual step.
- Works well on a phone.

**Non-goals (for now)**
- Comments, search, analytics, a newsletter, a CMS.
- A light/dark switch. The site is dark only (graphite).
- Instant updates on release. A later option is a `repository_dispatch` trigger from each project repo.
- Pulling data from mod.io's API. mod.io is linked to, not queried.

**Anti-goals** (these would make it a failure even if it technically works)
- Blank or half-rendered project pages because a GitHub fetch quietly returned nothing.
- Install instructions buried below the story.
- Anything from private repos appearing on the site.
- Presenting someone else's project as the owner's own. Forks are not featured (prettyui is left out).

## 3. Constraints

- **Generator:** Hugo, extended edition, pinned to a current version (v0.166.0 or later; see §6 pitfalls). One binary, no Node/npm.
- **Hosting:** GitHub Pages, deployed by GitHub Actions (`actions/deploy-pages`). Custom domain `nullopt.com`.
- **DNS:** Cloudflare.
- **`baseURL`:** `https://nullopt.com/`.
- Only public repos of the `nullopt` account.

## 4. Approaches considered

1. **Hugo, fetching from GitHub at build time.** *Picked.* Content adapters create pages from the GitHub API at build time. No extra scripts, fast builds, a single binary, and people the owner talks to use Hugo. Trade-off: Go template syntax is quirky to customise.
2. **Astro, fetching at build time.** The original recommendation. It would work just as well, but has no advantage over Hugo here and adds a Node toolchain.
3. **No build step; the browser fetches from GitHub live.** Rejected. The unauthenticated API allows 60 requests per hour per visitor, and search engines index README content poorly. Both work against people finding the tools.

## 5. What the owner decided

| Topic | Decision |
|---|---|
| Audience | Tool users first, evaluators second |
| Project page order | What it does → install → quick usage → docs/release links → updates → the story (why built, what was hard) |
| Content | Auto-pulled from GitHub, plus optional hand-written Markdown posts tagged to a project |
| Generator | Hugo |
| Hosting | GitHub Pages + Actions, custom domain nullopt.com |
| DNS | Cloudflare |
| Release latency | Within ~24 h is fine |
| Look | Option **H, "feed and shelf"**: a dark changelog feed beside a fixed projects shelf |
| Look settings | graphite background · teal accent · Inter headings · feed items as lines (not cards) · shelf on the **left** · comfortable spacing |
| Highlight | RuneScape 3 plugins get their own panel near the top of the home page |
| Plugin releases | Each time a plugin ships to mod.io, the owner also publishes a **GitHub Release** (tag + notes). That release drives the feed, version and "Updates" for plugins, the same as for any tool. |
| Launch | Launch as soon as the site works, **even with an empty feed**. The feed shows a calm empty state until the first release or post. |
| prettyui | **Left out.** It's a fork of someone else's project. Only repos the owner created are featured. |

## 6. The design

### 6.1 Pages

**Home** (`/`)
1. Header: logo mark `ø`, the name "nullopt", and nav links: Projects, Notes, About, GitHub ↗, RSS.
2. Intro: a one-line headline and a sub-line. *Wording is the owner's (§9).*
3. **RuneScape 3 plugins panel**: one raised panel. On the left, flush to the panel's edge, is the featured plugin's real in-game **screenshot**: the one rich, colourful thing on the page. On the right are a short heading line, the featured plugin (audience, name, 1–2 sentence description, and a **"Get it on mod.io"** button if released), then the other plugins as compact rows (status slot, name, description, audience · status). The featured plugin is the first plugin in `projects.yaml` that has a `screenshot`. Status is "On mod.io" or a stage label ("Design stage", "1.0 not released yet"). Everything links to the project page.
4. Body, in two columns:
   - **Shelf** (left, 260 px, sticky): every featured project in two groups, "RuneScape 3" first, then "Other tools". Each entry shows name, version (or "mod.io" for released plugins), a one-liner, language, and when it was last updated.
   - **Feed** (right): a single timeline, newest first, with filter tabs All / Releases / Notes. A release entry shows date, project, version badge, a one-paragraph summary, an install command with a Copy button (when the project has one), and links to the release notes, the docs and the project page. A note entry shows date, title, an excerpt, reading time and the project link.
5. Footer: name, GitHub, RSS, "Built with Hugo".

**Project page** (`/projects/<slug>/`), in this order:
1. Breadcrumb, name, one-liner, a facts row (version, language, licence, last updated, GitHub link).
2. **Install.** For a plugin released on mod.io: a "Subscribe on mod.io" button. For a library: the snippet to add it (e.g. MenuKit's `plugin.json` line). For a tool: the install command(s) with Copy. Unreleased: plain text saying it isn't released yet, and its stage.
3. **Quick start / how it works**: a short code example or a numbered list of steps. Plugins with a `screenshot` show it after this section.
4. Docs links: README, full docs, changelog, issues.
5. **Updates**: this project's releases and notes, from the same feed.
6. **The story**: the owner's hand-written post(s) linked to this project, if any.
7. The README itself, rendered, below or behind a "Full README" heading. *Placement is the builder's call.*

**Notes** (`/notes/`): all hand-written posts, newest first. Each post page shows its linked project.
**Empty states.** At launch there are no releases or posts. The feed then shows one quiet line in the place of the list (e.g. "No releases or notes yet. New plugin releases show up here."), and the filter tabs are hidden. A project with no updates shows "No updates yet". The plugin panel and shelf work without any releases: a plugin with no `modio` link shows its `status`. *The wording is Claude's call; the owner can change it.*
**Release posts** (`/projects/<slug>/releases/<tag>/`): one page per GitHub release, with its notes rendered.
**About** (`/about/`): a hand-written page. *Content is the owner's.*
**RSS**: one feed for the home timeline (releases + notes). Hugo's built-in RSS is enough.

### 6.2 Phone layout

Below about 720 px wide, everything is one column: header → intro → RuneScape 3 band (cards stacked) → shelf as a **horizontal swipeable row** of project cards → feed. The mockup's "Phone" control shows this.

### 6.3 Visual system (from the mockup, after a design-polish pass)

Direction: *exact, nocturnal, a little playful*, like the game client at night next to a release log. The chrome stays quiet. The one rich element is the plugin screenshot.

- **Neutrals (graphite):** page `#141519`, raised surface `#1b1c22`, raised step `#23242b`, code wells `#0f1013`. Hairlines are text colour at 8% (`rgba(231,231,234,.08)`), stronger ones at 14%. Text: primary `#e7e7ea`, secondary `#a9aab3`, muted `#80818b`.
- **Accent: teal `#2dd4bf`, used rarely:** the mod.io button (dark text `#062420` on it), the filled status slot of released plugins, and the selected project in the shelf. Versions, dates and meta are muted grey, never teal. No gradients, glows or coloured borders.
- **Signature, the action-bar slot:** a 10 px rounded square marks plugin status. Filled teal means released (on mod.io); an outline means in progress. The logo is the same shape: `ø` inside an outlined rounded square. Use it only for status and the logo.
- **Type:** Inter for headings and body, JetBrains Mono for versions, commands and code. Four sizes: 13 (meta), 15 (body), 17 (item titles), 32 (page titles; 28 on phones). Weights 400 and 500, with 600 only for the wordmark. Tabular figures. Sentence case. No trailing periods on labels or one-line sublines. **Self-host both fonts** (no Google Fonts request). *Claude's call, for privacy and speed.*
- **Spacing:** a 4 px grid. Page edges 32 (20 on phones), panel padding 24, feed rows 16 vertical. Every shelf entry has the same three lines: name + version or slot, one-liner (or audience), then language · updated (or Lua · status).
- **Radii:** controls and code wells 8, cards 12, panels 16.
- **Feed items are "lines":** no card background, separated by hairlines. Install commands sit in a dark well with a `$` prompt and a Copy button.
- **Motion:** colour transitions only (150 ms, one ease-out curve). No looping or entrance animation.
- **Accessibility:** visible teal focus rings, 32–44 px targets, `prefers-reduced-motion` respected, WCAG AA contrast, real alt text on screenshots.

### 6.4 Content model

**`data/projects.yaml`** is the single list of what's featured. The owner edits it to add or remove projects. Fields per project:

| Field | Required | Meaning |
|---|---|---|
| `repo` | yes | GitHub repo name under `nullopt` |
| `slug` | no | URL slug; defaults to the lowercased repo name |
| `name` | no | Display name; defaults to the repo name |
| `group` | yes | `runescape` or `tools`; decides the band and the shelf group |
| `audience` | runescape only | `players` or `developers` |
| `summary` | no | One-liner; defaults to the GitHub description. Needed where the repo has none (several RS3 repos have none today). |
| `modio` | no | mod.io page URL. If present, the project counts as released and shows the mod.io button. |
| `install` | no | Install command(s) or snippet, shown with Copy |
| `quickstart` | no | Short code block or a list of steps |
| `status` | no | Stage label shown while unreleased, e.g. "Design stage" |
| `order` | no | Manual order within the band; otherwise most recently updated first |
| `screenshot` | no | Path to an image in this repo (`assets/screenshots/…`). The first RuneScape 3 plugin with one leads the panel, and its project page shows it. *Claude's call; the builder check flagged that players need to see the plugin.* |

The order of curated fields over README content is Claude's call: **curated fields win, and the README is the fallback**. READMEs vary too much to extract install steps reliably.

**Hand-written posts** live in `content/notes/<slug>.md`, with front matter `title`, `date`, `project` (a slug from `projects.yaml`, optional) and `summary` (optional, otherwise the first paragraph). A post with `story: true` also appears in the project page's story section.

**Pulled from GitHub at build time**, for each repo in `projects.yaml`:
- repo metadata: description, primary language, licence, `pushed_at`, homepage, topics;
- README, rendered;
- releases (not drafts or pre-releases, unless the builder sees a reason): tag, name, date, body.

"Last updated" uses the newest of: latest release date, latest repo push. *Claude's call.*

### 6.5 Build and data fetching

- Content adapters (`content/projects/_content.gotmpl`) read `data/projects.yaml`, call the GitHub REST API with `resources.GetRemote` (header `Authorization: Bearer $GITHUB_TOKEN`), and `.AddPage` the project pages and release posts.
- Local builds work without a token (60 requests per hour is enough for a handful of repos). In CI the Actions `GITHUB_TOKEN` is passed in through an environment variable allowed by Hugo's `security.funcs.getenv`.
- The README is fetched as rendered HTML (`Accept: application/vnd.github.html+json`) or as Markdown rendered by Hugo. *The builder picks.* Either way, **relative links and images in READMEs must be rewritten** to absolute GitHub / `raw.githubusercontent.com` URLs, or they break.
- **Pitfall: `GetRemote` returns nil on 404, not an error.** Every fetch must be checked. Rules:
  - The repo itself missing or private, or any fetch error other than a 404: **fail the build** with a message naming the repo. Pages keeps the last good deployment live, so a failed build never breaks the site.
  - No releases, or no README: not an error. Render the page without that section; the project shows its `status`, or "Not released yet".
- **Pitfall:** `transform.Unmarshal` inside partials called from content adapters changed around v0.166.0. Pin the version in the workflow and check the release notes.
- Set a short `GetRemote` cache `maxAge` in config so local rebuilds don't hammer the API but CI always gets fresh data.

### 6.6 Deployment

- Workflow `.github/workflows/deploy.yml` triggers: push to the default branch, a daily schedule (cron), and `workflow_dispatch` (a manual "Run workflow" button).
- Steps: checkout → install the pinned Hugo extended → `hugo --minify` with `GITHUB_TOKEN` → upload the Pages artifact → deploy.
- Repo: **this repo (`nullopt-com`)**, pushed to GitHub as a public repo. It doesn't exist on GitHub yet. *Claude's call; creating it is confirmed with the owner at that step.* Pages source: "GitHub Actions". The old `nullopt.github.io` repo (a 2020-era portfolio, legacy Pages build) is left untouched.
- **Custom domain:** set `nullopt.com` in repo Settings → Pages (a `CNAME` file is ignored with Actions publishing). Turn on "Enforce HTTPS" once the certificate is issued.
- **Cloudflare DNS:**
  - Apex `nullopt.com`: A records to `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`; AAAA to `2606:50c0:8000::153`, `…8001::153`, `…8002::153`, `…8003::153`.
  - `www`: CNAME to `nullopt.github.io`.
  - Set records to **DNS only (grey cloud)** at least until GitHub issues its certificate. The Cloudflare proxy can block certificate issuance and cause redirect loops. Turning the proxy on later (SSL mode "Full") is optional.
  - Verify the domain for the `nullopt` account (Settings → Pages → verified domains) to prevent domain takeover.
- These Settings and DNS steps are done by the owner, or by Claude with the owner's confirmation at each step.

### 6.7 Initial RuneScape 3 content (from the READMEs, 2026-12-10)

| Repo | Audience | State today |
|---|---|---|
| `Dance-Dance-Rotation` | players | Plugin exists; no GitHub release; not yet on mod.io |
| `Noticeboard` | players | Design stage, nothing to install |
| `menukit` | developers | 1.0.0 not released yet; will be on mod.io |

The other featured projects ("Other tools") are chosen by the owner later. The design doesn't depend on the list.

## 7. Left to the builder

- Hugo project layout, template and partial structure, and the theme being written from scratch (no third-party theme).
- Whether the README comes as rendered HTML or Markdown (§6.5).
- Where the full README sits on the project page.
- Reading-time calculation, date formats, and the RSS item format.
- How the feed's filter tabs work. A small inline script is fine; CSS-only is fine. Without JavaScript the feed must still show everything.
- The exact cron time.

## 8. Calls Claude made (owner to check)

- Self-hosted fonts instead of Google Fonts.
- Curated `projects.yaml` fields win over README content.
- A failed fetch fails the build, while a missing release or README doesn't.
- The site lives in this repo; the old `nullopt.github.io` site is left alone.
- Cloudflare records start as DNS only.
- "Last updated" = newest of latest release and latest push.
- A curated `screenshot` field, stored in this repo, not scraped from READMEs.
- The polish pass in §6.3: teal used rarely, the action-bar slot as the status marker, four type sizes, the screenshot-led plugin panel.
- The empty-feed wording.

## 9. Still to come from the owner (none blocks the build)

1. **Intro wording**: the headline and sub-line on the home page. Until then the mockup's "RuneScape 3 plugins, and the other things I build" / "Releases and write-ups, newest first" stand in.
2. **About page** content. A one-line placeholder until then.
3. **Which "Other tools" repos** to feature. The initial `projects.yaml` lists the three RuneScape 3 plugins only.
4. **One-liners** (`summary`) for the plugin repos, since none has a GitHub description. Drafts taken from the READMEs (as in the mockup) are used until the owner edits them.
