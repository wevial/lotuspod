"""Convert a page's markdown into the body HTML `lotuspod render` takes.

Ported from the operator's publishing converter, kept unchanged beside the
tests (tests/fixtures/markdown/reference_md2body.py) as the oracle this module
is held to byte for byte. It handles `##` and `###` headings, paragraphs,
`-` and `1.` lists nested by indentation (indented plain text continues an
item), `>` blockquotes converted recursively, pipe tables, code spans,
`**bold**` and fenced code, where a `mermaid` fence becomes a
`<pre class="mermaid">` diagram block. Every `# ` line is dropped, since the
title is passed separately, and everything from a `## Concrete commands`
heading on is left out, which keeps host-only commands off published pages.

Some constructs are Lotuspod's own and outside the reference's subset. A line
that is only `![ALT](SRC)`, at the top level or in a blockquote, is an image
drawn as a figure (and stops a paragraph). One in a code fence, a list item,
a table cell or the middle of a paragraph line, or after the cut, stays text.
The image line is held by parsed-tree tests instead, and by one parity check
that the reference matches a fixture once its image lines are emptied and
its figures taken out. `images()` names the image lines from the same walk
`to_body()` draws them in, so publish reads and rewrites exactly the lines
the page shows as images. `diagrams()` names the diagram fences from that
walk too, each with the source line of each of its lines; it draws no live
block, so it reads a source whose `html live file=` fences are not inlined.

A `mermaid id=NAME` fence is a diagram block whose `data-spot` names it, the
id a comment's spot on it keeps (lotuspod.features.blocks.targets). NAME is
letters, digits, `-` and `_`, and no other fence of the page names it: else
the fence is refused, naming its line, and nothing is written.

A `calltree` fence draws a static call tree with a summary, legend and
file:line chips, optionally linked to GitHub.

An inline link, `[TEXT](TARGET)` outside a code span or fence and not after
`!`, is an `a` element whose `href` is TARGET as written, when TARGET is an
`http:` or `https:` URL (its scheme in ASCII letters, any case), a
`#anchor`, or a relative path (no `//` start and no `:` before its first
`/`, `?` or `#`); any other target, `javascript:` and `mailto:` among them,
stays text. Links are matched after code spans and before bold and italic,
so both work around a link and inside its text.

A bare URL is Lotuspod's own too: `http://` or `https://` (any case), not
after a letter, digit or `/`, with at least one character after `//`, up to
the next whitespace, `<`, `>`, `"` or backtick, is an `a` element whose
`href` and text are that URL. Trailing `.`, `,`, `;` and `:` are taken off
it one at a time, and so is a trailing `)` or `]` without its opening
partner in the URL, so `(see https://example.com/a).` links the URL alone,
and inside a bold opened before it, it ends at its first `**`, so bold
closes around it; any other `*` stays in the URL. Bare URLs are matched after
links, so none inside a code span, a link (its target or its text, a refused
link's included) or an image reference is linked, and before bold and
italic.

Italic is Lotuspod's own too, read as a comment reads it
(lotuspod.features.comments): `*TEXT*` is an `em` element when its first `*`
is before a character that is not a space or `*` and its last is after one,
and not before another `*`. A `*` before `.` or `/` never opens one, so file
patterns such as `*.py` and `src/*/a` stay as typed, and `_` is always text.
Bold and italic are matched together, after bare URLs, each inside the other
too, and neither reaches into a code span or the target of a drawn link, nor
closes in another element than it opened in. Bold holds a `*` only in a
whole italic inside it, so `**/*.py and **/*.ts` stays as typed; italic also
holds a `*` that can neither open nor close it, as in `*5 * 3 = 15*`.
"""

from __future__ import annotations

import html
import re
from dataclasses import dataclass
from typing import Callable, Mapping

from lotuspod.features.blocks import SPOT_ID, render
from lotuspod.features import widgets

CUT = "\n## Concrete commands"

