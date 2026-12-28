# Sketchbook Redesign (Launch 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking. Tick boxes and add short **Executed** notes here as tasks finish.

**Goal:** Launch the hand-drawn look, the four-section home page and five new project pages on elliemcgough.me.

**Architecture:** One migration adds project order, home sections and before/after "highlights". A tested, repeatable loader writes the content through SQLAlchemy, so the same command works on local SQLite and live Postgres. The approved preview's CSS and JS become `sketch.css` and `sketch.js`, loaded after the existing files, with the scattered layout limited to home.

**Tech Stack:** FastAPI, Jinja2, SQLAlchemy 2, Alembic, pytest, plain CSS and JS. No new packages.

**Spec:** `docs/superpowers/specs/2026-12-27-sketchbook-redesign-design.md`. All page copy comes from it word for word.

## Global Constraints

- Colors: `#f8f1e2` paper, `#24345a` ink, `#4a3323` text, `#76583f` captions.
- Fonts: Viaoda Libre (titles), Archivo (reading), Reenie Beanie (the numbers beside projects only). Bodoni Moda is removed. Fonts are self-hosted with their OFL licenses.
- Reduced motion shows finished drawings. All content works without JavaScript.
- The resume has no movement or scattering and prints cleanly.
- Project facts come from the database, never from templates.
- Never say 2,000 students *answered*. Never present a study's result as Stellar's. Name no Stellar teammates.
- WCAG 2.2 AA contrast, visible focus, 44px touch targets.
- Don't touch the existing uncommitted changes in `.gitignore` and the 2026-11-03 plan.
- Nothing is pushed or deployed before Ellie approves the local site (Task 6).

## Review Focus

1. New code live before the new content is loaded: home still shows work, not an empty page (Task 2).
2. Database outage: home shows the new headline and introduction with "Projects temporarily unavailable" (Task 4).
3. A highlight with no images, or only one: text shows, with no broken image or empty box (Task 2).
4. The loader is run twice, or a live title differs from the local one: no duplicates, and nothing half-written (Task 4).
5. A Work topic with more than four projects: still scrolls sideways with its arrows (Task 3).

## Files

| File | Responsibility |
|---|---|
| `alembic/versions/0003_project_order_and_highlights.py` | Schema change |
| `app/models.py`, `app/services/profile_service.py` | New fields, ordering, home grouping |
| `app/content/__init__.py`, `app/content/launch_1.py` | Launch copy and loader |
| `templates/about.html`, `project_detail.html`, `portfolio.html`, `resume.html`, `_media.html`, `base.html` | Pages |
| `static/css/sketch.css`, `static/js/sketch.js`, `static/fonts/*` | The look |
| `static/media/work/*` | New images |
| `tests/test_project_order.py`, `test_home_sections.py`, `test_sketch_assets.py`, `test_launch_content.py` | New tests |
| `DESIGN.md`, `PRODUCT.md`, `README.md`, `data/public_profile_snapshot.json` | Docs and outage copy |

---

### Task 1: Project order, home sections and highlights

**Files:** Create the 0003 migration and `tests/test_project_order.py`. Modify `app/models.py` and `app/services/profile_service.py`.

**Interfaces — Produces:**
- `Project.sort_order: int` (default 1000, server default `"1000"`, not null), `Project.home_section: str | None` (String 100)
- `ProjectHighlight` (table `project_highlights`): `id`, `project_id` (FK, cascade delete), `title: str` (255), `body: str` (Text), `before_image_url`, `before_alt`, `after_image_url`, `after_alt` (all `str | None`, 500), `sort_order: int`. Relationship `Project.highlights`, ordered by `sort_order, id`.
- Serialized project dicts gain `sort_order`, `home_section` and `highlights: list[dict]` (every column except the ids), sorted by `(sort_order, id)`.
- `home_sections(projects: list[dict]) -> list[tuple[str, list[dict]]]` in `profile_service.py`

- [x] **Step 1: Write failing tests**

