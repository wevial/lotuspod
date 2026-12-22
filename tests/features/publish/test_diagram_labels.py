"""Flowchart node labels Mermaid draws as "Unsupported markdown: list":
which labels are read and which count, the source lines the warnings name,
and `lotuspod publish` printing them while it publishes the page unchanged.

The CLI runs as a subprocess of this checkout's src/, publishing into a
clone of a local bare repository. No network.
"""

from __future__ import annotations

import html
import re
import shutil
import unittest

from tests.features.publish.test_publish import MEDIA_FIXTURES, PublishTestCase

from lotuspod.features.publish import diagram_labels

_PRE = re.compile(r'<pre [^>]*class="mermaid"[^>]*>(.*?)</pre>', re.DOTALL)


def page(*diagram: str, before: str = "") -> str:
    return "# Plan\n\n" + before + "```mermaid\n" + "\n".join(diagram) + "\n```\n"


def found(text: str) -> list[tuple[int, str, str]]:
    return [(label.line + 1, label.text, label.suggestion)
            for label in diagram_labels.labels(text)]


class PublishWarnsTests(PublishTestCase):
    def test_each_list_label_on_a_line_is_named_and_the_page_is_published_unchanged(self):
        source = ["flowchart LR",
                  '  A["1. Timeline and tasks"] --> B["2. Claude connector"]']
        done = self.publish(self.source("plan.md", page(*source)))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr.splitlines(), [
            'warning: plan: line 5: diagram label "1. Timeline and tasks" will show as '
            '"Unsupported markdown: list"; try "1 · Timeline and tasks"',
            'warning: plan: line 5: diagram label "2. Claude connector" will show as '
            '"Unsupported markdown: list"; try "2 · Claude connector"',
        ])
        self.assertIn("published plan", done.stdout)
        diagrams = _PRE.findall(self.page("plan"))
        self.assertEqual([html.unescape(d) for d in diagrams], ["\n".join(source)])

    def test_labels_that_draw_and_other_diagrams_give_no_warning(self):
        text = page("flowchart TD",
                    '  A["1 · Timeline"] --> B["v1.2 release"]',
                    "  B --> C[3.5 MB] --> D(1.Timeline) --> E{-item}",
                    before="```mermaid\nstateDiagram-v2\n  [*] --> Still\n  Still --> [*]\n```\n\n")
        done = self.publish(self.source("plan.md", text))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr, "")

    def test_lines_are_the_sources_in_a_blockquote_and_after_an_image_line(self):
        shutil.copy(MEDIA_FIXTURES / "chart-1600x600.png", self.tmp / "chart.png")
        text = ("# Plan\n\n"
                "> Quoted:\n>\n> ```mermaid\n> graph LR\n>   A[- first] --> B\n> ```\n\n"
                "![Chart](./chart.png)\n\n"
                "```mermaid\nflowchart TD\n  %% 9. not a label\n  C --> D((3) third))\n```\n\n"
                "```markdown\n    ```mermaid\n    flowchart LR\n      E[4. shown as text]\n"
                "    ```\n```\n\n"
                "```text\nflowchart LR\n  G[6. shown as text]\n```\n\n"
                "## Concrete commands\n\n"
                "```mermaid\nflowchart LR\n  F[5. host only]\n```\n")
        done = self.publish(self.source("plan.md", text))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr.splitlines(), [
            'warning: plan: line 7: diagram label "- first" will show as '
            '"Unsupported markdown: list"; try "first"',
            'warning: plan: line 15: diagram label "3) third" will show as '
            '"Unsupported markdown: list"; try "3 · third"',
        ])

    def test_lines_are_the_sources_after_a_live_file_fence(self):
        self.source("w.html", "<p>one</p>\n<p>two</p>\n<p>three</p>\n<p>four</p>\n")
        text = page("flowchart LR", "  A[1. x]", before="```html live file=w.html title=W\n```\n\n")
        done = self.publish(self.source("plan.md", text))
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(done.stderr.splitlines(), [
            'warning: plan: line 8: diagram label "1. x" will show as '
            '"Unsupported markdown: list"; try "1 · x"',
        ])


