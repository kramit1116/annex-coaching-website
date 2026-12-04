# Annex Coaching website v2

This is a static single-page site for Annex Coaching, Bartara Bazar, Gaya. It is built only
from the institute's own YouTube channels (snapshot of 2026-12-04) and the owner-supplied
director name and Facebook link.

## Stack
- Plain HTML and CSS in `site/`. There is **no JavaScript**, no framework, no packages and no
  build step.
- Tests and lint use the Python 3 standard library only.
- Deploy: Vercel static, via `vercel.json` → `"outputDirectory": "site"`.

## Commands (run from repo root)
- Setup: `python3 --version` (nothing to install)
- Test: `python3 -m unittest discover -s tests -t . -v`
- One criterion: `python3 -m unittest tests.test_videos -v`
- Lint: `python3 scripts/lint_html.py site/index.html`
- Preview: `python3 -m http.server -d site 8000`, then open http://127.0.0.1:8000/
- Deploy (needs the user's Vercel login and network): `vercel --prod`

## Layout
- `site/index.html`: the only page. Sections are intro, results, events, eduannex and follow.
- `site/css/site.css`: the only stylesheet, with design tokens in `:root`.
- `site/img/`: `annex-coaching-logo.jpg`, `eduannex-channel.jpg` and `yt/<VIDEO_ID>.jpg`.
  These are copied from `.forge/materials/from-links/`.
- `tests/`: unittest files, `helpers.py` (an HTML tree parser) and `fixtures/videos.json`
  (30 videos).
- `scripts/lint_html.py`: checks tag balance and duplicate ids.

## Rules that matter here
- GOAL.md, PLAN.md, TEST_PLAN.md and DESIGN.md are frozen. DESIGN.md `## Content` gives the
  exact copy, titles, dates, alt text and order. Follow it.
- **Never invent facts.** That means:
  - no phone numbers, addresses, fees, courses, testimonials or Instagram
  - no Annex School section
  - no director photo: nobody in the images is identified as Chandan Moser, so do not name
    the EduANNEX presenter
- Never transcribe the partly visible phone number in the farewell thumbnail.
- No placeholder text, ever. A section with nothing real is removed, not stubbed.
- Nothing loads from another origin. No `<script>`, no iframes, and images are local only.
- Every Hindi text run needs `lang="hi"` on itself or an ancestor.
- Each video link is exactly
  `<a href="https://www.youtube.com/watch?v=ID" data-video-id="ID" data-channel="coaching|eduannex" target="_blank" rel="noopener noreferrer">`
  and contains a `<time datetime="YYYY-MM-DD">`. Each ID appears once.
- Images need non-empty alt, width and height, and `loading="lazy"` outside the header and
  #intro.
- CSS is mobile first: only `min-width` media queries (40rem, 64rem). There is no
  `box-shadow`, no gradients, no radius above 4px except the round avatars, and no fixed
  widths above 360px outside media queries.
- Colours come only from the `:root` tokens. Marigold is a fill, never text on paper.

## Commits
Use Conventional Commits, e.g. `feat(content): add events grid`, with a `Refs: AC-n` footer.
Keep each commit to one logical change. Never commit `.env`, `.vercel/` or secrets.

## Built by Forge

- Commits follow Conventional Commits 1.0.0; the commit-msg hook enforces it.
- The contract lives outside this repo and is frozen; work within it.
- Never skip, delete or weaken tests to make a check pass.

