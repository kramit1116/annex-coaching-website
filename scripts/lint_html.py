#!/usr/bin/env python3
"""Check an HTML file for misnested or unclosed tags and duplicate ids.

The checker is deliberately strict: every non-void element must have an
explicit closing tag, and an end tag must match the element that is currently
open. It is used by the site's lint command and by the test suite.

Usage:
    python3 scripts/lint_html.py site/index.html
"""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path

VOID_ELEMENTS = frozenset(
    {
        "area",
        "base",
        "br",
        "col",
        "embed",
        "hr",
        "img",
        "input",
        "link",
        "meta",
        "param",
        "source",
        "track",
        "wbr",
    }
)


class HtmlLinter(HTMLParser):
    """Collect tag-balance and duplicate-id problems from one document."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.stack: list[tuple[str, int]] = []
        self.ids: dict[str, int] = {}
        self.problems: list[tuple[int, str]] = []

    def _record_id(self, attrs: list[tuple[str, str | None]], line: int) -> None:
        for name, value in attrs:
            if name.lower() != "id":
                continue
            identifier = value if value is not None else ""
            if identifier in self.ids:
                self.problems.append(
                    (
                        line,
                        f'duplicate id "{identifier}" (first used on line {self.ids[identifier]})',
                    )
                )
            else:
                self.ids[identifier] = line

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        line = self.getpos()[0]
        self._record_id(attrs, line)
        if tag not in VOID_ELEMENTS:
            self.stack.append((tag, line))

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.lower()
        line = self.getpos()[0]
        self._record_id(attrs, line)
        # Self-closing syntax closes the element immediately, void or not.

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        line = self.getpos()[0]
        if tag in VOID_ELEMENTS:
            self.problems.append(
                (line, f"void element <{tag}> must not have a closing tag")
            )
            return
        if not self.stack:
            self.problems.append(
                (line, f"closing tag </{tag}> has no matching open tag")
            )
            return
        if self.stack[-1][0] == tag:
            self.stack.pop()
            return
        for index in range(len(self.stack) - 1, -1, -1):
            if self.stack[index][0] != tag:
                continue
            for open_tag, open_line in self.stack[index + 1 :]:
                self.problems.append(
                    (
                        open_line,
                        f"<{open_tag}> is not closed before </{tag}> on line {line}",
                    )
                )
            del self.stack[index:]
            return
        self.problems.append((line, f"closing tag </{tag}> has no matching open tag"))

    def close(self) -> None:
        super().close()
        for tag, line in self.stack:
            self.problems.append((line, f"<{tag}> is never closed"))
        self.stack.clear()


def lint_file(path: Path) -> list[tuple[int, str]]:
    parser = HtmlLinter()
    parser.feed(path.read_text(encoding="utf-8"))
    parser.close()
    return parser.problems


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print(f"usage: {Path(argv[0]).name} FILE", file=sys.stderr)
        return 2
    path = Path(argv[1])
    try:
        problems = lint_file(path)
    except OSError as exc:
        print(f"{path}: {exc}", file=sys.stderr)
        return 2
    for line, message in problems:
        print(f"{path}:{line}: {message}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