_ITEM = re.compile(r"^( *)(-|\d+\.) (.*)$")
_QUOTE = re.compile(r"^ {0,3}>")
_LIST_START = re.compile(r"^(-|\d+\.) ")
_PARA_BREAK = re.compile(r"^(#|\||- |\d+\. |```)")
_SEPARATOR_CELL = re.compile(r"-+")
_IMAGE = re.compile(r"!\[([^\]]*)\]\(([^\s()]+)\)\s*")
_LINE_END = re.compile(r"(\r\n|\r|\n)")
# In escaped text, where the only `<` opens or closes a code element: a code
# element or an image reference, each passed over whole, or a
# `[TEXT](TARGET)` outside both (TEXT may hold whole code elements and image
# references, and any `[`, but no other `]`).
_CODE = r"<code>[^<]*</code>"
_TEXT = rf"(?:{_CODE}|[^\]<])"
_INLINE_IMAGE = rf"!\[{_TEXT}*\]\([^\s()<]+\)"
_LINK = re.compile(
    rf"{_CODE}|{_INLINE_IMAGE}"
    rf"|(?<!!)\[((?:{_INLINE_IMAGE}|{_TEXT})+?)\]\(([^\s()<]+)\)"
)
# A link target drawn as a link: http(s) in ASCII letters of any case (as in
# _BARE_URL below), or a relative path or `#anchor`
# (no `//` start, no `:` before its first `/`, `?` or `#`).
_LINK_TARGET = re.compile(r"[Hh][Tt][Tt][Pp][Ss]?://|(?!//)[^:/?#]*(?:[/?#]|$)")
# In the same escaped text once links are drawn: a code element, a link or an
# image reference, each passed over whole, or a bare http(s) URL outside them,
# not after a letter, digit or `/`, running to whitespace, a `<`, `>`, `"` or
# backtick (`&lt;` and `&gt;` once escaped).
# A refused link or an image reference is passed over whole too: this
# matches its `TEXT](`, and _bare_urls() passes over its target to the `)`
# that pairs its `(` (_reference_end()), so that neither `javascript:alert(1)`
# nor `chart_(a_(b)).png` is read in part. Its text holds no `![` but a whole
# image reference, so no `!` can be read two ways. The scheme is matched
# letter by letter, since a case-blind `s` would also match `ſ`.
_PAIRED_TARGET = r"[^\s()<]*(?:\([^\s()<]*\)[^\s()<]*)*"
_SHIELD_TEXT = rf"(?:!\[{_TEXT}*\]\({_PAIRED_TARGET}\)|{_CODE}|!(?!\[)|[^\]<!])"
_BARE_URL = re.compile(
    rf"{_CODE}|<a [^>]*>.*?</a>"
    rf"|(!?\[{_SHIELD_TEXT}*\]\()"
    r"|(?<![^\W_])(?<!/)([Hh][Tt][Tt][Pp][Ss]?://(?:(?!&lt;|&gt;)[^\s<>\"`])+)"
)
# In the same text once bare URLs are drawn: a code element, passed over
# whole, a link's opening or closing tag, passed over alone so emphasis is
# read in its text, or a `*`, where a bold or an italic may open. Either
# holds whole code elements and links, any other character but `<` and `*`,
# and a `*` in a whole italic or bold inside it, up to three deep: so it
# never closes inside an element it did not open in, and an inner pair is
# passed over whole. An italic `*` opens before a character that is not a
# space, `*`, `.` or `/` (so `*.py` and `src/*/a` stay as typed) and closes
# after one that is not a space or `*`, and not before a `*`. Italic also
# holds a lone `*` that can do neither, after a space and before a space,
# `.`, `/` or the end, as in `*5 * 3*`; bold holds no other `*`, so a stray
# one (as in `**/*.py`) keeps it from opening.
_MARKUP = re.compile(rf"{_CODE}|</?a\b[^>]*>|\*")
_LINKED = rf"<a [^>]*>(?:{_CODE}|[^<])*</a>"
_UNIT = rf"(?:{_CODE}|{_LINKED}|[^<*])"
_OPEN = r"\*(?![\s*./])"
_CLOSE = r"(?<![\s*])\*(?!\*)"
_ITALIC_UNIT = rf"(?:{_UNIT}|(?<=\s)\*(?=[\s./]|$))"
_INNER_BOLD = rf"\*\*{_UNIT}+?\*\*"
_INNER_ITALIC = rf"{_OPEN}{_ITALIC_UNIT}+?{_CLOSE}"
_MIDDLE_BOLD = rf"\*\*(?:{_UNIT}|{_INNER_ITALIC})+?\*\*"
_MIDDLE_ITALIC = rf"{_OPEN}(?:{_ITALIC_UNIT}|{_INNER_BOLD})+?{_CLOSE}"
_BOLD = re.compile(rf"\*\*((?:{_UNIT}|{_MIDDLE_ITALIC})+?)\*\*")
_ITALIC = re.compile(rf"{_OPEN}((?:{_ITALIC_UNIT}|{_MIDDLE_BOLD})+?){_CLOSE}")
# What a bare URL never ends with, as against what it may hold in pairs.
_URL_TRAIL = ".,;:"
_URL_PAIRS = {")": "(", "]": "["}


