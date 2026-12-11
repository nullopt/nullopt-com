# RuneScape 3 panel switcher: design

Date: 2026-12-11 · Status: approved 2026-12-11 · Size: small change
Builds on: [2026-12-10-nullopt-site-design.md](2026-12-10-nullopt-site-design.md) §6.1 item 3 (the RuneScape 3 plugins panel).

## Intent

Visitors should be able to browse all of the owner's RuneScape 3 plugins inside the home page's plugin panel, not only the first one. Clicking a plugin row makes it the featured plugin: its picture replaces the one on the left, and its section expands while the previous one collapses into a row. It should keep working without any manual setup when the owner adds a new plugin or adds an image to a repo.

## Goals, non-goals, anti-goals

- **Goals:** a picture (or code example) for every plugin that has one, picked automatically; click to switch; keyboard and phone friendly; plugin pages use the same picture.
- **Non-goals:** auto-cycling or slideshow timers; swipe gestures; fetching images from mod.io.
- **Anti-goals:** a broken or empty picture area; a panel that does nothing without JavaScript; a featured block that loses its link to the plugin page.

## Approaches

1. **All plugins rendered into the page at build time, a small script switches between them.** *Picked.* Instant switching, no requests, and without JavaScript the panel falls back to today's layout.
2. CSS-only switching with hidden radio inputs. Rejected: fragile, awkward for keyboard and screen readers, and it can't fall back to links.
3. Separate page per plugin selection. Rejected: a full page load for a panel change.

## Design

### Media resolution (per RuneScape 3 project), first match wins

1. `screenshot` in `data/projects.yaml` (an asset in this repo).
2. The first image file (`.png`, `.jpg`, `.jpeg`, `.webp`, `.gif`, alphabetical) in the repo's `listing/` folder, via the GitHub contents API (`GET /repos/nullopt/<repo>/contents/listing`) and its `download_url` on `raw.githubusercontent.com`. A 404 on the folder means no listing image (not an error). A failed download of a listed image fails the build, like other fetch errors.
3. A code example: the first `<pre>` in the GitHub-rendered README inside a `div.highlight-source-<lang>` whose `<lang>` matches the repo's primary language (lowercased, e.g. `lua`); if none matches, no code example. For MenuKit this skips the `plugin.json` JSON block and takes the Lua example.
4. None: the plugin has no media.

The result is a new project-dict key `media`: `dict "kind" ("image"|"code"|"") "image" <processed resource or nil> "code" <HTML string or "">`. Images are processed as today (`Fit "1200x1200 webp"`). The `screenshot` field keeps working as before. Project pages show the resolved image (kinds 1–2) in their Screenshot section; code examples are not repeated there (the README is already on the page).

### Panel markup and behaviour

- Initial featured plugin: the first RuneScape 3 project with media; if none has media, the first project and the panel renders text-only (`rs-solo`, as today).
- Every RuneScape 3 project is rendered as an item with its media and its details. The active item's media fills the left column; its details render as today's featured block (audience, name linked to its page, summary, mod.io button if released). Other items render as today's compact rows (slot, name, summary, audience · status).
- **With JavaScript:** rows are `<button>` elements (`aria-controls`, `aria-expanded`). Clicking or pressing Enter/Space on a row activates it: media swaps (opacity fade, ~150 ms, none under `prefers-reduced-motion`), its details expand, the previous item collapses to a row. The name inside the expanded block stays a link to the plugin page. Media area keeps a fixed height so the layout doesn't jump; images `object-fit: cover`, code panels scroll if long.
- **Without JavaScript:** identical to the current panel — featured block plus rows that link to the plugin pages.
- **Phone (< 720 px):** media on top, items below, same behaviour.
- Code panel style: the existing code-well tokens (`--well`, JetBrains Mono 13 px), padded 24 px, filling the media column.

### Constraints

Visual tokens and rules from the main design §6.3 apply unchanged (teal only on the mod.io button, released slots, selected shelf project and focus rings; type sizes 13/15/17/32; 4 px grid). `raw.githubusercontent.com` is added to the security URL allow-list (production and test overlay).

## Left to the builder

Exact markup structure and class names; how media for inactive items is kept in the DOM (hidden attribute vs CSS); the fixture data for tests.

## Calls Claude made

- Alphabetical first image in `listing/`, so the owner controls which shows by naming (`01-…`).
- Code example only from a block in the repo's own language; otherwise no code fallback.
- Code examples aren't added to project pages.
