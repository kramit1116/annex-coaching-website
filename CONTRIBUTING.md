# Contributing to Annex Coaching website v2

## Set up

```sh
python3 --version
```

## Before you open a pull request

```sh
python3 -m unittest discover -s tests -t . -v
```

and `python3 scripts/lint_html.py site/index.html`.

## Commits and pull requests

- Commit messages and PR titles follow [Conventional Commits 1.0.0](https://www.conventionalcommits.org/en/v1.0.0/): `type(scope): subject`, imperative, lowercase, no trailing period, 72 characters at most.
- One logical change per pull request, with tests for behaviour changes.
- Pull requests are squash-merged once CI is green.