@dataclass(frozen=True)
class Image:
    """An image line: its index among the source's lines, its alt text, its
    reference as written, and how far from the line's end that reference
    starts (an image line is the end of its line, after any `>` markers)."""

    line: int
    alt: str
    src: str
    tail: int


@dataclass(frozen=True)
class Diagram:
    """A `mermaid` fence's source lines, and each one's index among the
    source's lines."""

    lines: tuple[str, ...]
    numbers: tuple[int, ...]


def diagrams(text: str) -> list[Diagram]:
    """The diagram fences of markdown `text`, in order."""
    found: list[Diagram] = []
    _walk(text, lambda image: "", found.append, lambda *fence: "")
    return found


def images(text: str) -> list[Image]:
    """The image lines of markdown `text`, in order."""
    found: list[Image] = []

    def note(image: Image) -> str:
        found.append(image)
        return ""

    _walk(text, note)
    return found


def to_body(text: str, sizes: Mapping[str, tuple[int, int]] | None = None) -> str:
    """The body HTML for markdown `text`, ending with one newline.

    `sizes` gives each image reference's width and height; ValueError names
    an image line whose reference it does not give."""
    sizes = sizes or {}

    def figure(image: Image) -> str:
        if image.src not in sizes:
            raise ValueError(f"no size for image {image.src}")
        width, height = sizes[image.src]
        src = html.escape(image.src)
        return (
            f'<figure class="artifact-figure"><a href="{src}"><img src="{src}" '
            f'alt="{html.escape(image.alt)}" loading="lazy" width="{width}" '
            f'height="{height}"></a></figure>'
        )

    return "\n".join(_walk(text, figure)) + "\n"


def with_sources(text: str, sources: Mapping[Image, str]) -> str:
    """`text` with each of its image lines' references `sources` names
    replaced, and nothing else changed (line endings included)."""
    parts = _LINE_END.split(text)  # lines at even indices, their endings between
    for image, src in sources.items():
        line = parts[2 * image.line]
        start = len(line) - image.tail
        assert line[start:start + len(image.src)] == image.src, image
        parts[2 * image.line] = line[:start] + src + line[start + len(image.src):]
    return "".join(parts)


def _walk(text: str, figure: Callable[[Image], str],
          diagram: Callable[[Diagram], object] = lambda found: None,
          live: Callable[[str, str, int, int], str] = widgets.fence) -> list[str]:
    lines = text.split("\n")
    fenced = False
    for i, line in enumerate(lines):
        if line.startswith("```"):
            fenced = not fenced
        elif not fenced and i and line.startswith(CUT[1:]):
            # A heading inside a fence is literal content, including a
            # JavaScript template literal in an inlined live document.
            lines = lines[:i]
            break
    return _convert(lines, list(range(len(lines))), figure, [0], set(), diagram, live)


def _link(m: re.Match) -> str:
    if m.group(1) is None:  # a code element or image reference: no link
        return m.group(0)
    target = html.unescape(m.group(2))
    if not _LINK_TARGET.match(target):
        return m.group(0)
    # `*` as a reference, so bold cannot reach into the attribute.
    href = html.escape(target).replace("*", "&#42;")
    return f'<a href="{href}">{m.group(1)}</a>'


def _reference_end(text: str, at: int) -> int:
    """Where the reference target starting at `at`, just after its `(`, ends:
    after the `)` that pairs that `(`, or with none, at the next whitespace
    or `<`."""
    depth = 1
    for at in range(at, len(text)):
        character = text[at]
        if character.isspace() or character == "<":
            return at
        if character == "(":
            depth += 1
        elif character == ")":
            depth -= 1
            if not depth:
                return at + 1
    return len(text)


