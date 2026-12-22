# Publishing pages

For people publishing pages: rendering a page from markdown or HTML,
publishing it with its images, the manifest and the index, decision tables
for the maintainer, what a page may run, and the template and theme every
page is drawn with. What readers do on a page is in
[Reading and answering pages](comments.md); the site that serves it is in
[Operating the site](operating.md). Back to the [README](../README.md).

## Usage

```sh
pip install -e .
lotuspod render \
  --name ep-001 \
  --title "Opening the Pond" \
  --episode 1 \
  --summary "Why we started Lotuspod." \
  --body "<p>Hello from the pond.</p>"
```

This writes `artifacts/ep-001.html` (and copies `lotuspod.css` beside it), using
today's date unless `--date` is given. Open the file in a browser to view it.

The `lotuspod` command is the installed console script. From a bare checkout —
no install — the same CLI runs as a module: `PYTHONPATH=src python3 -m lotuspod
render ...`.

`lotuspod pages` works on every page at once: `pages migrate` keeps the body
of each page that has no source, `pages diff` lists the pages a render from
the kept source now gives differently, and `pages stale` lists the pages
linking a GitHub pull request that merged or closed since they were last
published ([Operating](operating.md#which-pages-a-merge-has-overtaken)).

Pass `--hidden` to mark an artifact not visible: it carries a
`lotuspod:visible: false` flag and is excluded from `manifest.json` and
`index.html`. Re-render without `--hidden` to publish it.

When the body has two or more `<h2>` sections, render gives each one a slug id
taken from its heading text (`<h2>Deep Dive</h2>` -> `id="deep-dive"`, repeats deduped
as `deep-dive-2`), so section links stay the same every time a page is
re-rendered. A heading that already carries an `id` keeps it.

Those sections also become the page's own outline: one
`<nav class="artifact-outline">` list of section links, placed above the body
in the markup. The theme gives it two roles from that single list — on a wide
page it is a small handle in the left gutter, sticky below the title bar, and
the body takes the width a rail would have. Hovering the handle, giving it
keyboard focus or tapping it opens the list over the margin without moving the
body; Escape closes it. A pin in the open list keeps the outline as a sticky
rail beside the reading column instead (a full-width table then stops at the
rail rather than running under it), remembered per browser. On a narrow page it
is a disclosure card above the prose. The markup ships collapsed, so a phone
gets the article first and the outline on request. No second copy of the links:
the layout is a container query away; the page script adds the pin, and
Escape and a tap opening or closing the handle.

Pass `--no-outline` to skip the ids and the outline list entirely.

A page with an outline folds each section under its heading, as on Wikipedia.
Render wraps everything from just after each section's `<h2>` to the next one
(or the end of the body) in one `<div class="artifact-section-body">` whose
`data-section` is the heading's id, after the comment boxes are placed, so a
section's box and decision forms fold with it; the intro before the first
`<h2>` is never wrapped. Render stamps content digests on the header (including
the day it shows as updated, but not the publish time, so the same source
published twice stamps the same digest), outline, each section (heading plus
content, including boxes and forms), and reference cards; the body's intro
digest covers the prose before the first wrapped heading, or the whole body
when no sections are wrapped.
These stamps describe render's markup before scripts change it and are not yet
read by the browser. The page script then turns each heading's text into a
button with a caret: pressing it hides the section (`hidden="until-found"`)
and pressing it again shows it. Everything starts open; the page remembers in
the browser's `localStorage` which sections the reader folded, and a "Collapse
all" / "Expand all" control in the outline folds or opens them all. A folded
heading ends in a quiet mark of what waits in its section, part of its
button's name: "2 new" counts the comments and replies drawn into the
section's box while it was folded (after a reload, every thread already in a
folded section, since the page keeps no record of what was seen), "1 to
answer" its decision questions with no saved answer once the page has read
the answers, and both read "1 new · 1 to answer". Opening the section, however
it is opened, clears the new count; an open section has no mark. Find in
page, a text fragment, a link to a section (the outline's included) and
printing open what they need. Without the script every section shows. A body
whose section headings are not all direct children of the body (each inside
its own `<section>`, say), or with no outline, is left exactly as written;
pages published before folding stay open until republished.

A body may carry diagrams as Mermaid source in a `<pre class="mermaid">` block:

```html
<pre class="mermaid">
flowchart LR
  a --> b
</pre>
```

When the body holds such a block, the page ends with one module script that
imports a pinned Mermaid 11 from jsDelivr and draws every block in the lotus
palette, built from `tokens.json` (surface fills, lavender lines and borders,
pale lavender labels in the mono font on the night background). The text inside
the block is left exactly as written, since Mermaid reads it verbatim; before
the script runs, or without scripting, it reads as a code block. A body with no
diagram block ships no script and no CDN reference at all.

Mermaid reads a node label as markdown, and draws one that starts like a list
item as "Unsupported markdown: list" instead of the label. Publishing a
markdown page prints a warning on standard error for each such node label of
a `flowchart` or `graph` diagram in a `mermaid` fence, quoted or not, in any
bracket shape: after any leading spaces, 1 to 9 digits and then `.` or `)`,
or one of `-`, `*` and `+`, followed by a space or the label's end. The page
still publishes, its diagram as written:

```text
warning: plan: line 5: diagram label "1. Timeline" will show as "Unsupported markdown: list"; try "1 · Timeline"
```

The line is the label's in the source file; over ssh, a diagram after an
`html live file=` fence is named by its line once that file is inlined. A
bullet's suggestion is the label without its marker. `1.Timeline`, `-item` and
`3.5 MB` draw as written and get no warning. Edge labels, subgraph titles,
other diagrams and HTML pages are not checked.

Render gives each diagram, and each `/media/` image in a figure, the id and
hash a comment on a spot of it keeps (`data-spot` and `data-spot-hash` on its
start tag, nothing else changed; see [Comments](comments.md#answers-and-comments)), and a visible
publish keeps each one's hashes in `NAME.targets.json` beside the page, which
serve never answers.

The same script registers Mermaid's ELK layout (`@mermaid-js/layout-elk`
0.2.3), which it loads only when a diagram asks for it, so a diagram without
the opt-in draws even if ELK cannot load. Diagrams use Mermaid's default
layout unless they opt in. To opt in,
make the diagram's first line an init line that asks for `elk`. ELK keeps
lanes drawn as subgraphs in their own boxes and routes the arrows between them
in straight channels. Node cards, the Expand view and status colors work as
on any other diagram:

```html
<pre class="mermaid">
%%{init: {"layout": "elk"}}%%
flowchart LR
  subgraph docs [Docs]
    a[Draft] --> b[Review]
  end
  subgraph code [Code]
    c[Build] --> d[Ship]
  end
  a --> c
  b --> d
</pre>
```

A page with a diagram block also loads the page script. Once Mermaid has
drawn a diagram, an Expand button sits in its top right corner, shown while
the pointer is over the diagram or the button has keyboard focus. The button
stays in the corner as a wide diagram scrolls sideways. It opens the
diagram in a view that fills the window, with a top bar naming the nearest
heading before the diagram (else the page title), zoom out (−), the zoom in
percent, zoom in (+), Fit and ✕. Drag the diagram, scroll with two fingers or
press the arrow keys to move it; pinch, ctrl+scroll, the buttons or the `+`
and `-` keys zoom it, from 25% to 400%, where 100% is Mermaid's own size. Fit,
`0` or `F` shows it whole again, as it opens. Esc or ✕ puts it back on the
page and the focus back on its Expand button. A flowchart's node cards (below)
work in the view as on the page, and on a touch screen, where the Expand button
is always shown, one finger drags the diagram and two pinch to zoom about the
point between them. Without scripting, and on an old version, the diagram
stays as it is on the page. A page open when it is published again draws a
changed diagram in place, with its Expand button, without a reload; a section
whose diagram is open in the view is held back, under "This section changed"
and an Update button, until the reader updates it.

A flowchart (source starting `flowchart` or `graph`) can be followed by a
Nodes table, which the page script turns into a card for each box. Put an
`h3` or `h4` whose text is exactly `Nodes` straight after the diagram, and a
table straight after that, with only whitespace between them; in markdown,
that is a `mermaid` fence, a `### Nodes` line and a pipe table (a `####`
line is drawn as a paragraph, so it does not count). The table's first
column holds Mermaid node ids (`[A-Za-z0-9_-]+`); the other columns are
free, except that a column headed `Status` (any case) also colors its box:
`merged` (mint), `open` (amber, in review), `ready` (dashed lavender, can
start now) or `waiting` (a faint border). A box styled in Mermaid itself,
with `style ID ...`, `class ID NAME` or `ID:::NAME`, keeps that look and takes
no status color; it is still a button with its card. For example:

```markdown
### Nodes

| Node | Title | Status | PR |
|---|---|---|---|
| A | Mark the table at render | merged | [#11](https://example.com/pull/11) |
| B | Open a card for each box | open | |
```

Render only marks the diagram, heading, table and rows with attributes. Once
Mermaid has drawn the diagram, each listed box is a button: a click, Enter or
Space opens one card beside it with the box's label, its row's other columns,
the row's first link, and what it waits for and unblocks, read from the
diagram's own arrows and named by the boxes' labels (or their ids when a label
is empty). ✕, Esc or a click outside closes it. The open card's
box, or a hovered or focused one, has its arrows drawn in cyan above the
boxes while the rest dim. The heading and table are hidden only when every
row names a box the diagram draws; otherwise they stay, and the boxes that
matched still get cards. Without scripting the page shows the heading and
table as written. A republished diagram's boxes get their cards from its new
table in place, and the old diagram's boxes are let go. Mermaid's `click`
directive is not used: it needs the `loose` security level, and the page keeps
Mermaid's default, `strict`.

Pass `--variant report` for a long technical report. The page keeps the same
markup with one class more, `artifact--report` on the `main` element, and the
theme switches on a denser reading surface behind it: 14px body on a wider
measure, the header flattened to a hairline, inline code that wraps anywhere,
tables laid out as tables at the reading column's width instead of scrolling,
and the outline rail on the left of the prose on a wide page. The default,
`--variant article`, stamps nothing, so a page rendered without the flag is
byte-identical to one rendered before the variant existed.

### From markdown

`--markdown PATH` renders the page straight from a markdown file instead of an
HTML `--body` (the two cannot be combined); `--markdown -` reads standard
input. The file is read inside the process, so a body of any size gets through
without meeting the command-line length limit.

```sh
lotuspod render --name ep-002 --title "Under the Leaves" --markdown ep-002.md
```

The converter (`lotuspod.features.publish.markdown.to_body`) takes a small subset of markdown:

- `##` and `###` headings, and paragraphs; every `# ` line is dropped, since
  the title is passed with `--title`.
- `-` and `1.` lists, nested by indentation; indented plain text under an item
  continues it.
- `>` blockquotes, converted like the page itself, so fences, lists and tables
  work inside them.
- Pipe tables: the first row is the header, and the dashed separator row is
  dropped.
- Code spans in backticks, `**bold**` and `*italic*`, each inside the other
  too. Italic follows the comment rules: a `*` opens it only before a
  character that is neither a space nor a `*`, and closes it only after one,
  so `2 * 3 * 4` stays as typed; a `*` before `.` or `/` never opens it, so
  file patterns such as `*.jsonl` and `src/*/a/*.py` keep their stars, and
  `_` is always text. Bold holds a `*` only in a whole italic inside it, so
  `**/*.py and **/*.ts` stays as typed too; italic also holds a `*` that can
  neither open nor close it, as in `*5 * 3 = 15*`.
- Fenced code: a `mermaid` fence becomes a `<pre class="mermaid">` diagram
  block, a `calltree` fence a static call tree, and any other fence a
  `<pre><code>` block. A `mermaid id=NAME` fence names its diagram: its `pre`
  carries `data-spot="NAME"`, the id a comment on a spot of it keeps across
  republishes. NAME is letters, digits, `-` and `_`, and no other fence of the
  page may name it; else publish refuses the page, naming the fence's line,
  and writes nothing.
- Images: a line that is only `![ALT](SRC)`, at the top level or in a
  blockquote, becomes a figure - a lazy `img` with the image's width and
  height, inside a link to the full image - and stops a paragraph. The
  stylesheet caps it at the column's width, its height following, so its box
  is reserved before the bytes arrive. One inside a code fence, a paragraph
  line, a list item or a table cell stays text; there are no titles and no
  `srcset`.
- Links: `[TEXT](TARGET)` becomes a link when TARGET is an `http://` or
  `https://` URL, a `#anchor`, or a relative path such as `other.md#part`
  (one that does not start with `//` and has no `:` before its first `/`,
  `?` or `#`). Any other target - `javascript:`, `data:`, `mailto:` or any
  other scheme - stays text, as does a link inside a code span or a fence.
  `.md` targets are kept as written, not rewritten to page names.
- Bare URLs: an `http://` or `https://` URL (any case) written as plain text,
  not after a letter, digit or `/`, becomes a link to itself. It runs to the
  next space, `<`, `>`, `"` or backtick; a trailing `.`, `,`, `;` or `:` is
  left out of it, and so is a trailing `)` or `]` without its partner in the
  URL, so `(see https://example.com/a).` links `https://example.com/a` while
  `https://en.wikipedia.org/wiki/Pond_(water)` keeps its `)`. Stars stay in
  it, but inside bold opened before it, it ends at its first `**`, so bold
  around a URL closes outside it. One in a code span, a fence, a link (a
  refused one included) or an image reference is not linked again.

A `calltree` fence takes tree guides or spaces, an optional `+` (new) or `~`
(changed) marker followed by whitespace, a name without spaces, and `PATH:LINE`:

```calltree repo=wevial/lotuspod sha=43b4187
~ publish() src/cli.py:10
└─ + render() src/calltree.py:18
```

The optional `repo=OWNER/NAME` and `sha=COMMIT` words can appear in either
order. With both a valid GitHub repository and a commit of 7–40 hex
characters (0–9, a–f), file:line chips link to source lines; otherwise they are
plain chips. A summary counts changed and new functions and distinct files, and
a legend explains the markers and dimmed context rows. A line that doesn't parse shows as text.
With the page script, a caret folds any function with calls under it, and the
folded row counts what it hides ("5 inside · 1 changed · 3 new"); Fold all
folds every level under the roots, and Open all opens them again. Without
scripts the tree shows in full.

Images, links, bare URLs, italic and calltree fences are Lotuspod's own, outside
the subset its reference converter takes. Everything from a
`## Concrete commands` heading on is left out of the page, which keeps
host-only commands off published pages. Reference-style links and task lists are not converted.

With the page script, a link in the page body - from markdown or HTML alike,
and not naming a `target` of its own - opens in the same tab when it points
at the page's own site (a relative path, an `#anchor` or an absolute URL on
the same origin), and in a new tab, with `rel="noopener noreferrer"`, when
it points anywhere else. The site's address is only known in the browser,
so this is set as the page loads, not written into the HTML; a page whose
body holds any link always loads the page script for it.

`render --markdown` draws an image only from a media URL (`/media/NAME`, an
image `publish` has stored; see [Images](#images)) and refuses any other
reference, naming `publish`, which is what stores a file beside the source.

## Publish a page

`lotuspod publish SOURCE` puts a page on the site in one step: it renders the
page, keeps its source beside it, rebuilds `manifest.json` and `index.html`,
and, when the output directory is the top of its own git repository, makes
one commit, `publish NAME`, and pushes it - where `render`, `manifest` and
`index` run one by one commit once each.

```sh
lotuspod publish pond-plan.md --date 2026-09-01 --summary "Water plan"
lotuspod publish garden.html
lotuspod publish - --format markdown --name pond < pond.md
```

`SOURCE` is a `.md` or `.markdown` page (converted as above), an `.html` or
`.htm` page body (used as given), or `-` for standard input with `--format
markdown|html` and `--name`. The page name defaults to the file name up to its
first dot. The title is the first `# ` line of a markdown page, or the text of
the first `<h1>` of an HTML one (which is taken out of the body, so the page
does not show it twice); `--title` overrides both, and a page with no title is
refused. An HTML body gets the same section ids and outline as a markdown one.

`--live` publishes a whole HTML document, such as a mock-up, as a page that
is one live block, and `--notes` adds markdown below it: see
[Whole HTML pages](#whole-html-pages).

The source is kept byte for byte as `NAME.md`, or `NAME.body.html` for an HTML
body. Both are sources, not pages: the manifest and the index leave them out,
and serve never answers for them.

Republishing a page keeps its date, summary and treatment unless `--date`,
`--summary` or `--variant` is given; a new page gets today's date and the
`report` treatment.

```sh
lotuspod publish pond-plan.md --label relos --label holophyte
```

`--label NAME` files the page under a label; repeat it for more. Each name is
lower-cased and must then be letters, digits and hyphens, starting with a
letter or digit, at most 40 characters; a name that is not is refused, naming
it, before anything is written. A name given twice is kept once, in the order
given. The page keeps its labels in a `lotuspod:labels` meta tag, the names
joined by commas (no tag when it has none), and its header's date line ends
with them as tags. A republish without `--label` keeps the page's labels, as
it keeps the summary; `--label` replaces the whole set, and `--no-labels`
clears it, so removing one label means republishing with the ones that stay.
`--label` and `--no-labels` together are a usage error (exit 2). The
responder's republish keeps the labels too.

That date is the page's created date. Every publish also stamps the page with
the time it ran, in UTC to the second (`2026-10-08T17:04:05Z`), in a
`lotuspod:updated` meta tag. The page's header reads "Created 2026-09-01 ·
Updated 2026-10-08", or "Created 2026-09-01" alone while the update falls on
the created day; both show the UTC day. A bare `render` stamps nothing.

When serve's database is there (`--db`, else `lotuspod.sqlite3` beside the
output directory), a republish prints one line to standard error for each
answered decision it reopens: one whose current answer showed as its answer
on the page before (see [Decisions for the maintainer](#decisions-for-the-maintainer))
and no longer does on the page as published, which still asks it:

```text
publish: NAME: QUESTION was answered "ASKED TEXT" (LABEL); this publish asks "NEW TEXT" there, so its card opens again
```

so the agent can keep the question's words, or give a new question its own
number. A question the republish takes off the page prints nothing (the
Answered table keeps it). The line changes nothing: publish writes, commits
and exits 0 as ever. Publish only reads the database for it, and prints
nothing when the database's schema is not this lotuspod's.

A published page takes comments on every section (see [Comments](comments.md#comments));
`--no-comments` leaves the boxes out. `--owner HANDLE --credential FILE`
names the agent or seat that published it, and a republish without `--owner`
keeps the page's owner.

Every published page carries its source's revision - the first 12 hex
characters of the SHA-256 of the kept source - in a `lotuspod:revision` meta
tag, and `publish` prints it. `--expect-revision REV` publishes only when the
page is at `REV` (`none`: only when there is no page yet); otherwise publish
exits 3 with "revision conflict" and writes nothing. Publishes to one
directory take turns under a lock file kept beside the directory (never inside
it), and every file is written under a temporary name and renamed into place,
so a reader never sees half a page.

On a machine other than the writer host, `publish` publishes on the writer
host when a local config file names it. The config is the first of
`$LOTUSPOD_CONFIG`, `$XDG_CONFIG_HOME/lotuspod/config.ini` and
`~/.config/lotuspod/config.ini` that exists; with none, `publish` publishes
here:

```ini
[publish]
host = writer.example
command = lotuspod
out_dir = /srv/lotuspod/artifacts
```

With `host` set, `publish` runs `ssh HOST COMMAND publish --local - --out-dir
OUT_DIR --format FORMAT --name NAME ...` with the source on standard input
(and its images with it; see [Images](#images)); the format and name are
worked out here from the file name, and every
argument after `command` is shell-quoted (`command`, default `lotuspod`, is
used as written); `--owner`, `--credential`, `--db`, each `--label` (as
`--label=NAME`, in order), `--no-labels`, `--no-comments` and `--no-refs` go
along when given (a refs file goes in a source archive; see
[References](#references)), so the credential file and the database named are the writer
host's. `out_dir` is required when `host` is set. The far side's
output passes through and its exit status is `publish`'s, so a revision
conflict still exits 3. `--local` publishes on this machine regardless of the
config, and `--out-dir` without `--local` is refused while a host is set. Keep
the host's address in the local config only, never in this repository.

When a GitHub pull request a page links has merged or closed since the
page's last publish, by the states `lotuspod pages stale` keeps (see
[operating.md](operating.md#which-pages-a-merge-has-overtaken)), serve ends
the page's header line, after its Updated date and before its labels, in
"may be out of date · 3 linked PRs merged since" (or "1 linked PR closed
since", or "2 merged, 1 closed since"), in a `span.artifact-stale` whose
`title` names the pull requests, `owner/repo#N` comma-separated. It compares
with the manifest's `updated`, as `pages stale` does, and marks no archived
page, which `pages stale` never lists. Publishing the page again takes the
mark off. Only serve draws it, from the stored
states: `render`, `publish`, the published `NAME.html`, `manifest.json`,
`pages diff` and an earlier version (`?version=`) carry none, and an open
page shows a change after a reload.

### Images

A markdown page shows images (see [From markdown](#from-markdown)), and an
HTML page body shows them with ordinary `img` elements:

```markdown
![Pump chart](./chart.png)
![Fish](photos/fish.jpg)
```

```html
<img src="chart.png" alt="Pump chart">
<img src="photos/fish.jpg" alt="Fish" width="40" height="30">
```

`publish` reads each image a page references relative to its source file's
directory - or to `--base DIR` when given - and checks every one before
anything is written. A source on standard input has no directory of its own:
one with a local image reference needs `--base`, and is refused naming
`--base` without it:

```sh
lotuspod publish - --format markdown --name pond --base ~/notes < ~/notes/pond.md
```

An image is accepted only when its first bytes are a PNG, JPEG, WebP
or GIF and its extension (`.png`, `.jpg` or `.jpeg`, `.webp`, `.gif`) names
that same type, and only within the size cap. Under the publish lock each is
stored in `lotuspod-media/` beside the artifacts directory, as the lower-case
hex SHA-256 of its bytes plus its type's extension (so one image stored twice
is one file), and each reference is rewritten to that media URL, in the page
and in the kept `NAME.md` or `NAME.body.html` alike - so a republish of the
kept source (an agent's pull, edit and publish) needs no local files. The media directory is
never inside the artifacts directory, which publish commits whole: no image
reaches the artifacts repository. The page draws each image at its intrinsic
width and height, read from the file's header; a JPEG whose EXIF orientation
turns it a quarter has the two swapped, as browsers draw it.

In an HTML source only the `img` elements' attributes change: `src` becomes
the media URL, and an `img` with a media URL gets `loading="lazy"` when it
has no `loading`, and its intrinsic `width` and `height` when it has neither
(an author's own are kept). Everything else stays as written, and the kept
`NAME.body.html` is the source so rewritten.

Over ssh, the images are read and checked on the sending machine, and the
references rewritten there. When at least one image is to be sent, the far
command gains `--source-archive` and standard input is one uncompressed POSIX
tar (`tar -tvf` lists it): a member `source`, the rewritten source, and one
member `media/NAME` per image, under its stored name. A page with no image to
send - none at all, or only media URLs - goes as its bytes with no
`--source-archive`, as before. `--base` is read on the sending machine and
never sent. The writer host trusts nothing in the archive: it reads it as a
stream and extracts nothing by name, takes only regular files named `source`
(once), `refs.json` (once) or `media/` and a stored name, and checks each image again - its
SHA-256 must be its name, its type the one its extension names, its size
within the writer host's own `max_image_bytes` (read from its header before
its bytes), and the source must refer to it; and every media URL in the
source must be in the archive or already stored. A link, a directory, any
other name, a repeated name, a PAX or GNU extension header, or an archive
cut short is refused the same way, naming the member.

The cap is 10 MiB unless the config sets another:

```ini
[media]
max_image_bytes = 10485760
```

A reference is either a path inside the source's directory or a media URL
naming an image already stored. Anything else makes `publish` exit 1 with one
line naming the reference and why, writing nothing - no page, no kept
source, no media file, no commit:

- a missing file, or one that is not a regular file;
- SVG (it can carry script), any other type, an extension naming another
  type than the file holds, a file cut short, or one over the cap;
- a path that climbs out of the source's directory or is absolute, including
  a symbolic link that points outside it;
- a remote or inline image (`https:`, `http:`, `data:`, `//host`): the page
  policy's `img-src 'self' data:` would block it in the reader's browser, and
  readers' browsers never fetch third-party URLs from behind the Access gate;
- a local file referenced from a source on standard input without `--base`;
- a `srcset` on an `img` or `source` element, which would name images
  publish never sees;
- a media URL naming no stored image.

Over ssh, a reference refused on the sending machine is refused before ssh
runs. Media in `backup` and `restore`, CSS `url()` in an HTML source and
`picture` without `srcset` are not handled yet.

### References

A page that names tickets and pull requests can show a card for each:

```sh
lotuspod publish plan.md --refs refs.json
```

`--refs FILE` reads the details of the tickets and pull requests the page
names from a JSON file the publisher writes, however it can - from a board
and `gh`, say. Lotuspod looks nothing up itself and makes no network call:

```json
{"refs": {
  "HOLO-175": {
    "title": "Story follow-ups become proposals",
    "project": "Holophyte",
    "status": "In review",
    "tone": "review",
    "pr": {"text": "PR #475 on GitHub", "href": "https://example.com/pr/475"},
    "board": {"text": "HOLO-175 on the board", "href": "https://example.com/board/HOLO-175"}
  }
}}
```

The file is one object with one field, `refs`, mapping each KEY to an ENTRY:

- A KEY is a ticket key, `[A-Z][A-Z0-9]*-[0-9]+` (`HOLO-175`), or a pull
  request, `#N` or `REPO#N` with REPO matching `[a-z0-9][a-z0-9._-]*`
  (`#2266`, `relos#2266`). Which repository a bare `#N` names is the
  publisher's to decide.
- An ENTRY has `title` (required, at most 200 characters), and may have
  `project`, `status` and `summary` (text of at most 60, 40 and 400
  characters), `tone` (`merged`, `review`, `progress` or `waiting`, the
  default, which colours the status chip mint, amber, orchid or, for
  `waiting`, muted lavender text in a hairline border),
  `updated` (an ISO 8601 time), and `pr` and `board`, each `{"text", "href"}`
  with an `http` or `https` href.

A file that is not JSON, or breaks any of these rules - a key or field that
is not one of these included - makes `publish` exit 1 with one line naming the
key and the field, writing nothing.

Each whole-word mention of a key the file holds in the page's text becomes a
button: not one after a letter, digit, `_`, `-`, `/` or `#`, or before a
letter, digit or `_`, and none inside a link, code, a heading, a summary, a
button or a form (a decision's text included). The rest of the body stays
byte for byte as written. One card per key the page names is written after
the body, holding the project and key, the title, the status, when it was
updated, the summary, the PR link (or "No PR yet" for a ticket without one),
the board link, and "As of publish" with the time of this publish. A key the
file has no entry for stays plain text, and an entry the page never names
makes no card. `lotuspod render` takes no refs.

On the page, hovering or focusing a reference shows its card under it; a
click, Enter or Space pins it (with a ✕), a second click unpins it, and Esc,
the ✕ or a click outside closes it. Without the page script a reference reads
as plain text and no card shows. A page open when it is published again
updates its references and their cards in place, without a reload.

Publish keeps the entries the page used, and when they were taken, in
`NAME.refs.json` beside the page, and commits it with the page. A republish
without `--refs` draws the same cards with their as-of time again, as it
keeps the labels; `--no-refs` removes the cards and the file. `--refs` and
`--no-refs` together are a usage error (exit 2). Serve never answers
`NAME.refs.json`.

A visible publish of a page with live blocks adds each block's widget file
hash to `NAME.blocks.json` beside the page, which keeps every hash each block
id has had, and commits it with the page. The comments route takes a thread on
a block at any of them (see [Comments](comments.md#comments)), with or without the
site's git history. Serve never answers `NAME.blocks.json`.

Over ssh, the refs file is read and checked on the sending machine, and goes
as a member `refs.json` of the source archive, after `source`, so a page with
a refs file is sent as an archive even with no image. The writer host takes
that member at most once, as JSON within 1 MiB, and checks it again.

## Archive a page

`lotuspod archive NAME` retires a page that is finished or replaced, and
`lotuspod unarchive NAME` brings it back:

```sh
lotuspod archive pond-plan --superseded-by pond-plan-2
lotuspod unarchive pond-plan
```

An archived page keeps its URL, its versions and its threads; it only leaves
the index's default list, behind its Archived toggle (see [Index](#index)),
and Recent activity. Its state is a record beside it, `NAME.archived.json`,
`{"archivedAt": "2026-10-09T12:00:00Z", "supersededBy": "pond-plan-2"}`
(`supersededBy` null when no page replaces it): committed with the page and
never served, as its refs are. The page itself is not rewritten, so archiving
adds no version, and a republish leaves the record alone: an archived page
stays archived when it is published again.

Under the publish lock, either command checks its arguments, writes or
removes the record, rebuilds `manifest.json` and `index.html`, and makes one
commit, `archive NAME` or `unarchive NAME`, printing "archived NAME" or
"unarchived NAME". It exits 1, with a line ending "nothing written", when
NAME is not a visible page of the directory (a page rendered with `--hidden`
is not), or when `--superseded-by` names a page that is not one, or NAME
itself. Archiving an archived page keeps its `archivedAt`; `--superseded-by`
replaces its successor, and without it the successor stays. Unarchiving a
page that is not archived prints "NAME is not archived", writes nothing and
exits 0.

Both take `--out-dir` and `--local` as publish does: without `--local`, when
the config's `[publish]` section names a `host`, the command runs there over
ssh as `COMMAND archive --local --out-dir=OUT_DIR [--superseded-by=NEXT]
NAME` (or `unarchive`), each argument quoted, and exits with ssh's status;
`--out-dir` with a configured host is refused before ssh. An owner can also
archive a page from the browser, through `/api/archive` (see [Answers and
comments](comments.md#answers-and-comments)): served to one of the `[access]`
owners, a page shows an Archive button, or Unarchive on an archived page, at
the right of its top bar, with a line beside it saying why when a press is
not saved. The top bar is fixed and takes no room in the page, so the page
does not move when the button arrives.

`lotuspod serve` answers an archived page marked as archived, from memory, so
the page file and its versions stay as published. Its head gains `<meta
name="lotuspod:archived" content="STAMP">`, its `main` the class
`artifact--archived`, and right under the title bar a banner (`role="note"`)
reads "Archived 2026-10-09", the day in UTC, and " · superseded by" a link to
the successor's title while serve answers that page; a successor rendered
`--hidden` since is left out. Each decision form's fieldset is disabled, with
the note "Answering is closed: this page is archived." under it. The answer
is always a 200 with `Cache-Control: no-cache`, whatever `If-Modified-Since`
says, so a reload after archiving or unarchiving shows the page as it now is.

Its threads, replies and answers stay readable, but the page takes no new
ones: the comments and answers routes refuse them with 409 `archived` (see
[Answers and comments](comments.md#answers-and-comments)). The page script
shows no "Comment" pill on selected words, disables "Comment on a section",
each "Comment on this section" and each thread's reply toggle, says "Comments
are closed: this page is archived." above the panel's threads, and draws no
review sheet; each decision's Ask is disabled with its fieldset. Resolving and
reopening a thread still work.

A reader in the `[access]` `owners` list gets a button in the page header,
after the date line (and after the chip for a comment on the whole page
under it, when the page has one): "Archive" on a page that is not archived, "Unarchive" on
one that is. Pressing it posts to `/api/archive` and reloads the page; on any
other answer the page stays, and a line beside the button says why. The
button archives with no successor: only `lotuspod archive --superseded-by`
sets one. Signed out, or as any other reader, there is no button, and a page
with no page script (a bare `lotuspod render` with no revision, decisions or
comments) has none either.

## Manifest

Generate `artifacts/manifest.json`, an index of every rendered artifact in a
directory:

```sh
lotuspod manifest            # scans artifacts/ (or pass --out-dir DIR)
```

The manifest is a versioned document:

```json
{
  "version": 2,
  "artifacts": [
    {
      "file": "ep-001.html",
      "title": "Opening the Pond",
      "episode": "1",
      "date": "2026-08-22",
      "summary": "Why we started Lotuspod.",
      "visible": true
    }
  ]
}
```

The schema is uniform: every entry carries exactly `file`, `title`, `episode`,
`date`, `created`, `updated`, `summary`, `visible`, `labels`, `archived` and
`supersededBy`; fields with no value are empty strings, never `null`.
`archived` is the time an archived page was archived and `supersededBy` the
page that replaces it, both "" for a page that is not archived (see [Archive
a page](#archive-a-page)). Beside the keys shown above, an entry
carries `created`, the same value as `date` (the page's first date);
`updated`, for example `"2026-10-08T17:04:05Z"`: the time its last publish
stamped (see [Publish a page](#publish-a-page)); and `labels`, the page's
labels in its order, for example `["relos"]`, or `[]` when it has none. A page published before publish stamped it takes,
when the directory is the top of its own git repository, the time of the
newest commit that touched it, read from one `git log`; anywhere else, or with
no such commit, its created date. Entries are sorted by `updated`, newest
first, with the file name breaking ties.

Visibility is fail-closed: an artifact is listed only when its
`lotuspod:visible` meta flag is present and exactly `true`. Artifacts rendered
with `--hidden`, with a malformed flag value, or without any flag (pre-v2
pages) are excluded — re-render them with this version to publish. The flag
governs listings, and `lotuspod serve` v2 enforces it over HTTP too (hidden
pages 404 even by direct URL); opening the file on disk still works.

## Versions

When the output directory is the top of its own git repository, every
publish is a commit there, so every commit that changed `NAME.html` is a
version of the page. `lotuspod serve` reads them at request time, from one
`git log` over the page and one `git cat-file --batch` for the versions it
has not read before; nothing new is stored. Only versions whose own
`lotuspod:visible` was true are listed, newest first, at most 200. A
directory that is not the top of its own repository has none.

A published page's header ends its date line in a "Versions · N" link to
`#versions`, which shows the page's versions in place of its body: each with
its date and time, a note under it saying which sections it changed from the
version before ("Beta changed; Delta added", or "new version" when none did;
"First version" on the first), the current one marked "current", and each
with a "View" link: the current one's to the page, every other's to that
version. A click anywhere on a row follows its link, a middle or
Cmd/Ctrl-click opening it in a new tab, and the link stays the row's one stop
for Tab. The list shows 20, and "Show older versions" shows 20 more. A
page with one version says "This is the only version.", and one in a
directory that is not a repository shows "Versions · 0" and says "This page
has no versions yet." The page asks
`GET /api/versions?page=NAME` (see [Reading and answering
pages](comments.md#answers-and-comments)) once as it loads; when it answers
anything but 200, as on the demo, there is no link and no view.

"View" opens `NAME.html?version=COMMIT`, that version read-only, for a
reader whose Access assertion verifies as on `/api`. It answers 404 unless
the page is served now and COMMIT, its 40 hex characters, is one of the
page's listed versions, so it never reads another file. The version is
served as it was published, under a banner saying it is an earlier version,
from when, and how many versions behind the current one it is, with links
"All versions" and "Back to current". Its decision forms are disabled, its
comment boxes hidden, and a `Content-Security-Policy` header of
`frame-ancestors 'none'; form-action 'none'; base-uri 'none'; script-src
'nonce-NONCE'`, with a fresh NONCE made for each answer, keeps its forms and
every other script it carries, a Mermaid diagram's and the page script
included, from running: comments and answers stay on the current page. Of
the page's own scripts, an earlier version keeps only today's theme head and,
when the version holds a live block, today's widget bridge, each matched
whole against the text the package writes now (never the old commit's) and
allowed by its sha256 hash in `script-src`. Each is kept only in the head,
where the template writes it; a copy in the page's body is removed, and the
bridge's hash is added only when the head holds the bridge. So the version's
live block follows the theme switch, sizes its frame to its content and offers Expand and Pause, but
no Comment. A version answered from its published file, because it cannot be
rendered, keeps none of its own scripts, its stored theme head included:
serve puts today's theme head at the end of its head instead, never the
widget bridge, and allows it by its hash both in `script-src` beside the
nonce and in the file's own policy meta tag, whose `script-src` becomes
`'self'` and that hash alone. The one script serve adds,
before `</body>` with that nonce, is the site's old-version script,
`lotuspod-old-version.js`; no script in the page itself carries the nonce,
and none can guess it. It is sent
with `Cache-Control: private, no-store`. Any other query on a page is served
as the page.

That script gives the banner a version menu, which the current page's header
does not have: a "Choose a version ▾" button before "All versions" whose
menu lists the versions newest first, each with its date and time, its
summary on one line, and "current" or "viewing" where those apply, then
"See all versions". The current one opens the page, any other that version,
and "See all versions" opens `NAME.html#versions`. The arrow keys, Home and
End move through the menu, and Escape, Tab or a click outside closes it. It asks
`GET /api/versions?page=NAME` once as the version loads and posts nothing, so
an old version records no visit and marks no "you last looked"; when the
route answers anything but 200 with a list, or the request fails, the banner
keeps only its two links.

A page the reader last opened at an older revision says what changed since.
The page's post to `/api/seen` answers the revision they opened it at before
(`previous`); when that is not the page's own, the page asks
`GET /api/changes?page=NAME&since=REV`, which compares the newest listed
version carrying that revision with the current one in at most three git
processes. Each version's body is split into sections at its `h2` headings,
known by id, or by the id the outline would give its words when it has none
(a page left with one heading), together with those words, and their text compared with whitespace
collapsed, a block's tags taken as a space and an inline element's as
nothing, so a change to markup alone, such as a line break between two
blocks, words wrapped in `<strong>` or a decision form's version hash, does
not count; text before the first heading, or a body with none, is one
section, "The page text", whose link goes to the start of the body. A renamed heading reads as one section removed and one added.

The page draws no box for it and no tag on its headings: the header runs
straight into the body, and the title bar's "N changed" pill (below) is the
only hint until History is opened. While History shows, in the comments
panel or the bottom sheet, each changed or new section's heading carries a
thin sky rule beside it, as tall as its text, moving no words: in the
gutter where the outline sits beside the text, and on a narrow page, whose
gutter the section's caret fills, between the caret and the words;
the text before the first heading has no heading and no rule. The rules go
when History is closed or another tab is chosen, and for good once "Mark as
seen" is pressed. History's "See all versions" opens the versions view, where
a pane beside the list, headed "DATE → current", DATE being when that
version was published, shows a line diff of the markdown source when both
versions kept `NAME.md`, at most 400 lines and then "More changes not
shown.". A page with no kept source for that version, as one published
before sources were kept, or from HTML, compares by section instead. The
list marks that version "you last looked". The next load is seen at the
page's own revision, so the pill and the rules are gone. A first visit, a
reader signed out, or any failure shows no pill, no rules and no pane.

On a wide window the comments panel also has a History tab (see [The comments
panel](comments.md#the-comments-panel)), once the versions route answers with a
list. It is headed "Since you last looked", with "Mark as seen" beside it
while anything is unseen, and says "You last opened this on DATE · K versions
ago", then one row per section changed, new or removed: its
kind, "Changed", "New" or "Removed", and its name, a link to its section
unless removed. A changed section whose own markdown source changed (both
versions kept `NAME.md`) has "Show the diff", which shows that section's
lines under its row, then "More changes not shown." when they were cut, and
reads "Hide the diff" while they show; an HTML page, or a version without a
kept source, has none. With nothing changed since the last visit the tab
reads "Nothing new since you last looked.", and with changes but no section
listed, "No section's text changed.". Under it, "Versions · N" lists the
newest 10 versions as the versions view does, marked "current" and "you last
looked", and "See all versions" opens `#versions`. "Mark as seen" gives way
to "Nothing new since you last looked." and moves "you last looked" to the
current version for this load only; nothing is posted, as the visit was
recorded when the page loaded. History never opens by itself.

While sections are listed under "Since you last looked" and not marked seen,
the title bar holds a sky "N changed" pill, N counting them, named "N changed
since you last looked: open History", before "Next open" and "N to answer"
when the page asks questions. Pressing it opens the comments panel on
History with the focus on its tab, or the bottom sheet on History where the
window has no room for the panel, Close giving the focus back to the pill.
"Mark as seen" hides it, and so does the next load, the visit being
recorded. On a phone, beside the review sheet's controls, the title bar grows
a second line for Copy link and the theme switch, so the pill keeps its
words. On a page with a comments panel the header's "Versions · N" opens
History too, without changing the address, its "Versions · N" scrolled into
view; a middle or modified click still follows the link. A page with no
comments panel (no comment boxes and no questions) has no History tab: there
the pill and "Versions · N" open `#versions`.

## Index

Build `artifacts/index.html`, a browsable index linking every rendered page:

```sh
lotuspod index               # scans artifacts/ (or pass --out-dir DIR)
```

The listing is a table: one row per page, with its title (linking to the
page) and its labels as small tags under it, when it was updated (the day and
the time of day, in UTC) and created (the day), and summary, as `lotuspod
manifest` records them. Each row names its page in
`data-page`, and a labelled row carries its labels in `data-labels`, joined by
commas. Only fail-closed-visible artifacts are listed
(same rule as `lotuspod manifest`).
Rows arrive newest update first, the file name breaking ties, and are styled
by the lotus theme. Re-running is
safe: `index.html` never lists itself (and is skipped by `lotuspod manifest`
too).

Click a column header to sort by it (a second click reverses; the Updated
column starts sorted newest first, so its first click shows the oldest first.
A date column sorts by its full time, not the day it shows, and rows with a
blank value in the sorted column sink
to the bottom either way), and type in the search box to filter rows down to
those matching the query in any column, labels included.

When at least one listed page has a label, a "Labels ▾" menu sits beside the
search: a checkbox per label, A to Z, each with the number of pages carrying
it. Checking labels keeps the pages carrying any of them, and the search
applies on top; the button reads "Labels (N) ▾" while N are checked, and
Escape or a click outside closes the menu. A line under the filter row then
reads "Showing" and one token per checked label, "relos ✕", which unchecks it.
The count reads "M pages, newest update first" in the arrival order, and "N of
M pages" while filtered; when no row is left, the table gives way to "No pages
match these filters." The table stays one flat list in its sort order.

Served by `lotuspod serve`, the title cell of a page that linked pull
requests have overtaken (see [Publish a page](#publish-a-page)) ends, after
its tags, in a small "may be out of date" (`span.index-stale`, with the same
`title`); the written `index.html` carries none.

An archived page's row (see [Archive a page](#archive-a-page)) carries its
archive time in `data-archived` and is written `hidden`, so the default list
leaves it out with or without the script. When at least one row is archived,
an "Archived · N" toggle sits after the Labels menu, and after the Updated and
Unread toggles when they are there, signed in or not. Pressed, it shows only
the archived rows, the Labels menu, the other toggles and the search still
applying on top, and adds the token "archived ✕" to the "Showing" line, which
releases it. The count leaves archived pages out ("M pages, newest update
first", "N of M pages"); while the toggle is pressed it reads "M archived
pages" or "N of M archived pages". An index with no archived row has no
Archived toggle.

Signed in to `lotuspod serve`, the index asks `/api/seen` (see [Answers and
comments](comments.md#answers-and-comments)) which pages this reader has
opened, and at what revision, once on load and again when the browser brings
the index back from its back-forward cache. A page republished since this
reader last opened it, on any device, gets a small "updated" mark beside its
title; a page they have never opened gets none. An "Updated · N" toggle, N
the marked pages, sits after the Labels menu: pressed (`aria-pressed`), it
keeps only the marked rows and adds the token "updated ✕" to the "Showing"
line, which releases it; the Labels menu and the search still apply on top.
When the route answers anything but 200 (signed out, or the demo site, whose
stand-in answers 404), there are no marks and no toggle.

The listing refreshes in place while the index is open. While it is shown
(no tab active, see [Pods in tabs](#pods-in-tabs)) and the window is seen,
the index reads its own page again every 60 seconds, at once when the window
is seen again, and each time the listing shows again over the tabs; while a
tab is active it reads nothing. When the rows differ from the ones shown, as
after a `lotuspod publish` of a new page or a republish with a new title,
date, summary or labels, the new rows take their place with no reload, and
the marks, the counts and Recent activity are asked again. The search, the
labels checked (a new label listed unchecked, one no row carries any more
dropped), the toggles, the sort, the view and the open tabs stay as the
reader left them, each open tab taking its pod's new title, and focus on a
row's title link stays on that page's link. An index going from no page to
some, or back, loads again.

### Recent activity

Signed in to `lotuspod serve`, the index also asks `/api/activity` (see
[Answers and comments](comments.md#answers-and-comments)) for the last 7 days.
When it answers 200, a "Pages | Recent activity" switch (a group named View,
each button `aria-pressed`) appears after the title, and the index opens on
Pages unless the URL ends `#activity`: no hash (or `#pages`) is Pages, and
pressing Recent activity writes `#activity` (pressing Pages, no hash), in
place without a history entry, so either view can be linked and reloading
keeps it. The open
tabs' fragment (see [Pods in tabs](#pods-in-tabs)) names Pages, or Recent
activity when it ends `&view=activity`; either button rewrites it so, keeping
the tabs. On any other
answer (signed out, or the demo site, whose stand-in answers 404) there is no
switch, and the index is the Pages view, whatever the hash says. An index with
no page gets the switch too, and its controls, only when the route answers; its
Pages view is the "Nothing in the pond yet." line.

Recent activity is the route's pages in its order, by their latest event,
newest first; an archived page has none. Each page's header row holds its title, linking to it, its labels
as tags, its "N new replies to you" from the seen route, and "N events" on the
right; under it, its events, newest first, each with its time (the time of day
for today, else the day and time, in the browser's time zone), a dot colored
for its kind, who did it ("you" for the reader, a version with no owner
"Lotuspod") and what happened:

- "published the page", or "published a new version: SUMMARY" ("published a
  new version" when nothing named changed);
- "commented on “SECTION”", or on the decision's question when it is on one:
  the route names a comment's decision by its id only, so the question's text
  is taken from an answer to it in the feed, else read once from the page
  itself (its section's title, or "a decision", if the page cannot be read);
- "replied to your comment on “SECTION”" in the reader's own thread, else
  "replied in “SECTION”", followed by "· new, to you" while the reply is
  unread, its dot ringed;
- "answered “QUESTION”: LABEL".

Each event's line, after its time and dot, links to where it happened: a
version the route says is the page's `current` one to the page itself, which
shows what changed since the reader last looked; an earlier version to its
read-only old version, `NAME.html?version=COMMIT`; a comment or a reply to
`NAME.html#thread=ID`, ID its thread's first comment; an answer to
`NAME.html#question=ID`, the decision's id. An event missing its commit,
thread or question links to the page. The line keeps its pale lavender, with
no underline until it is pointed at or focused, and a click on it opens the
page in a tab as any link to it does (see [Pods in tabs](#pods-in-tabs)),
except an old version, which loads in the whole window.

A page opened at `#thread=ID` opens that thread once its comments are read:
in the side panel as its highlight would, a resolved one listed with the
resolved threads, else in the popover or the bottom sheet, its replies counted
as read as when the reader opens it by hand. A page opened at `#question=ID`
opens that decision's section if it is folded and scrolls its form to just
under the title bar, once its answers are drawn. Each does so again whenever
the fragment changes, as a link to a pod already open in a tab changes it. A
fragment naming no thread or decision the page has, or a `#thread=` that is
not a number, opens nothing and leaves the page at its top; a page reloaded
keeps where the reader was instead. No heading's slug holds `=`, so neither
fragment ever names a section.

The count reads "N pages with activity in the last D days", or "No activity in
the last D days." When the route says there is older activity, "Show older"
ends the view and loads the 7 days before: a page already listed takes its
older events at the end of its group, and new pages follow the listed ones.
The search, the Labels menu and the Updated and Unread toggles keep one state,
and one "Showing" line, across both views: a page's group is kept when its page
passes the label and toggle tests its row does, and the search matches its
title, labels and events, an unread reply's "new, to you" included. When the filters leave no group, the view reads "No
activity matches these filters." Nothing updates while the index is open; a
reload or "Show older" asks again, and so does coming back to the index from
the browser's back-forward cache, asking as many weeks as the view shows, up to now.

### Pods in tabs

The index also loads the site's index script, `lotuspod-index.js`, which keeps
a strip of open pods above the index header: a "Lotuspod" button, which shows
the listing, then a group named "Open pods" with one tab per open pod. A tab is
the pod's title, read from its listing row (`aria-current="page"` while it is
the active tab), and a ✕ named "Close TITLE"; the pointer anywhere on a tab
lifts the whole tab, ✕ included. The active tab sits on the glow, a lavender
rule under it, its text white and semibold, and the strip scrolls sideways when
it is full. A tab dragged along the strip (on touch, after a short press)
drops where it is released, Escape putting it back, and Alt+Shift+Left or
Right (Option+Shift on a Mac) moves a focused tab one place, announced as
"moved to position N of M"; the new order is kept in the address like any
other.

A plain click (the main button, no modifier key) on a link with no `target`
and no `download`, to `NAME.html` on this site for a page the listing has and
with no `version` query, opens that page in a tab with the link's fragment,
whether the link is in the listing or in a pod already open: just after the
active tab, which it then becomes, or by activating its tab when it is open,
its page moved to the link's fragment, which the page hears as a change of
fragment even when it already holds that one. A Recent activity row's link
(`data-pod-exact`) with no fragment drops the open page's own, so a pod left
on its versions view shows its page again.
Each tab is the page as serve answers it, in an iframe titled with its title:
the active tab's fills the window under the strip and hides the listing, and
the others stay loaded but hidden, so switching tabs keeps a pod's scroll
position and any comment not yet sent. In a framed page, a plain click on a
link to the index shows the listing, one on a link within the page scrolls it,
and one on any other link loads it in the whole window, as it would outside
the strip. Cmd-click, Ctrl-click and middle-click are left to the browser,
which opens a browser tab.

While a pod shows, "Split view", an icon just before "Find a pod" (pressed,
`aria-pressed="true"`, while split), shows two pods side by side. Pressed with
one pod showing, it opens the finder: the pod chosen there shows in the right
half, opening in a tab first if it is not open, the pod already showing keeps
the left half, and the chosen pod's tab has focus. Closing the finder without
a choice, or choosing the pod already showing, splits nothing. One half is
active: its tab is the active tab, and the other half's tab sits on the
surface with a quieter rule under it. A press or keyboard focus inside a half
makes it active, so a link clicked in a half opens its pod in that half. A
tab, a link, the finder or a listing row shows its pod in the active half,
unless that pod already shows in the other half, which then becomes active,
neither pod moving. Neither pod shown carries a dot, and each counts as read
when it comes to show. Pressing "Split view" again gives the active pod the
whole window, the other keeping its tab, and so does closing either shown
pod's tab, the pod left showing filling the window. "Lotuspod" shows the
listing over both as ever, the split kept behind it: picking a tab or a pod
there shows both halves again. The frames are only placed by their classes,
never moved, so no pod loads again and each keeps its scroll position. On a
window narrower than 60rem only the active pod shows, at full width, and
"Split view" is hidden; the other pod is not shown, so its tab may carry a
dot and it is not read until widening the window shows both halves again.

Closing the active tab activates its right neighbour, else its left one, else
shows the listing, and focus moves to the newly active tab, else to the
search. The open tabs and the active one are kept in the address as
`#tabs=NAME,NAME&on=NAME` (`#tabs=NAME,NAME` while the listing shows), and two
pods side by side as `&split=LEFT,RIGHT` after it, with
`&view=activity` after that while the listing's view is Recent activity, written
in place without a history entry, and loading the index with that fragment
opens them again; a name the listing does not have is dropped, and a `split`
naming one, or whose two pods do not include the `on` one, is dropped with the
tabs opening as they otherwise would. Pressing Pages
or Recent activity writes it again, so the view buttons keep the tabs. Once
the last tab closes, the address is the view's own again: none for Pages, or
`#activity` for Recent activity (with no views to switch, the fragment it had
before the first tab).

A listed page loaded on its own at the top level of the window (from a link
in chat, an email or another page, a bookmark, a new browser tab) opens in a
tab too: every listed page loads the page script, whatever its body, and the
first thing that script does is replace its address with the index its
"Lotuspod" link names (`index.html`, so the site's `/`; the demo's
`pages.html`), `#tabs=NAME&on=NAME`, that page its one tab and the active one,
with `&at=FRAGMENT` after it when the address had a fragment (encoded as with
`encodeURIComponent`), so the framed page opens at that section. `&at=` is
read on load only and never written again. The replace leaves no history
entry, so Back leaves the site, and nothing else on the bare page runs, so its
opening is posted to `/api/seen` once, by its frame. It goes only once that
index answers itself (2xx, not redirected), however long that takes, with a
row for that page in its listing, so a page rendered with no index beside
it, or not yet listed on the index, stays; until then the page shows but its
script waits. The fragment carried is the one the page
holds when the index answers. A page in a frame, an old version (`?version=`,
which runs no script), a page the index does not list, a file opened from
disk (`file://`), and a page loaded with `?standalone` (for example
`NAME.html?standalone#a-section`) stay where they are, alone in the window.

A tab that is not active shows a dot from `/api/seen`: amber, "new version"
for a screen reader, when its page was published again since this reader last
opened it, else orchid, "new replies", when someone else has commented on it
since. The new-version dot wins, since the pod needs a reload first. The index
script reads the route on load, when a tab is activated or closed, and when the
window gets focus again; activating a tab first posts the framed page's
revision to it, so what the reader sees there counts as read. A page with no
revision (rendered, never published) has no script of its own to record its
opening, so the index script posts it at `""`, its own revision, each time it
loads in a tab. When the route
answers anything but 200 (signed out, or the demo), there are no dots. Each
time the listing shows again over the tabs, it reads `/api/seen` and the
activity route again, as when the browser brings the index back from its
back-forward cache, so a page just read in a tab loses its "updated" mark.

A framed page's own scripts take its clicks first: a link one of them handles,
such as an image the image viewer opens, is left to it.

### Find a pod

Cmd+K on a Mac (read from `navigator.platform`), or Ctrl+K elsewhere, opens
the pod finder over the index, whether focus is in the index or in a pod open
in a tab; the browser keeps none of the key. So do a "+" after the last tab,
named "Open a pod in a new tab", and a "Find a pod" button at the strip's
right end, which shows the key ("⌘K" on a Mac, "Ctrl K" elsewhere). The
finder is a dialog named "Find a pod" over a dimmed backdrop: an input (a
combobox whose `aria-activedescendant` names the selected option) over a
listbox of every pod the listing shows. Each option is the pod's title, "in a
tab" when it is open in one, its summary on one line, its labels as the
listing's tags, and "updated" with its Updated day; all of it is read from the
listing's rows, with no route of its own.

Typing filters the options: the query is split on whitespace, and a pod is
kept when every word appears, ignoring case, in its title, labels and summary.
With none left, the finder reads "No pod matches “QUERY”." Signed in, the pods
this reader has opened (those with a `seenAt` in `/api/seen`, asked each time
the finder opens) come first under "Recent", the latest opened first, and the
rest follow under "Other pods" in the listing's order, newest update first.
When the route answers anything but 200 (signed out, or the demo), there are
no headings, and the options are in the listing's order.

↑ and ↓ move the selection, wrapping at either end, and Tab stays in the
input. Enter, or a click on an option, opens the pod in a tab as a link to it
would, and focus goes to its tab; Cmd+Enter or a Cmd-click on a Mac (Ctrl
elsewhere) opens its page in a new browser tab instead, leaving the strip as
it was. Esc, the key again or a click on the backdrop closes the finder, and
focus goes back where it was, into a framed pod's page too.

Sorting, the search, the Labels menu, the marks and Recent activity are
progressive enhancement from a script inlined in `index.html`, and the tabs and
the finder from the index script, so with scripting off the page is still the
complete listing, just unsorted and unfiltered, with no strip and its title links
loading their pages in the window (the search box and the menu stay hidden
rather than offering a control that cannot filter).

## Decisions for the maintainer

A plan page often ends with a table of questions for the maintainer. `render`
and `publish` turn it into forms the maintainer answers on the page:

```markdown
## Decisions for the maintainer

| # | Question | Options | Default |
| --- | --- | --- | --- |
| 1 | Which model replies? | Sonnet / Opus | Sonnet |
| 2 | Keep the archive? | Yes / No | Yes |
```

The table taken is the first one after an h2 or h3 whose text is "Decisions
for the maintainer" (any case), before the next h2, whose header row has a
`Question` column. A page may hold several decisions tables, each under its
own heading, so a question can sit in the section it is about. The pass
works on the body's HTML, so a markdown page and an HTML one alike get it.
`#`, `Options` and `Default` columns are optional; any other column is shown
under its question as context. An `Options` or `Default` header may carry a
parenthesised note after it, as `Options (a / b)` or `Default (if unsure)`,
and is still that column (any case).

A `Context` column (any case) is for what the question needs explaining, so
the Question cell stays short:

```markdown
| # | Question | Context | Options | Default |
| --- | --- | --- | --- | --- |
| 1 | Which model replies? | Replies run on every comment; see [the costs](costs.html). | Sonnet / Opus | Sonnet |
| 2 | Keep the archive? | | Yes / No | Yes |
```

Its text shows directly under the question, with no label, and wraps to the
card's width; inline markdown in it (links, emphasis, code) is kept, so a
link stays a link. An empty cell shows nothing. Any other context column
follows it, in the table's order, as "LABEL: text" (a `Why it matters` column
reads "Why it matters: …"), and then the "Default:" line. A question's
context is not part of its version: editing it leaves the answers given to
the question as they are. Agents read the same lines with the question (see
[Agents](agents.md)).

Each row becomes a `form.artifact-decision` with one radio button per option,
a note folded behind "Add a note" and a "Save answer" button. Its question id
is `decision-` and the slug of its `#` cell, or `decision-N` by row number
without a `#` column. Options are the `Options` cell split on ` / `, each
keyed by its slug; the one matching the `Default` cell carries a quiet
"· default" mark, and no "Options" or "Default" line is drawn. Every
decision ends in one more radio, "Something else" (`other`), unless the cell
already offers an option valued `other` or labelled "Something else" (any
case); it is not part of the version. Picking it on the card opens the
card's "Add a note", the focus staying on the radio, for the reader to say
what. With a `Default` but no `Options`
column, or an `Options` cell that does not split into two or more options,
a row offers "Accept the default" (`accept`) and "Something else"
(`other`) and shows the default's text as "Default:", which is what "Accept
the default" accepts; such an `Options` cell's text shows as context,
labelled with its header. A form with a default names it in `data-default`:
the default option's value, or `accept`. The page as written picks no option;
once the page script has read the answers, it picks the default of each
question that has one and no answer as the page now asks it, which shows
"Not saved" until it is
saved. A Default cell names the option whose label it matches, in any case,
before one whose slug alone matches. A table with any row of fewer than two
options and no Default is left exactly as written, and the page then loads
no script.

Each form carries `data-version`, a short hash of its question's text and its
options' labels, so any edit to them changes its version, and the answers
route refuses a stale version (409). The page still shows a question's
current answer as its answer when it was given at the form's version, or
when it is a decision's answer (not a dismissal) given to the question in the
same words, with its chosen option still offered under the same label (text
and labels compared trimmed, runs of white space as one space): adding an
option, or rewording another, keeps the answer. An answer saved through
"Accept the default", once the row asks the same question with options of
its own and a Default naming one of them, shows as that default option
chosen: the card fills it and folds to "✓ Saved · LABEL · change", it counts
as answered, and publish prints no line for it. Agents still read it as
"Accept the default". Rewording the question, or
the chosen option's label, does not: the page shows the old answer as given
"to an earlier wording" without filling the form from it. A checklist's
answer, a dismissal, and an answer stored before its words were kept show
only at their own version. "change" and "Save answer" always post at the
form's version.

Each question is drawn as an inline card with a quiet rule down its left
edge, its options one under another as radio rows. An unanswered card reads
"Not answered yet". While the picked option or the note differs from the
saved answer, the rule turns lavender and "Not saved" shows beside "Save
answer"; a failed save keeps both and says why. A saved answer folds the card
under its question to "✓ Saved · LABEL · change", then the note, then the
reader and the time, with "replaced an earlier answer" when it superseded
one. An answer an agent recorded because it was given elsewhere (see
[Agents](agents.md)) folds the card the same way, with a quiet line
"Answered elsewhere: SOURCE" under "Saved", and "recorded by HANDLE" in place
of the reader; the Answered table's answer cell has the same line. It counts
as answered in the title bar and the section marks. "change" opens the card again with the saved option picked and the note
filled; saving replaces the recorded answer, which stays in the card's
history. An answer to an earlier wording leaves the card open, not filled
from it, with the line "Answered to an earlier wording by READER, TIME" (the
page script picks its default, as for a question not answered).

The page script makes each decision card's question a toggle, led by ▾ while
the card is open and ▸ once it is collapsed (a checklist has none). A
collapsed card hides everything under its question but one line of where it
stands: "✓ Saved · LABEL" while it holds its saved answer, "LABEL · Not saved"
for a pick that differs from it (a default picked and not saved included), or
"Not answered yet" with nothing picked. The line follows a pick or a save made
in the comments panel's Decisions tab at once. Show on page and a question's
text in that tab, Next open, a `#question=ID` link, and "change" in the
Answered table or the tab's Answered list each open a collapsed card first,
"change" straight to its options. Every card starts open on each load, a card
a republish swaps in is drawn open, and a page without the script shows every
card open with no toggle.

On a page that takes comments (one with at least one comment box), each card
also has "Ask" beside "Save answer", for a question about the decision rather
than an answer to it. It posts the note's text, trimmed, as a thread on the
decision (`{page, question, text, revision}`, see [Answers and
comments](comments.md#answers-and-comments)) and saves no answer, so the
decision stays unanswered; the note is emptied and folded once the question
is sent, so it is never saved as the answer's note later. With an empty note
it sends nothing and says "Write your question in the note, then press Ask."
A page published again since it loaded keeps the note and says to reload it,
and a reader who is signed out is told so as an answer would be. The thread
opens in the comments panel, a popover or the bottom sheet, as the window
allows, and is answered there as any thread is. While the decision has
threads, a chip under its card reads where they stand as a section's chip
does ("1 comment · waiting", "HANDLE is writing…", "1 reply · ✓ HANDLE
answered"), or "N resolved" once every one is resolved, and opens its newest
open thread (see [The comments panel](comments.md#the-comments-panel)). Ask
sits in the card's foot, so a folded card shows it again after "change"; the
chip stays under a folded card. The comments panel's Decisions tab has an Ask
of its own for each question to answer, which posts a field of its own and
leaves the note alone; a question saved there moves to the tab's folded
"Answered · N" list, whose rows change an answer in place.

A reader in the `[access] owners` list (the page asks the archive route, as
its Archive button does; see [Archive a page](#archive-a-page)) also gets
"Dismiss" after "Save answer" and Ask on each decision, for one that no
longer matters, such as one another plan replaced. It posts the note's text,
trimmed, as the reason (see [Answers and
comments](comments.md#answers-and-comments)); a note over 200 characters
posts nothing and says "Shorten the note to 200 characters to dismiss with it
as the reason." Dismissed, the note is emptied and folded, and the card folds
to "Dismissed: REASON · Undo" (or "Dismissed · Undo" with no reason), with
no ✓, then the reader and the time. A dismissed decision stops counting as
open: the title bar's "N to answer", the section marks and Next open leave it
out, the comments panel's Decisions tab lists it in neither of its lists, and the Answered table
lists it as "Dismissed" with its reason under it and no "change". Undo puts
the decision back as it stood: open, or folded to its earlier answer. Any
other reader sees a dismissed card as "Dismissed: REASON", with no Undo and
no Dismiss. A dismissal reaches the page owner's agent as an answer (see
[Agents](agents.md)).

On such a page, an answer saved with a note also opens a thread on the
decision holding the note, so the page's owner can reply to it: the chip
appears under the card as soon as it is saved, and the note's message in the
thread shows "Answered: LABEL" above it. A later note to the same question
joins that thread, so one chip keeps the notes and their replies together.
An empty note, or one saved again unchanged with another option, opens
nothing (see [Answers and comments](comments.md#answers-and-comments)). Both are drawn by the page script, so a page
published before them gets them without publishing it again.

Once any of its decisions is answered, the page ends in a table captioned
"Answered", after its last section, drawn by the page script from the
answers serve keeps. It has one row per answered question, newest first, with
the columns `# | When | Question | Answer | By`: the current answer's label
with its note under it, the reader and the time as the card shows them. A
question the page still asks in the same words takes its number, question and
label from its card, and its row has a "change" that opens the card's section
if it is folded and opens the card as the card's own "change" does. A
question the page no longer asks, or asks in other words, keeps its row in
the words it was answered in, without "change". So a page whose decisions
table was taken out after it was answered still shows its answers, as long as
it has a decision form or a comment box to name the page. An author writes no
answers section: the table is the record. One written by hand on an older
page stays as written.

A page with such forms loads the site's page script, `lotuspod-page.js`,
which serve answers beside `lotuspod.css`. It reads the page's answers, folds
each question answered as the page now asks it, and shows a collapsed list of
earlier answers. Answering again keeps the earlier answer as history. A page
published before the cards (an "Answer" button and a note always open) still
saves and folds. The script sends no credential of its own: the reader's Access
session is the only identity, so a reader who is signed out is told to reload
the page to sign in. Reader text is set as text, never as markup.

### The review sheet

On a page with decision or checklist forms, the page script ends the title
bar in "N to answer" (an orchid dot), or "All answered" (a mint dot) once no
question is to answer, and "Next open: QUESTION ↓" while one is. A question
is to answer while it has no saved answer as the page now asks it, a default
picked for it included; a dismissal is a saved answer. The title bar, the
section marks, Next open, the comments panel's Decisions tab and its rail
(see [The comments panel](comments.md#the-comments-panel)) and a folded
section's "N to answer" all count the same questions. Next open jumps to the
question to answer after the one it jumped to last, wrapping round: it opens
the question's section if it is folded, scrolls the form just below the
title bar and focuses its first option. Each section heading whose section
asks questions to answer reads "N open" in orchid, and its link in "On this
page" shows an orchid dot and N.

The count opens the comments panel's Decisions tab, unfolding the panel if
it is folded, with the focus on the first question to answer; there every
question with no saved answer is answered, changed or asked about, under its
section's heading, and the saved ones are in its folded Answered list. A
window without room for the panel opens the Decisions tab of the bottom
sheet instead, beside its Comments tab (see [Without room for the panel: a
popover, or a bottom sheet](comments.md#without-room-for-the-panel-a-popover-or-a-bottom-sheet)).
A page published without comments gets the panel with its Decisions tab
alone. A form posts one answer at a time, so its own Save and the tab's
never land out of order. A form with a default and no saved answer gets its
default picked once the answers are read, and shows "Not saved" until it is
saved. A page whose answers could not be read gets no review sheet, no
Decisions tab and no default picked, and nor does an archived page. A page
published before forms carried `data-default` has no defaults until it is
published again.

An answer is the reader's choice on that one question, recorded with the page
revision it was given against. It is evidence for that question's scope only
and authorizes nothing beyond what the question describes.

`lotuspod answers PAGE` prints the same on the writer host, from the database
serve keeps (`--db` and `--out-dir` as serve takes them): each answered
question, its current choice's label with its note, reader and time, the
answer it replaces, and the earlier answers under it. A decision answered
as the page now asks it, with an option other than its default, reads
"LABEL, was: DEFAULT-LABEL". `--json` prints what
`GET /api/answers?page=PAGE` answers.

```sh
lotuspod answers pond-plan
lotuspod answers pond-plan --json
```

## Checklist for the maintainer

When the maintainer has a list to go through, each item on or off, a
checklist asks it as one decision about the list rather than one question
per item:

```markdown
## Emails

### Checklist for the maintainer

| # | Item | Default |
| --- | --- | --- |
| w | Welcome | on |
| d | Digest | off |
| r | Reminder | on |
```

The table taken is the first one after an h2 or h3 whose text is "Checklist
for the maintainer" (any case), before the next h2 or the next decisions or
checklist heading, whose header row has an `Item` column. A page may hold
several, each under its own heading, beside its decisions tables.

Each such table becomes one `form.artifact-decision.artifact-decision--checklist`
inside `div.artifact-decisions`, with a checkbox per row, checked when its
`Default` is `on` (any case), the row's `Item` as its label, and the
decision form's foot: "Add a note", "Save answer" and where it stands. Its
question id is `checklist-N`, by the checklist's order on the page, and its
legend the text of the nearest h2 above its heading (the heading's own text
when it is an h2). Each item's id is the slug of its `#` cell, or its row
number without a `#` column, made unique within the table. Its answer is
the set of items checked, stored, kept as history and superseded as a
decision's answer is (see [Answers and
comments](comments.md#answers-and-comments)).

Its `data-version` is a short hash of the legend's text and each item's id,
label and default. Rewording an item, adding or removing one, changing a
default or renaming the h2 changes it, so earlier answers are stranded as a
reworded decision's are, and the items an answer changed are always read
against the defaults it was given against.

The table is left exactly as written, and makes no form, when it has no body
rows, a row with an empty `Item` cell, a `Default` other than `on` or `off`,
any column other than `#`, `Item` and `Default`, a column named twice, or a
row with more cells than the header.

An answer's words are kept with it: its question is the legend, and its label
the items changed from their defaults, "On: LABEL, LABEL · Off: LABEL" (either
part left out when empty) or "No change from the defaults". `lotuspod answers
PAGE` prints each answer by those words, read against the page's form while
it asks the checklist at the answer's version, else as they were kept.

The page script draws a checklist as it draws a decision's card, its items
one under another as checkbox rows, each preset to its default (or to the
saved answer), with one "Save answer" for the whole list. The reader toggles
any items and saves once; saving the list untouched is an answer too, that
nothing changes. An unanswered checklist at its defaults reads "Not answered
yet", and "Not saved" shows while the items checked differ from the saved
answer's (from the defaults while there is none) or the note differs from
its note. A saved answer folds the card to "✓ Saved · SUMMARY · change", where
SUMMARY is the answer's label above: the items changed from their defaults,
by their labels in the page's order. "change" opens the card again with the
saved items checked, the first of them focused, and the note filled. The
earlier answers list each by the same summary, and an answer to an earlier
wording leaves the card open at its defaults with the line "Answered to an
earlier wording by READER, TIME", as a decision's does.

In the "Answered" table a saved checklist is one row, with an empty `#`, the
legend as its Question and the summary as its Answer, the note under it. Its
"change" opens the card as the card's own does.

## Interactive pages

A live block is a small HTML page of its own inside a pod: a chart, a slider,
a mock-up, with its scripts running. Publish writes each block to a file of
its own beside the page, a widget file named `NAME.w-HASH.html`, and the page
shows it in a sandboxed frame. A sandboxed frame is one the browser runs as a
stranger to the site: its scripts run, but it cannot read the page around it,
the reader's session or anything the site keeps. A worked example, a pod with
a live d3 chart, notes and a decision, is
[An interactive pod](examples/interactive.md).

### Writing a live block

In a markdown page, a live block is a fenced block whose first line is three
backticks followed by `html live`, then any library names and options; its
lines up to the closing three backticks are the block's HTML. The first lines
of three blocks, after their backticks:

```text
html live title="Lilies on the deep shelf"
html live d3 id=churn title="Merge churn" height=320
html live title="Panel" height=full file=parts/panel.html
```

The README has [a whole one](../README.md#interactive-pages). The options are
words `KEY=VALUE`, each given once; a value with spaces is quoted:

| Option | What it does |
| --- | --- |
| `title` | The name shown above the frame and given to it for screen readers. A block with none is published, and publish prints a warning naming it. |
| `id` | The block's id on the page, unique there. Without it the id is the title's slug, or `widget-N` for the Nth block. |
| `height` | The frame's height in pixels, a whole number up to 10000, kept as given; or `full`, which starts at the window's height below the top bar. Without it the frame starts at 360 pixels. Unless a number is given, the frame then follows the height of the block's content. |
| `file` | Takes the block's HTML from a file instead of the fence's lines. The path is relative to the page's source and must stay inside its directory (or `--base`); the file must be UTF-8, at most 2 MB, with no line starting with three backticks. Publish writes the file's text into the kept source, and into the source sent over SSH. |

Any other option, or a library name not listed below, is refused, naming the
block and its line, and nothing is written.

In an HTML page body, the same block is a `template` element with the class
`lotuspod-live`, its options as `data-` attributes and the libraries in
`data-libs`, separated by spaces:

```html
<template class="lotuspod-live" data-id="churn" data-title="Merge churn" data-height="320" data-libs="d3">
  <svg id="chart" width="600" height="300"></svg>
  <script>d3.select('#chart').append('circle').attr('cx', 40).attr('cy', 40).attr('r', 20);</script>
</template>
```

A block whose HTML starts with `<!doctype` or `<html` is a whole document and
is kept as written, with the frame's policy and the bridge script (see
[Messages a widget may send](#messages-a-widget-may-send)) put first in its
head. Any other block is put in the body of a document publish writes around
it.

### Libraries

A block may load pinned chart libraries, named after `html live` (or in
`data-libs`). Each is loaded from jsDelivr at a fixed version, checked against
its hash, before the block's own scripts, and sets one global:

| Name | Library | Global |
| --- | --- | --- |
| `d3` | d3 7.9.0 | `d3` |
| `plot` | Observable Plot 0.6.17, which loads d3 first | `Plot` |
| `chartjs` | Chart.js 4.4.8 | `Chart` |
| `mermaid` | Mermaid 11.4.1 | `mermaid` |

A block that names a library may not load any other script: a `script`
element with a `src` (or an SVG script with an `href`) is refused, and so is
a `<![CDATA[` section. A block with no library runs only its own inline
scripts.

### Whole HTML pages

```sh
lotuspod publish mock.html --live --notes notes.md
```

`--live` publishes an HTML document, such as a mock-up, as a pod that is one
live block, at `height=full`. The pod is titled from `--title`, the
document's `<title>`, or the page name. `--notes FILE.md` adds markdown below
the block, which takes comments, decisions and images as any page does; it
requires `--live` (or `--artifact`), and the notes find their files from
their own directory. The document follows the same rules as a block's
`file=`.

#### Claude artifacts

```sh
lotuspod publish mockup.html --artifact --notes notes.md
```

`--artifact` publishes one HTML file shaped like a Claude artifact as
`--live` does, with `--title` and `--notes` as there, after three changes
made where publish runs, before anything is sent to the writer host. The
convention it expects:

- **One HTML file**, its CSS and JS inline. Its `<title>` titles the pod
  unless `--title` is given.
- **Scripts only from two CDNs.** Each `<script src>` whose URL starts
  `https://cdnjs.cloudflare.com/` or `https://cdn.jsdelivr.net/npm/` is
  fetched once and put inline where it stood, keeping its `type`; when it
  carries `integrity`, the fetched bytes must match it. The frame's policy
  then covers it by its hash, as any inline script, and the kept source is
  the self-contained document, so reading the pod never reaches a CDN. Any
  other `<script src>` (another host, plain HTTP, a relative path), a fetch
  that fails or an integrity mismatch refuses the publish, naming the URL.
- **Fonts dropped.** Each `<link>` to `fonts.googleapis.com` or
  `fonts.gstatic.com` is removed, with one warning per stylesheet naming
  its URL; the document's own fallback fonts apply. Any other stylesheet
  `<link>` to an `http:` or `https:` URL refuses the publish, naming it.
- **`data-theme` follows the reader.** A script put first in the head sets
  `data-theme` on the root to `light` while the reader's theme is Dawn and
  `dark` while it is Night, at once and on each switch. Keep the dark values
  under `:root[data-theme="dark"]` and let the light ones win under
  `:root[data-theme="light"]` (a `prefers-color-scheme` block guarded by
  `:root:not([data-theme="light"])` still serves the file opened elsewhere).

The document with its scripts inlined is what the 2 MB limit counts. What
still does not run in a frame (see [What a widget cannot do](#what-a-widget-cannot-do)):

- storage: `localStorage` and `sessionStorage` throw, so wrap their use in
  `try`/`catch`;
- inline `on*=` handlers such as `onclick="..."`: attach listeners from a
  script instead;
- code evaluated at run time, such as in-browser Babel compiling JSX;
- network reads: `fetch` and the like are refused;
- `window.claude` and the other capabilities of Claude's artifact runtime.

### The frame's chrome

Above each frame is a bar, the chrome, which the page draws, not the block:

- The block's title, and a badge: "loading" until the block has loaded, then
  "Live", or "1 error" (or "N errors") once its scripts throw. Hovering the
  badge shows the last error.
- **Expand** fills the window below the top bar with the frame; **Close**, or
  Escape, puts it back.
- **Open alone** opens the widget file in a new tab, still sandboxed. The
  tab's address is the widget file's, but serve answers a tab's request for
  it (`Sec-Fetch-Dest: document`) with a small page that frames the file,
  sandboxed, under `frame-src 'self'`, so the widget runs in a frame there
  as it does on its page. A browser that sends no `Sec-Fetch-Dest` (one
  reaching the site over plain HTTP at an address that is not local) gets
  the file itself instead.
- **Pause** stops the block: the frame is emptied, so its scripts stop, and
  a note says so. **Resume** loads it again from the beginning.

Over the first block of a page a line reads "Sandboxed: this block can't see
the page or your comments". When a page is republished while a reader has it
open, a block whose HTML is unchanged keeps running, with whatever the reader
had done in it.

### What a widget cannot do

A widget is the running block. Serve answers its file with
`Content-Security-Policy: sandbox allow-scripts; frame-ancestors 'self'`, the
page frames it with `sandbox="allow-scripts"`, and the file carries its own
policy. So a widget has:

- **No network.** It cannot fetch, open a socket or load anything from
  elsewhere: scripts are its own inline ones and the pinned libraries, and
  images and fonts are `data:` URLs only. It holds no forms that send, no
  frames of its own, and no camera, microphone, location or clipboard. Nor
  can it move its frame to another site, which would carry off what the
  reader typed or chose in it: on its page, the page's `frame-src 'self'`
  policy stops the frame loading anything from elsewhere, and opened alone
  it runs inside a frame of the site's under the same rule (see **Open
  alone** above). It can still move its frame to another address on the
  site itself. A browser that sends no `Sec-Fetch-Dest` header (plain HTTP
  to an address that is not local) gets the file itself when it opens it
  alone, so there the widget is the tab and nothing stops it moving the tab
  to another site.
- **No page.** It cannot read or change the page around it, open a window or
  move the reader to another page.
- **No session.** It runs as a stranger to the site, so its scripts cannot
  read the site's cookies or call the site's API as the reader. The browser
  still sends the site's cookies with the requests that load the widget's
  frame, as it does for any file of the site; the sandbox keeps them out of
  the widget's reach, not off the wire.
- **No storage that outlives the frame.** `localStorage`, `sessionStorage` and
  IndexedDB are refused. What it keeps lives in its scripts' variables, and is
  gone when the frame reloads, pauses or is republished with new HTML.
- **Nothing sent into it but the theme.** The one message the page posts
  into the frame is `lotuspod:theme`, naming the reader's theme (see
  [Theme variables](#theme-variables)), so no comment, answer or reader's
  name reaches it.

### Messages a widget may send

Each widget file starts with a small bridge script that tells the page how
the block is doing, with `parent.postMessage`. A widget may send the same
messages itself. Each is an object with exactly the keys shown; any other
message is ignored, and so is any beyond 60 a second from one frame.

| Message | Keys | Sent by the bridge | What the page does |
| --- | --- | --- | --- |
| `lotuspod:resize` | `type`, `height`: a whole number from 0 to 10000 | when the document's height changes | sets the frame to that height, unless `height` gave a number or the block is expanded or paused |
| `lotuspod:ready` | `type` | when the document has loaded | shows "Live" on the badge |
| `lotuspod:error` | `type`, `message`: at most 200 characters | for each uncaught error or rejected promise | counts it on the badge, with the message on hover |
| `lotuspod:escape` | `type` | when Escape is pressed in the frame | closes Expand |

The page posts one message into a frame, and the bridge takes it only from
the page, with exactly these keys:

| Message | Keys | Sent by the page | What the bridge does |
| --- | --- | --- | --- |
| `lotuspod:theme` | `type`, `theme`: `night` or `dawn` | as each document the frame loads opens (its bridge's first state; once the frame's 60 a second allow it, if that state came beyond them), and to every frame when the reader's theme changes | sets `data-lotus-theme` on its `html`, keeps it in `window.lotuspod.theme` and, when it changed, sends `lotuspod:theme` on its `document` |

### Theme variables

Every widget gets the lotus theme's tokens as CSS variables on `:root`, named
`--lotus-` and the token's group and name: `--lotus-color-lavender`,
`--lotus-color-muted-lavender`, `--lotus-font-body`, `--lotus-type-ink`,
`--lotus-structure-hairline` and the rest of `tokens.json` (see
[Theme](#theme)). Its body starts with no margin, the body font, the page's
ink color and a transparent background, so a block sits on the page as the
prose does.

Night's values are on `:root`. Dawn's, from the `dawn` set, apply under
`:root[data-lotus-theme="dawn"]`, which the bridge sets from the page's
`lotuspod:theme` message, and under the system fallback: on a light system
(`prefers-color-scheme: light`) unless `data-lotus-theme` is `night`. The
body's `color-scheme` follows. A sandboxed frame's `prefers-color-scheme`
follows the system only, so a reader's own choice reaches the block through
the message alone. A block that reads the variables follows the page with
nothing more; one drawing on a canvas reads `window.lotuspod.theme` (`night`
or `dawn`) and draws again on the `lotuspod:theme` event on its `document`. A
widget file opened alone follows the system, and its
`window.lotuspod.theme` and event follow it as the system changes.

### Limits

| What | Limit |
| --- | --- |
| A block's HTML | 256 KB; 2 MB for a whole document |
| All the blocks of a page | 2 MB |
| Blocks on a page | 20 |
| `height` | `full`, or a whole number from 0 to 10000 |
| Messages from one frame | 60 a second |
| An error message | 200 characters |

A block over a limit is refused, naming it and its line, and nothing is
written.

### Habits

- **Use `addEventListener`.** An inline handler attribute such as
  `onclick="..."` does not run in a widget; give the element an id and add
  the listener from a script.
- **Put data inline as JSON.** A widget cannot fetch, so write its data into
  a `<script type="application/json" id="data">` element and read it with
  `JSON.parse(document.getElementById('data').textContent)`.
- **Keep focus visible.** Keys pressed in a frame never reach the page, so a
  reader working by keyboard needs to see where focus is inside it: keep the
  focus outline on controls, or draw your own.

## What a page may run

Every artifact page carries a Content-Security-Policy meta tag at the top of
its head, computed from the finished page so it never allows more than the
page holds. A page runs only the site's own script files, the pinned Mermaid
(`https://cdn.jsdelivr.net/npm/mermaid@11.4.1/`) and its ELK layout
(`https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk@0.2.3/`), both allowed
only on a page with a diagram, and the inline scripts the page template writes, each allowed by its
`sha256` hash; today that is the Mermaid start-up module alone. A page with
decision forms, comment boxes or folding sections also loads the site's page
script, `lotuspod-page.js`. Styles may be
inline, since Mermaid sets them so; images come from the site or `data:`
URLs; plugins, `<base>` and forms posting elsewhere are refused.

A live block runs in a frame under a policy of its own, not the page's: see
[Interactive pages](#interactive-pages).

A script written into a page body is never hashed, so it does not run, and
neither does an inline event handler such as `onclick`. `render` and
`publish` still publish the page and print one line naming it and how many
scripts will not run. Serve adds `Content-Security-Policy: frame-ancestors
'self'` and `X-Content-Type-Options: nosniff` to every page it answers, so
only the site itself, as the index's tabs do, may frame a page; an earlier
version of a page keeps `frame-ancestors 'none'`.

## Template

`src/lotuspod/core/templates/artifact.html` uses `{{placeholder}}` substitution with the context:
`title`, `kicker`, `date`, `summary_block`, `body`, `theme_name`, `theme_hash`,
`theme_head` (the head's theme script), plus the `mermaid` section flag with its
`mermaid_theme_variables` (Night's and Dawn's), `mermaid_dir` and
`mermaid_elk_dir`,
the `page_script_needed` section flag (decision forms, comment boxes or folding
sections) with
the `page_script` it loads, the `owner` section and its handle,
and the page `policy`, which the renderer fills in last.

## Theme

The lotus theme's shared part lives in
`src/lotuspod/core/theme/` and `src/lotuspod/core/ts/`: `core/theme/tokens.json` is the source of truth for the
palette (dark/white/lavender: `night`, `deep_night`, `surface`, `glow`,
`lavender`, `pale_lavender`, `muted_lavender`, `white`), typography,
structural hairlines/tints (table rules, code and quote surfaces), and radii;
`lotuspod.css` mirrors the tokens as CSS custom properties (a `colors` key
`k` as `--color-k`, a `structure` key `k` as `--k`, underscores as dashes).
Edit the CSS to restyle all artifacts.
A feature's CSS goes in its own file in its slice's
`src/lotuspod/features/SLICE/theme/` (outside a slice, `src/lotuspod/core/theme/`)
and its JS in the slice's `ts/`, and each new file takes one line in that slice's
`theme_parts.json`, naming the served file it joins and its slot there; render
joins each served file's parts in slot order into the one
`lotuspod.css`, `lotuspod-page.js`, `lotuspod-index.js` and
`lotuspod-old-version.js` it serves. `lotuspod-page.js` and
`lotuspod-old-version.js` each run as one strict function, so their sources
share `features/publish/ts/page-open.js`'s and `core/ts/shared.js`'s helpers: the join opens that
function before them and closes it after the last (`THEME_CLOSURES` in
`core/__init__.py`). A new source is a complete script that parses on its own, never
one that opens or closes the function.
A script converted to TypeScript lives in its slice's `ts/`, and its built
file, the one its `theme_parts.json` names, beside it (see
[Theme build](development.md#theme-build)).
Pages address the stylesheet and page script, and the index its script, by a
hash of the theme files, so there is no version to raise.

Lavender is the brand: the buttons, the focus outline and the
agents. Beside it, one colour per job:

- **Sky**, for what a reader can follow or copy: `sky` for body links,
  underlined in `link_line`; `pale_sky` for a link on hover, inline code on
  its `code_chip`, and table header text on the `header_tint` band above its
  `header_rule`. A code block's border is `code_edge`; a blockquote sits on
  `quote_band` behind a 3-pixel `quote_rule` on its left.
- **Rose**, for what is the reader's own: their bubble on `reader_tint` inside
  a `reader_line` border, their avatar on `reader_avatar` with a `rose` ring
  and `pale_rose` letters, and their name in `pale_rose`. `highlight` and
  `highlight_line` are a passage highlight and its underline.
- **Mint** for a saved answer's check, and **amber** for waiting: the dots of
  a typing bubble, and a decision card's "Not saved", its ring and its left
  rule.

`tests/core/test_palette.py` checks every text colour at 4.5:1 or more on `night`
and `surface`, and text on the tints, in both sets.

Night is the theme above; `tokens.json`'s `dawn` set is a light Dawn with
exactly Night's `colors`, `structure` keys and `type.ink`, light values on the
same hues, keeping `lavender` dark and `night` light so the filled buttons'
pair inverts with no rule changed. `shadow` and `scrim` are the box shadows'
and full-window overlays' colours. `base.css` declares Dawn under
`:root[data-theme="dawn"]` and, for a light system, under
`@media (prefers-color-scheme: light)` unless `data-theme` is `night`.

A reader picks the theme with the Night / Dawn / Auto switch at the right of
a page's title bar; Auto, the default, follows the system's
`prefers-color-scheme`. The choice is kept in the reader's browser under the
`localStorage` key `lotuspod:theme` (`night` or `dawn`; Auto removes it). The
head script, `theme-head.js`, inlined in the template's head and allowed by
its hash, sets the resolved theme as `data-theme` on `html` before the body
parses, so the first paint is already in it; it follows a system change while
the choice is Auto, and sends `lotuspod:theme` (`{theme}`) on the `document`
each time the resolved theme changes, for live blocks and diagrams, which are
drawn again in the other set. One choice holds for every open page of the
site: the head script hears the `storage` event for `lotuspod:theme` (or for
storage cleared) and applies the new choice as its own buttons would, so a
press in any page reaches every other open tab, and every pod framed in the
index, with no reload; storage that refuses keeps a choice on its own page
only. The head script also runs the title bar's Copy link, just before the
switch: it copies the page's address, or the version's on an earlier
version (`NAME.html?version=COMMIT`), with no other query or fragment, and
where the clipboard refuses shows the address selected in a read-only field
under the button. The index carries the same head script inline, with no switch of its
own: `lotuspod serve` answers `/` and `/index.html` rendered from
`manifest.json` with the package's index template, under an `ETag` over the
manifest, so the tab shell takes the choice before its first paint and
follows it as it changes. An earlier version's page carries the same switch,
and its live blocks follow it through the widget bridge it keeps. One answered
from its published file runs today's head too, so it takes the reader's theme
from the first paint and its switch and Copy link work when the file carries
them; one published before the switch existed gets none.

A top-level table keeps the reading layout's width and scrolls inside itself
when it is wider. Where the window has at least 4rem of free width beside such
a table, a small Expand button under its left edge widens it to the right, to
its natural width or up to 1rem short of the comments panel, without moving
anything above or beside it; Collapse restores it. The choice is kept per
table for the tab's session (`sessionStorage`), so a new visit starts at the
reading width, and the button hides while the window leaves no room for it.
