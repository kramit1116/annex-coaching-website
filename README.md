# Annex Coaching website

A single static website for Annex Coaching in Bartara Bazar, Gaya, Bihar. It presents a snapshot of the institute's public ANNEX COACHING Online and EduANNEX YouTube channels (captured 4 December 2026) for anyone looking for the centre's public videos, matric 2025 result post, and channel links in one place.

## Install

This project uses only Python 3 from the standard library for its checks. No packages need to be installed.

```sh
python3 --version
```

## Usage

Preview the site locally (serves the `site/` directory):

```sh
python3 -m http.server -d site 8000
```

Then open <http://127.0.0.1:8000/>.

Run the HTML lint check:

```sh
python3 scripts/lint_html.py site/index.html
```

Run the deployment/output check:

```sh
python3 -c "import json,os; c=json.load(open('vercel.json')); assert c['outputDirectory']=='site' and os.path.isfile('site/index.html')"
```

Run the full test suite:

```sh
python3 -m unittest discover -s tests -t . -v
```

## Configuration and examples

- `vercel.json` sets `"outputDirectory": "site"`, so Vercel serves the static files from `site/` with no build step.
- The only page is `site/index.html`. Styles are in `site/css/site.css`. Images and video thumbnails are stored locally in `site/img/`.
- Video links use the form `https://www.youtube.com/watch?v=ID` and open on YouTube; the site does not embed players or load third-party scripts.
- To update content, edit `site/index.html` and keep image/text claims tied to verifiable public sources. Tests in `tests/` (including `tests/fixtures/videos.json`) encode the expected video snapshot and structure.

Example: deploy with the Vercel CLI when logged in:

```sh
vercel --prod
```

## Known limitations

- Assumption made at intake: 'Second version' means a fresh build. No first-version source or URL was supplied, so nothing is carried over from it.
- Assumption made at intake: The site is a single static, mobile-first page with in-page section navigation, with no backend, database, login or payments.
- Assumption made at intake: The primary language is English. Real Hindi titles and names from the sources are kept as published.
- Assumption made at intake: Annex Coaching Online is the main subject and Annex School Maher, Bartara gets its own section only to the extent verifiable information exists. The spellings of names and places are checked against the sources.
- Assumption made at intake: The idea mentions an Instagram account but gives no link. Instagram is left out unless the official account is unambiguously linked from one of the supplied channels or profiles.
- Assumption made at intake: Nothing was supplied by the owner beyond the links in the idea, so all content comes from public sources researched during the build.
- Assumption made at intake: Research uses keyless public access only (public YouTube pages, feeds and thumbnails). Facebook content that sits behind a login is not used, and the site then just links to the profile.
- Assumption made at intake: The requester has the right to reuse the photos, thumbnails and logos published on these channels and profiles for this site.
- Assumption made at intake: Facts such as the address, phone number, courses, fees, results, achievements and testimonials appear only if found in a real source. A section without real content is omitted rather than filled with placeholders.
- Assumption made at intake: Toppers' photos, names and marks appear only where the institute itself has publicly published them. If none can be verified, there is no toppers section. Students' personal contact details are never published.
- Assumption made at intake: The director's photo is used only if an image can be reliably identified as Chandan Moser from the sources.
- Assumption made at intake: Video and event content is a snapshot taken at build time, with links or click-to-play embeds to YouTube and no YouTube API key. Images are stored with the site where practical.
- Assumption made at intake: Vercel deployment uses the existing CLI login on the user's computer if it is available to the pipeline. If it is not, the deliverable is a deploy-ready static project with deployment instructions. The site is verified locally either way.
- Not independently verified: design review: advisory after 26 rounds (polish 6/10; The EduANNEX section has a large unexplained empty area after the fourth Stories card on desktop, and after the fourth card on tablet. It makes the section look unfinished.)
- The video/content snapshot is fixed to what was publicly visible on 4 December 2026; it does not update automatically.
- The site only links out to YouTube/Facebook; it does not include contact details, course/fee information, or a contact form because those were not verifiable from the supplied public sources.
- There is no Annex School Maher, Bartara section because no verifiable public information for it was available in the supplied sources.
