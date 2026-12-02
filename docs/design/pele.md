# What survives replacing Mermaid with Pele?

Pele 1.13.0 drew every fixture diagram and changed colors in place when the reader switched themes. Two reader actions expose the cost of a switch. Clicking **Draw the cards** opens nothing, and a saved comment about **Pod** loses its mark even though Pod is still in the drawing. The recommendation is to **stay on Mermaid**.

## Feature findings

The comparison used the local capture site, Mermaid 11.4.1 and its on-demand ELK plugin 0.2.3. For the Pele pass, a scratch copy of the page module called `mount(pre, pre.textContent)` on load and on Lotuspod’s diagram event. Its stylesheet mapped Pele’s background, surface, text, line, border and font variables to Lotuspod tokens. The card, view and comment code ran as shipped. The observations below come from Chromium. Suggested changes and the recommendation are engineering judgements.

| Feature | Verdict | Repository dependency and observed result |
| --- | --- | --- |
| Diagram cards, status colors and dependencies | needs a change | [src/lotuspod/features/blocks/ts/diagram-cards.js:104](../../src/lotuspod/features/blocks/ts/diagram-cards.js#L104) binds `g.node` by its `flowchart-ID-N` id. Lines 115–121 read edge IDs and marker direction for “Waits for” and “Unblocks”. Line 176 checks the shape’s `.label-container` before applying status styling. Pele drew `g.pele-node[data-id="B"]` with a rectangle and SVG text. Its `g.pele-edge[data-id="L_A_B_0"]` held a line path and a separate arrowhead path. B had no card button or status tint, and its Nodes table stayed visible. An adapter could join rows on Pele’s node IDs and read edge direction from its parsed flowchart model, including both heads on K ↔ R. |
| ELK layout | cannot work | [src/lotuspod/core/templates/artifact.html:63](../../src/lotuspod/core/templates/artifact.html#L63) registers the `elk.layered` loader with Mermaid. The fixture checks for its renderer chunk as well as its lanes at [e2e/checks/features/blocks/diagram-layout.spec.ts:105](../../e2e/checks/features/blocks/diagram-layout.spec.ts#L105). Pele drew three `g.pele-cluster` groups and seven nodes. Removing the ELK directive produced the same seven node positions. The three lanes can be represented. The verdict applies specifically to honoring the author’s choice of the ELK algorithm with the pinned Pele renderer. |
| Diagram view | needs a change | [src/lotuspod/features/blocks/ts/diagram-view.js:387](../../src/lotuspod/features/blocks/ts/diagram-view.js#L387) reads the direct SVG’s viewBox, then line 407 replaces its inline style and moves it into the dialog. Expand, zoom and Escape moved, scaled and restored the Pele SVG. Replacing its style also removed Pele’s internal color variables. In Dawn, node fill and text both became black and the edge stroke became `none` until the view closed. Resizing the 14-step page from 1280 to 390 px changed Pele’s viewBox from 1700 × 64 to 108 × 1312 and removed Lotuspod’s Expand button. The binding at [diagram-view.js:522](../../src/lotuspod/features/blocks/ts/diagram-view.js#L522) runs once per block. The view would need to keep the SVG’s color variables and restore Lotuspod’s controls after reflow. Pele’s own zoom controls also appeared on the wide fixture. |
| Shape-anchored spot comments | needs a change | [src/lotuspod/features/comments/ts/islands/comments/spot-shapes.ts:28](../../src/lotuspod/features/comments/ts/islands/comments/spot-shapes.ts#L28) maps `g.node` IDs to shapes. [src/lotuspod/features/comments/ts/islands/comments/anchor.ts:73](../../src/lotuspod/features/comments/ts/islands/comments/anchor.ts#L73) treats a missing stored node as gone. On the same page revision, the saved `{id: "Pod", label: "Pod"}` matched Mermaid’s group but missed Pele’s `g.pele-node[data-id="Pod"]`. Its numbered box disappeared and its thread moved out of Flow. Looking up the existing stored ID in Pele’s groups would allow the mark to be positioned against the new geometry. |
| Live page swap and theme switch | needs a change | [src/lotuspod/features/live/ts/page-swap.ts:546](../../src/lotuspod/features/live/ts/page-swap.ts#L546) announces fresh `pre.mermaid` blocks. [src/lotuspod/core/templates/artifact.html:95](../../src/lotuspod/core/templates/artifact.html#L95) hands them to `mermaid.run`, and line 154 queues an SVG redraw on a theme change. With the scratch listener, republishing Flow from LR to TD announced one fresh block and mounted a vertical Pele diagram. On the view fixture, switching Night to Dawn changed the edge stroke from `#b79cf4` to `#6544c2` on the **same SVG element**. A replacement would need to mount and dispose of diagrams across swaps. CSS token bindings can handle the palette switch. |

## The same page in both renderers

**Diagram cards, Dawn.** Both panels show the first flowchart after clicking B. Mermaid opens the card with two prerequisites and one dependent. Pele shows the four original table rows below the drawing.

![Dawn. Mermaid highlights the arrows into and out of Draw the cards and opens its card. Pele draws the flowchart above the Nodes table.](../images/pele-cards-dawn.png)

**Diagram cards, Night.** The merged, open, ready and waiting nodes have distinct treatments in Mermaid. Pele picks up the Night palette, but its nodes share one treatment.

![Night. Mermaid shows the card and status-colored boxes. Pele shows lavender outlines and the visible Nodes table.](../images/pele-cards-night.png)

**Spot comment, Dawn.** On the spot-comments fixture, a reader boxed Pod and posted “Is this the pod?” through Lotuspod. Both panels load that stored thread from the same local database. On the right, the “On Pod” entry under “Sections that have changed” still opens the comment.

![Mermaid shows mark 1 around Pod with its thread under Flow. Pele shows Pod without a mark and the same comment under Sections that have changed.](../images/pele-spot-comment.png)

## Chromium measurements

Each row starts with one fixture diagram in a fresh headless Chromium 151.0.7922.34 context. **Transfer** is the sum of Chromium Resource Timing’s `transferSize` for renderer JavaScript on a cold load, in bytes including Chromium’s header allowance. A loopback HTTP server served the pinned npm files with gzip level 6, including every requested import. Mermaid used the published page’s `dist/mermaid.esm.min.mjs` entry and ELK loader. Pele used its full `dist/pele.js` ESM entry. Diagrams on one page share modules, so adding rows would overcount a page load.

**Render** is the median of 11 warm draws after one initial draw, measured with `performance.now()` at 1280 × 800 with Lotuspod CSS and the Night palette. Each draw used a fresh pre in a 1096 px content area. Timing started at `mermaid.run({nodes: [pre]})` or `mount(pre, pre.textContent)` and ended after reading the inserted SVG’s bounding rectangle to force layout. The interval excludes network transfer, initial module evaluation, card binding and screen paint.

| Fixture and diagram | Mermaid transfer (B) | Pele transfer (B) | Mermaid render (ms) | Pele render (ms) |
| --- | ---: | ---: | ---: | ---: |
| Cards 1 · Draw the cards | 207,264 | 276,546 | 9.9 | 0.8 |
| Cards 2 · Later subgraph, repeated A | 207,264 | 276,546 | 13.9 | 0.8 |
| Cards 3 · K ↔ R and styled edge | 207,264 | 276,546 | 7.9 | 0.7 |
| Cards 4 · styled nodes and multiline label | 207,264 | 276,546 | 10.0 | 1.0 |
| Layout · Plan, Build and Ship lanes, ELK requested | 892,767 | 276,546 | 37.4 | 4.6 |
| Layout fallback · Write → Publish → Read, default layout | 207,264 | 276,546 | 8.0 | 0.6 |
| View · 14-step release plan | 207,264 | 276,546 | 20.9 | 3.9 |
| View · Small loop, sequence diagram | 186,869 | 276,546 | 3.8 | 0.6 |
| Spot · Agent → Publish → Pod → Reader, LR | 207,264 | 276,546 | 9.4 | 0.7 |
| Spot · same chain republished TD | 207,264 | 276,546 | 8.3 | 0.7 |
| Spot · TD with Pod removed | 207,264 | 276,546 | 8.6 | 0.7 |
| Spot · TD with Reader removed | 207,264 | 276,546 | 7.9 | 0.7 |
| Spot pair · upper, Agent → Pod | 207,264 | 276,546 | 6.4 | 0.7 |
| Spot pair · wide, 16 steps with `useMaxWidth: false` | 207,264 | 276,546 | 23.7 | 3.0 |

For a plain flowchart Chromium fetched 23 Mermaid modules totaling 200,364 compressed body bytes. Pele’s single response had 276,246 compressed body bytes. The ELK fixture triggered 40 Mermaid and plugin requests totaling 880,767 compressed body bytes. Loading only the chunks a diagram needs explains why the plain-flowchart comparison differs from Pele’s headline bundle figures. [Pele’s published comparison](https://pele.run/)

The four card sources, both view sources, the ELK diagram and the default flowchart come from the capture site. The spot rows cover the original, its distinct republished sources and the adjacent pair. Reopening the cards page in the view spec reuses the first four rows. [Capture fixtures](../../tests/capture_site.py#L600) · [Spot study](../../e2e/checks/features/comments/spot-comments.spec.ts#L45) · [Adjacent diagrams](../../e2e/checks/features/comments/spot-comments.spec.ts#L989)

## Recommendation

**Stay on Mermaid.** Pele rendered the 14-step plan in 3.9 ms against Mermaid’s 20.9 ms, and a theme switch reused Pele’s drawing. A plain-diagram switch would still need the shared Expand view fixed, and the tested Pele entry adds 69,282 bytes to a cold ordinary flowchart. The largest transfer saving comes on the page that explicitly asks for ELK, where Pele supplies a different layout. For these fixtures the savings do not justify maintaining two rendering paths or risking the placement of existing comments.
