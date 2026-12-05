"""Small HTML tree helpers for the test suite.

The site is plain HTML, so the tests parse the real file with the standard
library instead of relying on a third-party parser. Every element node keeps
its tag, attributes, children, parent and source line. Text nodes have
``tag is None`` and carry their text in ``.text``.
"""

from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
from typing import Iterable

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

INVISIBLE_TEXT_TAGS = frozenset({"script", "style", "template"})


class Node:
    """One element or text node in the parsed document."""

    __slots__ = ("tag", "attrs", "children", "parent", "line", "text")

    def __init__(
        self,
        tag: str | None,
        attrs: dict[str, str | None] | None = None,
        line: int = 0,
        parent: "Node | None" = None,
        text: str = "",
    ) -> None:
        self.tag = tag
        self.attrs = attrs if attrs is not None else {}
        self.children: list[Node] = []
        self.parent = parent
        self.line = line
        self.text = text

    @property
    def is_text(self) -> bool:
        return self.tag is None

    def append(self, child: "Node") -> None:
        child.parent = self
        self.children.append(child)

    def find_all(
        self,
        tag: str | None = None,
        attrs: dict[str, str | None] | None = None,
    ) -> list["Node"]:
        """Return descendant elements in document order.

        ``tag`` limits the result to one element name. ``attrs`` limits it to
        elements whose attributes equal every given value.
        """
        found: list[Node] = []
        for child in self.children:
            if child.tag is None:
                continue
            if tag is not None and child.tag != tag:
                pass
            elif attrs is not None and any(
                child.attrs.get(name) != value for name, value in attrs.items()
            ):
                pass
            else:
                found.append(child)
            found.extend(child.find_all(tag, attrs))
        return found

    def find(
        self,
        tag: str | None = None,
        attrs: dict[str, str | None] | None = None,
    ) -> "Node | None":
        matches = self.find_all(tag, attrs)
        return matches[0] if matches else None

    def by_id(self, identifier: str) -> "Node | None":
        if self.attrs.get("id") == identifier:
            return self
        for child in self.children:
            if child.tag is None:
                continue
            found = child.by_id(identifier)
            if found is not None:
                return found
        return None


class _TreeBuilder(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.root = Node("#document", line=0)
        self.stack = [self.root]

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(
            tag.lower(),
            dict(attrs),
            line=self.getpos()[0],
            parent=self.stack[-1],
        )
        self.stack[-1].append(node)
        if node.tag not in VOID_ELEMENTS:
            self.stack.append(node)

    def handle_startendtag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        node = Node(
            tag.lower(),
            dict(attrs),
            line=self.getpos()[0],
            parent=self.stack[-1],
        )
        self.stack[-1].append(node)

    def handle_endtag(self, tag: str) -> None:
        tag = tag.lower()
        for index in range(len(self.stack) - 1, 0, -1):
            if self.stack[index].tag == tag:
                del self.stack[index:]
                return

    def handle_data(self, data: str) -> None:
        if not data:
            return
        node = Node(None, line=self.getpos()[0], parent=self.stack[-1], text=data)
        self.stack[-1].append(node)


def parse_html(html: str) -> Node:
    builder = _TreeBuilder()
    builder.feed(html)
    builder.close()
    return builder.root


def parse_file(path: str | Path) -> Node:
    return parse_html(Path(path).read_text(encoding="utf-8"))


def text_of(node: Node) -> str:
    """Visible text under ``node``, ignoring script, style and template."""
    if node.tag is None:
        return node.text
    if node.tag in INVISIBLE_TEXT_TAGS:
        return ""
    return "".join(text_of(child) for child in node.children)


def text_nodes(node: Node) -> Iterable[Node]:
    """Yield every text node under ``node``, in document order."""
    for child in node.children:
        if child.tag is None:
            yield child
        elif child.tag not in INVISIBLE_TEXT_TAGS:
            yield from text_nodes(child)


def ancestors(node: Node) -> list[Node]:
    """Return the element ancestors of ``node``, nearest first."""
    result: list[Node] = []
    parent = node.parent
    while parent is not None and parent.tag != "#document":
        result.append(parent)
        parent = parent.parent
    return result


def element_children(node: Node) -> list[Node]:
    return [child for child in node.children if child.tag is not None]