def _bare_urls(text: str) -> str:
    """`text` with its bare URLs drawn as links."""
    parts = []
    at = 0
    while m := _BARE_URL.search(text, at):
        if m.group(2) is not None:
            parts += [text[at:m.start()], _bare_url(m)]
            at = m.end()
        else:  # a code element, a link or a reference, kept whole
            end = m.end() if m.group(1) is None else _reference_end(text, m.end())
            parts.append(text[at:end])
            at = end
    parts.append(text[at:])
    return "".join(parts)


def _bare_url(m: re.Match) -> str:
    url = html.unescape(m.group(2))
    # Inside a bold, the URL ends at its first `**`, which closes the bold:
    # one is open when the emphasis pass, given the text before the URL and
    # a character and `**` in its place, closes a bold at that `**`.
    in_bold = "**" in url and _emphasis(m.string[:m.start()] + "x**").endswith("</strong>")
    end = url.find("**") if in_bold else len(url)
    while end:
        last = url[end - 1]
        opening = _URL_PAIRS.get(last)
        if last in _URL_TRAIL or (
            opening and url.count(opening, 0, end) < url.count(last, 0, end)
        ):
            end -= 1
        else:
            break
    url, tail = url[:end], url[end:]
    if len(url) <= url.index("//") + 2:  # nothing after `//`
        return m.group(0)
    # `*` as a reference, so bold cannot reach into the attribute or the text.
    href = html.escape(url).replace("*", "&#42;")
    text = html.escape(url, quote=False).replace("*", "&#42;")
    return f'<a href="{href}">{text}</a>{html.escape(tail, quote=False)}'


def _emphasis(text: str) -> str:
    """`text` with its bold and italic drawn, each inside the other too.

    An opener with no closer stops at the first stray `*` after it, so
    unclosed stars convert in linear time."""
    parts = []
    at = pos = 0
    while m := _MARKUP.search(text, pos):
        pos = m.end()
        if m.group() != "*":  # a code element or a link tag, kept as is
            continue
        start = m.start()
        found, tag = _BOLD.match(text, start), "strong"
        # No italic opens on the second `*` of a `**` left as text, so a
        # bold refused for a stray `*`, as in `**src/*.py**`, stays whole.
        if not found and not (start > at and text[start - 1] == "*"):
            found, tag = _ITALIC.match(text, start), "em"
        if found:
            parts += [text[at:start], f"<{tag}>{_emphasis(found.group(1))}</{tag}>"]
            at = pos = found.end()
    parts.append(text[at:])
    return "".join(parts)


def _inline(text: str) -> str:
    text = html.escape(text, quote=False)
    text = re.sub(r"`([^`]+)`", r"<code>\1</code>", text)
    text = _LINK.sub(_link, text)
    text = _bare_urls(text)
    return _emphasis(text)


def _render_list(block: list[str]) -> str:
    """`block`'s lines as nested <ul>/<ol>: an item indented deeper than the
    one above it opens a list inside that item."""
    root: dict = {"children": []}
    stack: list[tuple[int, dict]] = [(-1, root)]  # (indent, node)
    for line in block:
        m = _ITEM.match(line)
        if not m:  # an indented continuation of the last item
            stack[-1][1]["text"] += " " + line.strip()
            continue
        indent, marker, text = len(m.group(1)), m.group(2), m.group(3)
        while len(stack) > 1 and stack[-1][0] >= indent:
            stack.pop()
        item = {"text": text, "ordered": marker[0].isdigit(), "children": []}
        stack[-1][1]["children"].append(item)
        stack.append((indent, item))

    def emit(items: list[dict]) -> str:
        if not items:
            return ""
        tag = "ol" if items[0]["ordered"] else "ul"
        inner = "".join(
            f"<li>{_inline(x['text'])}{emit(x['children'])}</li>" for x in items
        )
        return f"<{tag}>{inner}</{tag}>"

    return emit(root["children"])


def _spot_id(ident: str, line: int, taken: set[str]) -> str:
    """A `mermaid id=` fence's id, escaped for its attribute; RuntimeError,
    naming the fence's line, for one not of SPOT_ID or named before."""
    if not SPOT_ID.fullmatch(ident):
        raise RuntimeError(f"diagram {ident} at line {line}: an id is letters, digits, - and _; "
                           "nothing written")
    if ident in taken:
        raise RuntimeError(f"diagram {ident} at line {line}: another diagram has that id; "
                           "nothing written")
    taken.add(ident)
    return ident