```python
def test_projects_follow_sort_order_then_id():
    # Rows added as (id, sort_order): (1, 20), (2, 10), (3, 10)
    assert [p["id"] for p in serialize_profile(profile)["projects"]] == [2, 3, 1]

def test_highlights_are_serialized_in_order():
    assert [h["title"] for h in project["highlights"]] == ["first", "second"]
    assert project["highlights"][0]["before_image_url"] is None

def test_home_sections_group_in_project_order():
    projects = [{"title": "a", "home_section": "Videos"}, {"title": "b", "home_section": "XDR Radiology"},
                {"title": "c", "home_section": "Videos"}, {"title": "d", "home_section": None}]
    assert [(n, [p["title"] for p in ps]) for n, ps in home_sections(projects)] == [
        ("Videos", ["a", "c"]), ("XDR Radiology", ["b"])]

def test_home_sections_fall_back_when_none_are_set():
    projects = [{"title": "a", "home_section": None, "featured": True},
                {"title": "b", "home_section": None, "featured": False}]
    assert home_sections(projects) == [("Selected work", [projects[0]])]
    # With nothing featured, every project is used. With no projects, the result is [].

def test_migration_upgrades_and_downgrades(tmp_path):
    # Run alembic by subprocess with DATABASE_URL set to a temp SQLite file: upgrade head, downgrade -1, upgrade head.
    assert "project_highlights" in inspect(engine).get_table_names()
```

- [x] **Step 2:** `uv run pytest tests/test_project_order.py -q`. Expected: FAIL (names not defined).
- [x] **Step 3:** Implement. Migration revision is `0003_order_highlights`, down revision `0002_project_category`. The downgrade drops the table and both columns, using `batch_alter_table` as 0002 does. Load highlights with `selectinload`.
- [x] **Step 4:** `uv run pytest -q`. Expected: all pass.
- [x] **Step 5:** Commit: `feat: add project order, home sections and highlights`

### Task 2: Page templates

**Files:** Modify the six templates, `app/templating.py` and `app/routes/public.py`. Create `tests/test_home_sections.py`.

**Interfaces — Consumes:** `home_sections`, `highlights`. **Produces:** `<div class="home-work" id="work">` wrapping one `<section class="home-section">` per group, each holding `<ul class="scatter">` (plus `scatter--single` when the group has one project).

- [x] **Step 1: Write failing tests** using the `database` fixture with added rows:

```python
def test_home_shows_sections_in_order(...):
    assert html.index("Videos") < html.index("XDR Radiology")
    assert "Work-only project" not in html
    assert "data-reel" not in html

def test_home_still_shows_work_before_content_is_loaded(client):
    assert "Brand refresh" in client.get("/about").text

def test_introduction_shows_on_home_and_not_resume(...):
    assert "Test introduction" in home and "Test introduction" not in resume

def test_headline_is_not_repeated_on_resume(client):
    assert "Test headline" not in client.get("/resume").text

def test_highlight_without_images_shows_text_only(...):
    assert "Pretzel count" in html and "<figure" not in html

def test_highlight_with_one_image_shows_one_figure(...):
    assert html.count("<figure") == 1 and 'alt="After alt"' in html

def test_topic_anchor_has_no_apostrophe(...):   # category "Things I've built"
    assert 'id="topic-things-ive-built"' in html
```

- [x] **Step 2:** Run them. Expected: FAIL.
- [x] **Step 3: Implement**
  - `about.html`: `introduction_text` below the headline, the home sections, then "All work by topic" once after the last section. The outage block is unchanged.
  - `project_detail.html`: highlights after the text sections. Each has an `h2`, its body with line breaks kept, and up to two figures captioned "Before" and "After".
  - `resume.html`: remove the headline under the title.
  - `portfolio.html`, `resume.html`, `about.html`: section titles in sentence case with no trailing period. Keep the reel markup on Work.
  - `_media.html`: `topic_id` drops apostrophes, straight and curly.
