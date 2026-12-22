"""Flowchart node labels Mermaid draws as "Unsupported markdown: list".

Mermaid 11.4.1 reads a node label as markdown, and one that starts like a
list item is drawn as that error instead of its text. Such a label, after
any leading spaces, is 1 to 9 digits and then `.` or `)`, or one of `-`, `*`
and `+`, followed by a space or the label's end.

`warnings()` reads the diagram fences of a markdown page (markdown.diagrams,
so the fences the page draws as diagrams and no others) and names each such
label in a `flowchart` or `graph` diagram, by its line in the source. A node
label is the text inside a node's brackets, of any shape, quoted or not; a
quoted label may hold brackets. `%%` comment lines, `subgraph` lines and
style and click lines (_NOT_NODES) are not read, nor are edge labels.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from lotuspod.features import blocks
from lotuspod.features.publish import markdown

_LIST_MARKER = re.compile(r" *(?:([0-9]{1,9})[.)]|[-*+])(?: (.*)|$)", re.DOTALL)
# Each opening bracket of a node shape, longest first, with the closings it takes.
_SHAPES = {
    "(((": (")))",), "((": ("))",), "([": ("])",), "(-": ("-)",), "[(": (")]",),
    "[[": ("]]",), "[|": ("]",), "{{": ("}}",), "[/": ("/]", "\\]"), "[\\": ("\\]", "/]"),
    "[": ("]",), "(": (")",), "{": ("}",), ">": ("]",),
}
# A node's id and opening bracket, or edge text, which is passed over: a
# `|...|` label, a quoted string outside a node, or the text of
# `--text-->`, `==text==>` or `-.text.->`, spaced or not. As in Mermaid's
# lexer, a link start is one that is not a whole link, and its text runs to
# the first `--`, `==` or `.`, where the link ends.
_NODE = re.compile(r"(?<!\w)\w+(?:-\w+)*("
                   + "|".join(re.escape(opening) for opening in _SHAPES) + ")"
                   r'|\|[^|]*\||"[^"]*"'
                   r"|--(?![-xo>])(?:[^-]|-(?!-))*--+[-xo>]"
                   r"|==(?![=xo>])[^=]*==+[=xo>]"
                   r"|-\.(?!\.*-)[^.]*\.+-[xo>]?")
_QUOTED = re.compile(r'\s*"([^"]*)"\s*')
# The first words of the lines that hold no node.
_NOT_NODES = {"subgraph", "style", "classDef", "class", "click", "linkStyle"}


@dataclass(frozen=True)
class Label:
    """A label that draws as the error: its index among the source's lines,
    the label, and what to write instead."""

    line: int
    text: str
    suggestion: str


def suggestion(label: str) -> str | None:
    """What to write for `label` when it starts with a list marker; None
    when it does not."""
    m = _LIST_MARKER.match(label)
    if not m:
        return None
    rest = (m.group(2) or "").strip()
    if m.group(1) is None:
        return rest
    return f"{m.group(1)} · {rest}" if rest else m.group(1)


def node_labels(line: str) -> list[str]:
    """The node labels on one line of a flowchart, in order."""
    found = []
    at = 0
    while m := _NODE.search(line, at):
        at = m.end()
        if m.group(1) is None:
            continue
        if m.group(1) == "[|":  # `[|NAME:VALUE|label]`
            at = line.find("|", at) + 1
            if not at:
                continue
        quoted = _QUOTED.match(line, at)
        if quoted:
            closing = next((closing for closing in _SHAPES[m.group(1)]
                            if line.startswith(closing, quoted.end())), None)
            if closing:
                found.append(quoted.group(1))
                at = quoted.end() + len(closing)
            continue
        # The nearest closing, as `[/` and `[\` each take two.
        ends = [(end, closing) for closing in _SHAPES[m.group(1)]
                if (end := line.find(closing, at)) >= 0]
        if ends:
            end, closing = min(ends)
            found.append(line[at:end])
            at = end + len(closing)
    return found


def labels(text: str) -> list[Label]:
    """The flowchart node labels of markdown `text` that draw as the error."""
    found = []
    for diagram in markdown.diagrams(text):
        if not blocks.is_flowchart("\n".join(diagram.lines)):
            continue
        for line, number in zip(diagram.lines, diagram.numbers):
            words = line.split(maxsplit=1)
            if not words or words[0].startswith("%%") or words[0] in _NOT_NODES:
                continue
            for label in node_labels(line):
                instead = suggestion(label)
                if instead is not None:
                    found.append(Label(number, label.strip(), instead))
    return found


def warnings(name: str, text: str) -> list[str]:
    """A warning line for each label of page `name`'s markdown `text` that
    draws as the error."""
    return [f'warning: {name}: line {label.line + 1}: diagram label "{label.text}" will show '
            f'as "Unsupported markdown: list"; try "{label.suggestion}"'
            for label in labels(text)]