class LabelTests(unittest.TestCase):
    def test_each_list_marker_counts_quoted_or_not(self):
        for label, instead in (("1) Timeline", "1 · Timeline"), ("12. Timeline", "12 · Timeline"),
                               ("- Timeline", "Timeline"), ("* Timeline", "Timeline"),
                               ("+ Timeline", "Timeline"), ("1.", "1"),
                               ("  3. Timeline", "3 · Timeline")):
            for written in (label, f'"{label}"'):
                with self.subTest(written=written):
                    self.assertEqual(found(page("flowchart LR", f"  A[{written}] --> B")),
                                     [(5, label.strip(), instead)])

    def test_labels_that_draw_do_not_count(self):
        for label in ("1 · Timeline", "v1.2 release", "3.5 MB", "1.Timeline", "-item",
                      "1234567890. Timeline", "Timeline"):
            for written in (label, f'"{label}"'):
                with self.subTest(written=written):
                    self.assertEqual(found(page("flowchart LR", f"  A[{written}] --> B")), [])

    def test_every_bracket_shape_is_read(self):
        for opening, closing in (("[", "]"), ("(", ")"), ("{", "}"), ("((", "))"),
                                 ("([", "])"), ("[(", ")]"), ("[[", "]]"), ("{{", "}}"),
                                 ("[/", "/]"), ("[\\", "\\]"), ("[/", "\\]"), ("[\\", "/]"),
                                 (">", "]"), ("(((", ")))"), ("(-", "-)"),
                                 ("[|borders:lt|", "]")):
            for written in ("1. Step", '"1. Step"'):
                with self.subTest(opening=opening, closing=closing, written=written):
                    node = opening + written + closing
                    self.assertEqual(found(page("graph TD", f"  A-->B{node}")),
                                     [(5, "1. Step", "1 · Step")])

    def test_a_round_node_opened_as_an_ellipse_has_no_label(self):
        self.assertEqual(found(page("flowchart LR", "  A(- item) --> B")), [])

    def test_a_quoted_label_may_hold_brackets_and_a_line_several_nodes(self):
        text = page("%%{init: {\"layout\": \"elk\"}}%%", "flowchart LR",
                    '  A["- see [1] (b)"] & B(2. two) --> C{"* three"}:::hot',
                    "  subgraph S[1. title]", "  D -->|1. edge| E", "  end",
                    "  style A fill:rgb(1. 2)")
        self.assertEqual(found(text), [(6, "- see [1] (b)", "see [1] (b)"),
                                       (6, "2. two", "2 · two"), (6, "* three", "three")])

    def test_node_like_text_in_an_edge_label_is_not_read(self):
        text = page("flowchart LR",
                    '  A -->|"see B[1. details]"| C -- a[2. x] --> D[3. node] == b[4. y] ==> E',
                    '  E -. c(+ z) .-> F -- "d[6. w]" --> G[- last]')
        self.assertEqual(found(text), [(5, "3. node", "3 · node"), (6, "- last", "last")])

    def test_node_like_text_in_an_unspaced_edge_label_is_not_read(self):
        for edge in ("A--a[1. x]-->B", "A --a[1. x]--> B", "A x--a[1. x]--x B",
                     "A<--a[1. x]-->B", "A==a[1. x]==>B", "A-.a[- x].->B", "A o-.a[* x].-o B"):
            with self.subTest(edge=edge):
                self.assertEqual(found(page("flowchart LR", f"  {edge} --> C[- c]")),
                                 [(5, "- c", "c")])

    def test_mixed_slant_closings_pair_with_the_nearest(self):
        text = page("flowchart LR", "  A[\\1. a/] --> B[\\- b\\] --> C[/2. c\\] --> D[/d/]")
        self.assertEqual(found(text), [(5, "1. a", "1 · a"), (5, "- b", "b"),
                                       (5, "2. c", "2 · c")])

    def test_only_flowcharts_are_read(self):
        for kind in ("stateDiagram-v2", "sequenceDiagram", "classDiagram"):
            with self.subTest(kind=kind):
                self.assertEqual(found(page(kind, "  A[1. x] --> B")), [])


if __name__ == "__main__":
    unittest.main()