- [x] **Step 4:** `uv run pytest -q`. Expected: all pass.
- [x] **Step 5:** Commit: `feat: show work in home sections and highlights on project pages`

### Task 3: The hand-drawn look

**Files:** Create `static/css/sketch.css`, `static/js/sketch.js`, `static/fonts/viaoda-libre.woff2`, `reenie-beanie.woff2`, `OFL-viaoda-libre.txt`, `OFL-reenie-beanie.txt` and `tests/test_sketch_assets.py`. Modify `base.html`, `styles.css`. Delete the two Bodoni files.

**Source:** `docs/superpowers/specs/assets/2026-12-27-sketchbook-style-preview.html`. Take the second `<style>` block and the last `<script>`. Decode the two embedded fonts to files and point `@font-face` at them. Get both license texts from the fonts' Google Fonts repository folders.

- [x] **Step 1: Write failing tests**

```python
def test_scatter_never_restyles_the_work_page_reel():
    css = Path("static/css/sketch.css").read_text()
    assert ".scatter" in css
    assert not re.search(r"\.reel(?![\w-])", css) and ".reel-controls" not in css

def test_bodoni_is_gone():
    assert "Bodoni" not in styles_css + sketch_css
    assert not list(Path("static/fonts").glob("*odoni*"))

def test_fonts_are_self_hosted():
    assert "data:font" not in sketch_css
    # and every /static/fonts/ URL in both stylesheets exists on disk

def test_sketch_files_load_after_the_base_files(client):
    assert html.index("styles.css") < html.index("sketch.css")
    assert html.index("site.js") < html.index("sketch.js")
```

- [x] **Step 2:** Run them. Expected: FAIL.
- [x] **Step 3: Implement**
  - Rename the preview's `.reel` layout rules to `.scatter`. `.scatter--single` spans 8 of 12 columns. Below 760px, use the preview's phone rules.
  - The pen frame applies to every home card, at the picture's own shape. Numbers beside projects keep Reenie Beanie.
  - `sketch.js`: draw the trail inside `.home-work`, across all sections. Do nothing if `.home-work` or its pictures are missing. The "Ellie" drawing stays `aria-hidden`.
  - Resume: no pen-drawn motion. In print, hide drawings and use black text on white.
  - Inner pages: pen underlines on titles and the wavy footer line only.
  - Update `theme-color` to `#f8f1e2`.
- [x] **Step 4:** `uv run pytest -q`. Expected: all pass.
- [x] **Step 5:** Commit: `feat: add the hand-drawn look`

### Task 4: Images, content and loader

**Files:** Create `app/content/__init__.py`, `app/content/launch_1.py`, `tests/test_launch_content.py` and the images. Modify `data/public_profile_snapshot.json`.

**Interfaces — Produces:** `apply(session: Session) -> dict[str, int]` returning `{"created": n, "updated": n}`. It flushes but never commits. `python -m app.content.launch_1` uses `DATABASE_URL`, commits on success and prints the counts.

**Images** in `static/media/work/`, JPEG, at most 300 KB each, metadata removed:

| File | Source |
|---|---|
| `lmu-wrapped.jpg`, `head-to-head.jpg` | Each reel's Instagram cover |
| `stellar-gallery-after.jpg` (also the cover) | `~/Downloads/Stellar Flavor Gallery.png` |
| `stellar-gallery-before.jpg` | Report slide 45, left panel |
| `stellar-pairs-before.jpg`, `-after.jpg` | Report slide 39 |
| `stellar-price-before.jpg`, `-after.jpg` | Report slide 28 |
| `caption-agent.jpg` | `~/Desktop/caption-workflow.png` |
| `this-website.jpg` | Screenshot of the new home page, taken in Task 5 |

Render slides at 3200px wide before cropping. Look at every crop.

**Order and placement** (`sort_order`, home section, category):