def _convert(lines: list[str], numbers: list[int], figure: Callable[[Image], str],
             live_count: list[int], spot_ids: set[str],
             diagram: Callable[[Diagram], object],
             live: Callable[[str, str, int, int], str]) -> list[str]:
    """Body HTML blocks for markdown `lines`, whose indices in the source are
    `numbers`; a blockquote's inner lines go through the same conversion, so
    code blocks, lists, tables and images work inside. `figure` draws an
    image line; spot_ids holds the diagram ids fences named so far; `diagram`
    is told each diagram fence, and `live` draws a live block."""
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("# "):
            i += 1
            continue
        if _QUOTE.match(line):
            inner, inner_numbers = [], []
            while i < len(lines) and _QUOTE.match(lines[i]):
                inner.append(re.sub(r"^ {0,3}> ?", "", lines[i]))
                inner_numbers.append(numbers[i])
                i += 1
            blocks = _convert(inner, inner_numbers, figure, live_count, spot_ids, diagram, live)
            out.append("<blockquote>" + "\n".join(blocks) + "</blockquote>")
            continue
        image = _IMAGE.fullmatch(line)
        if image:
            out.append(figure(Image(numbers[i], image.group(1), image.group(2),
                                    len(line) - image.start(2))))
            i += 1
            continue
        if line.startswith("```"):
            fence_line = numbers[i] + 1
            lang = line[3:].strip()
            code = []
            i += 1
            start = i
            while i < len(lines) and not lines[i].startswith("```"):
                code.append(lines[i])
                i += 1
            i += 1  # the closing fence
            words = lang.split()
            if words[:2] == ["html", "live"]:
                live_count[0] += 1
                out.append(live(lang, "\n".join(code) + "\n", fence_line, live_count[0]))
                continue
            if words and words[0] == "calltree":
                out.append(render(code, words[1:]))
                continue
            text = html.escape("\n".join(code), quote=False)
            if words[:1] == ["mermaid"] and len(words) == 2 and words[1].startswith("id="):
                ident = _spot_id(words[1][3:], fence_line, spot_ids)
                out.append(f'<pre class="mermaid" data-spot="{ident}">{text}</pre>')
            elif lang == "mermaid":
                out.append(f'<pre class="mermaid">{text}</pre>')
            else:
                out.append(f"<pre><code>{text}</code></pre>")
                continue
            diagram(Diagram(tuple(code), tuple(numbers[start:start + len(code)])))
            continue
        if line.startswith("## "):
            out.append(f"<h2>{_inline(line[3:])}</h2>")
            i += 1
            continue
        if line.startswith("### "):
            out.append(f"<h3>{_inline(line[4:])}</h3>")
            i += 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip("|").split("|")]
                if not all(_SEPARATOR_CELL.fullmatch(c) for c in cells):
                    rows.append(cells)
                i += 1
            th = "".join(f"<th>{_inline(c)}</th>" for c in rows[0])
            body = "".join(
                "<tr>" + "".join(f"<td>{_inline(c)}</td>" for c in r) + "</tr>"
                for r in rows[1:]
            )
            out.append(f"<table><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table>")
            continue
        if _LIST_START.match(line):
            # A list runs over its items and every indented line under them:
            # an indented item nests inside the item above it, and indented
            # plain text continues that item.
            block = []
            while i < len(lines) and (
                _ITEM.match(lines[i])
                or (lines[i].startswith(" ") and lines[i].strip() and not _QUOTE.match(lines[i]))
            ):
                block.append(lines[i])
                i += 1
            out.append(_render_list(block))
            continue
        if not line.strip():
            i += 1
            continue
        para = []
        while (
            i < len(lines)
            and lines[i].strip()
            and not _QUOTE.match(lines[i])
            and not _PARA_BREAK.match(lines[i])
            and not _IMAGE.fullmatch(lines[i])
        ):
            para.append(lines[i])
            i += 1
        if not para:
            # A line such as `#### x` or `#tag` matches no block above and
            # stops a paragraph; the reference loops forever on it, so it is
            # taken as a paragraph of its own instead.
            para.append(line)
            i += 1
        out.append(f"<p>{_inline(' '.join(para))}</p>")
    return out
