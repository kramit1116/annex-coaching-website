# Annex Coaching website

A single static page for **Annex Coaching, Bartara Bazar, Gaya**. It is plain HTML and CSS:
no build step, no JavaScript and no packages. The content comes from the institute's
ANNEX COACHING Online and EduANNEX YouTube channels, as captured on 4 December 2026.

## Preview locally

Serve the `site/` directory with Python's standard library:

```sh
python3 -m http.server -d site 8000
```

Then open <http://127.0.0.1:8000/>.

## Test and lint

```sh
python3 -m unittest discover -s tests -t . -v
python3 scripts/lint_html.py site/index.html
```

## Deploy

`vercel.json` sets `outputDirectory` to `site`, so Vercel publishes the static files with no
build step. With the Vercel CLI logged in:

```sh
vercel --prod
```

## Layout

- `site/index.html`: the only page.
- `site/css/site.css`: the only stylesheet.
- `site/img/`: the local logo and channel picture.
- `tests/`: standard-library `unittest` checks and the parsed HTML helpers.
- `scripts/lint_html.py`: tag-balance and duplicate-id checker.
