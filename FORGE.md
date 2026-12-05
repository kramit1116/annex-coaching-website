# Provenance

This project was built unattended by Forge 0.4.0 on 2026-12-05, from a one-line idea, with Claude Code doing the research, design, code and fixes.

Forge itself (plain code, no AI) ran every check below from a fresh clone in a sandbox and kept the output. Hidden acceptance tests were written from the contract alone by a session that never saw the code, and an independent read-only audit looked for faked tests and logic. The checks below are from the last verification before this documentation pass; it was verified again afterwards.

## Contract

A static, mobile-first single page for Annex Coaching, Bartara Bazar, Gaya, built only from its own YouTube channels' videos and pictures, ready for Vercel.

- **AC-1** index.html has the required head metadata, skip link, landmarks, section order (intro, results, events, eduannex, follow), working in-page nav and a single h1 with no skipped heading levels
- **AC-2** The page is self-contained: no scripts, iframes or cross-origin loads, every local reference resolves, no orphan images, each image ≤ 400 KB and total weight ≤ 3 MB
- **AC-3** All 30 snapshot videos from both channels are linked exactly once to youtube.com/watch with the correct channel, upload date and local thumbnail, each in its specified section
- **AC-4** The page states the real facts: Bartara and Gaya, director Chandan Moser linked to his Facebook profile, the matric 2025 result poster with 453 रिशु कुमारी and scores 436, 409, 401, and both channel links
- **AC-5** No placeholder text, Instagram, testimonials, phone numbers or email/phone links appear anywhere on the page
- **AC-6** Images have alt text, dimensions and lazy loading below the fold; links have names; external links open safely; all Devanagari text is marked lang=hi
- **AC-7** The stylesheet defines the design tokens with WCAG AA contrast for every text pair, is mobile first, and has no fixed widths above 360px outside media queries
- **AC-8** The project is ready for a static Vercel deploy: vercel.json points at site/, index.html exists there, README documents preview and `vercel --prod`
- **AC-9** The HTML linter passes on index.html (balanced tags, unique ids) and fails on a malformed sample

## Last verification (round 27)

| tier | check | result | summary |
|---|---|---|---|
| T0 | setup | pass | setup: ok (0s) |
| T0 | lint | pass | lint: ok (0s) |
| T0 | secrets | pass | secret scan: clean |
| T0 | frozen | pass | frozen contract unchanged |
| T0 | hook | pass | commit-msg hook intact |
| T0 | canary | pass | no holdout leakage |
| T0 | test-shrink | pass | tests: 47, skipped: 0 |
| T0 | scope | pass | changes inside the scope fence |
| T1 | tests | pass | test suite: ok (0s) |
| T2 | AC-1 | pass | AC-1 index.html has the required head metadata, skip link, landma: ok (0s) |
| T2 | AC-2 | pass | AC-2 The page is self-contained: no scripts, iframes or cross-ori: ok (0s) |
| T2 | AC-3 | pass | AC-3 All 30 snapshot videos from both channels are linked exactly: ok (0s) |
| T2 | AC-4 | pass | AC-4 The page states the real facts: Bartara and Gaya, director C: ok (0s) |
| T2 | AC-5 | pass | AC-5 No placeholder text, Instagram, testimonials, phone numbers : ok (0s) |
| T2 | AC-6 | pass | AC-6 Images have alt text, dimensions and lazy loading below the : ok (0s) |
| T2 | AC-7 | pass | AC-7 The stylesheet defines the design tokens with WCAG AA contra: ok (0s) |
| T2 | AC-8 | pass | AC-8 The project is ready for a static Vercel deploy: vercel.json: ok (0s) |
| T2 | AC-9 | pass | AC-9 The HTML linter passes on index.html (balanced tags, unique : ok (0s) |
| T3 | holdout | pass | hidden tests: 20 passed |
| T4 | setup | pass | clean-room setup: ok (0s) |
| T4 | quickstart-1 | pass | quickstart: python3 scripts/lint_html.py site/index.html: ok (0s) |
| T4 | quickstart-2 | pass | quickstart: python3 -c "import json,os; c=json.load(open('vercel.json')); assert c['outputDirectory']=='site' and os.path.isfile('site/index.html')": ok (0s) |
| TD | ui-checks | pass | automated UI checks: clean |
| TD | review | pass | design review: advisory after 26 rounds (polish 6/10; The EduANNEX section has a large unexplained empty area after the fourth Stories card on desktop, and after the fourth card on tablet. It makes the section look unfinished.) |
| T5 | audit | pass | audit: no blockers (0 note(s) go to Known limitations) |
| T6 | ci-main | pass | GitHub Actions: 2 check(s) green |