| Project | Order | Home section | Category |
|---|---|---|---|
| Fallapalooza × Charlie & Lola | 10 | Videos | Video |
| LMU Wrapped (new) | 20 | Videos | Video |
| Stop Sign Patrol | 30 | Videos | Video |
| Head to Head (new) | 40 | Videos | Video |
| Stellar Snacks (new) | 50 | Brand & consumer psychology | Brand & consumer psychology |
| XDR Radiology Demo Short | 60 | XDR Radiology | Video |
| XDR Radiology Press Kit | 70 | XDR Radiology | Content & strategy |
| Caption agent (new) | 80 | Things I've built | Things I've built |
| This website (new) | 90 | Things I've built | Things I've built |

All other projects keep order 1000 and no home section. Existing categories become sentence case: Video, Web design, Content & strategy.

**Copy not already fixed by the spec:**
- **Field mapping:** the idea or why → `long_description`; credit → `approach`; Wrapped's research and video, the Stellar ideas, and the agent's parts → highlights. Wrapped's `metrics` is `Survey emailed to 2,000 students`; the other new projects have none.
- **Stellar `long_description`:** "For a class project, my team looked for small changes that could have a large impact on how people see, choose and buy Stellar Snacks. These are recommendations backed by published research. They haven't been tested with or used by Stellar, and this isn't work for the company."
- **Caption agent highlights "On Instagram" and "On Twitter":** the two captions word for word from `~/Desktop/project-02/runs/2026-12-04-163739-captions.csv`.
- **This website (draft for Ellie's review)**, `long_description`: "I started this site with no experience building one from scratch. It taught me how many separate pieces have to work together, and how to find where a problem is by looking at what's happening." Highlights: **The look:** "Hand-drawn, with a paper plane that leads you through the work. I wanted the site to move, because movement is what I make." **How it runs:** "My projects live in a database, and the site runs on Amazon's cloud. I moved it there myself, with an AI coding agent helping me build and check each step."

- [x] **Step 1: Write failing tests**, seeding the 13 existing titles:

```python
def test_apply_creates_five_projects_and_is_repeatable(session):
    assert apply(session)["created"] == 5
    assert apply(session)["created"] == 0
    assert session.scalar(select(func.count()).select_from(Project)) == 18

def test_home_order_matches_the_design(session):
    assert [(n, len(p)) for n, p in home_sections(...)] == [
        ("Videos", 4), ("Brand & consumer psychology", 1), ("XDR Radiology", 2), ("Things I've built", 2)]

def test_missing_live_title_stops_before_any_write(session):
    # Rename Stop Sign Patrol first
    with pytest.raises(ValueError, match="Stop Sign Patrol"): apply(session)
    assert headline == "Test headline"

def test_claims_stay_accurate(session):
    assert "emailed the survey to 2,000 LMU students" in all_copy
    for banned in ("2,000 students answered", "79%"):
        assert banned not in all_copy

def test_every_image_exists_and_has_alt_text(session): ...
    # each /static/ path is a file; each highlight image has a non-empty alt

def test_outage_copy_matches_the_launch_copy():
    assert snapshot["profile"]["headline"] == HEADLINE
    assert snapshot["profile"]["introduction_text"] == INTRODUCTION
```

- [x] **Step 2:** Run them. Expected: FAIL.
- [x] **Step 3:** Make the images, then implement. Match existing projects by title, and check that all titles exist before writing anything. A rerun updates the five new projects in place and replaces their highlights. Leave `profiles.summary` unchanged, since it's the search description. Use a temporary copy of the home cover for `this-website.jpg` until Task 5.
- [x] **Step 4:** `uv run pytest -q`. Expected: all pass, including an outage test that `/about` returns 503 with the new headline.
- [x] **Step 5:** Commit: `feat: add launch content and its loader`

### Task 5: Check the real pages and update the docs

- [x] **Step 1:** Copy `data/career_platform.db` to the scratchpad and set `DATABASE_URL` to that copy. Run `alembic upgrade head`, then the loader. Expected: `created 5`. Start uvicorn on port 8010.
- [x] **Step 2:** Look at home, Work, all five new projects, Stop Sign Patrol, Resume and Contact at 390px and 1440px. Expected: no sideways page scroll, overlap or cut-off text; Work's Video row scrolls with arrows; the plane reaches the last section.
- [x] **Step 3:** Check with reduced motion, with JavaScript off, by keyboard, and with the resume printed to PDF. Measure contrast for text, captions and links. Expected: at least 4.5:1.
- [x] **Step 4:** Take the `this-website.jpg` screenshot. Fix anything found, adding a test when it can be tested.
- [x] **Step 5:** Update `DESIGN.md` and `PRODUCT.md` to the new look, home sections and three-font rule. Update README's "Edit content" with the loader. Commit: `docs: describe the sketchbook look`

**Executed 2026-12-27 (Tasks 1–5):** 88 tests pass. Looking at the pages found problems the tests hadn't: home cards filling the full width, handwritten numbers cut off on phones, clipped frames in the Work row, an oversized single-piece topic, and credits labelled "Approach" (now "My role"). Each is fixed, and all but the clipped frames have a test.

**Final review 2026-12-27:** one fresh reviewer, no Critical and five Important findings, all fixed: the rollback stopped at Alembic, teammates' surnames sat in a test and this plan, pages scrolled sideways below 367px, the LMU Wrapped credit said "Shot", and the saved resume had no name. 93 tests pass. The surnames are still in this branch's earlier commits, so Task 7 must squash before pushing.

**Owner feedback 2026-12-27:** Stellar shows the full presentation in a slide viewer (migration `0004_project_slides`, `static/media/work/stellar-deck/`), including the team slide (the owner says the teammates agree) and the appendix. Credits say "Audience Engagement" instead of "AE", After Effects joins the resume's tools, and the privacy page names Amazon Web Services. Head to Head covers a range of topics, not only news.

### Task 6: Ellie's review

- [x] **Step 1:** Give Ellie the local address and ask for a check of the introduction and the five new pages, This website most of all, since that copy is a draft.
- [x] **Step 2:** Make the changes and rerun `uv run pytest -q`.
- [x] **Step 3:** Get a clear yes before Task 7.

### Task 7: Go live

SSH timed out from the owner's network on 2026-12-27 while the site was up. Check the port 22 rule against the current IP first (README, "If SSH times out").

- [x] **Step 1:** Squash-merge to `main` (earlier commits on this branch name teammates; never push the branch itself) and push. This doesn't deploy. Record the current live commit as the rollback point.
- [x] **Step 2:** Take a fresh database dump on the server (README, "Fresh dump"), copy it to `backups/` and confirm `pg_restore --list` reads it.
- [x] **Step 3:** Run `deploy.sh`. Expected: `/health ok, /about 200`. Home still shows the old projects.
- [x] **Step 4:** Run the loader once on the server with `migrate.env` loaded. Expected: `created 5`. If it reports a missing title, stop. Nothing has been written.
- [x] **Step 5:** Check every page on https://elliemcgough.me for a 200, the new headline, all 18 projects on Work, no outage comment, and working Instagram players.
- [ ] **If something is wrong:** run `SKIP_MIGRATIONS=1 /opt/career-platform/deploy/aws/deploy.sh <recorded commit>`. Without that setting Alembic stops, because the older commit has no file for the new migration. The added columns and table don't affect the old code. Restore content from the dump only if needed.

**Executed 2026-12-27 (Tasks 6–7):** the owner approved the site and the launch. Deployed `9770b49`; the rollback point is `5e3bb00`. Backup: `backups/rds-pre-sketchbook-20261227.dump` (13 projects, checksum matched). Loader: `created 5 updated 4`. Afterwards 24 of 24 live pages returned 200 without the outage copy, all 112 images and files loaded, and there were no app errors. The first deploy attempt stopped after checkout because `uv` isn't on the PATH of a direct SSH command; the README now shows the working form.

## Not in this plan

Launch 2: the fuller Charlie & Lola story, the garlic-and-herb mockup and more Head to Head episodes.
