import { batch, computed, signal, type ReadonlySignal } from "@preact/signals";

// A pod the listing has: its title and its link.
export interface Listed {
  readonly title: string;
  readonly href: string;
}

// An open pod's tab: the pod's name and the title it shows.
export interface Tab {
  readonly name: string;
  readonly title: string;
}

// An open pod's frame: the pod's name and the address it was opened at.
export interface Frame {
  readonly name: string;
  readonly src: string;
}

// A page's entry in the seen route's answer.
export interface SeenEntry {
  readonly seen?: unknown;
  readonly revision?: unknown;
  readonly replies?: unknown;
}

export type Seen = Readonly<Record<string, SeenEntry | undefined>>;

// Two pods side by side: the left half's, the right half's, and the half
// that is active.
export interface Split {
  readonly left: string;
  readonly right: string;
  readonly on: "left" | "right";
}

// The open pods' tabs in strip order and their frames in the order they
// were opened, which a move leaves as it is; whether a pod shows rather than
// the listing; the pod shown alone; the two pods side by side, kept behind
// the listing; whether the window is wide enough to show them; the seen
// route's pages as last answered 200, else null; and what the live region
// last said.
const tabs = signal<readonly Tab[]>([]);
const frames = signal<readonly Frame[]>([]);
const showing = signal(false);
const alone = signal<string | null>(null);
const split = signal<Split | null>(null);
const wide = signal(false);
const seen = signal<Seen | null>(null);
const said = signal("");
// The active pod, null while the listing shows: the split's active half
// while there is one, else the pod shown alone.
const active = computed(() => (!showing.value ? null : split.value ? split.value[split.value.on] : alone.value));
// The pods shown, left first: a narrow window shows the active one alone.
const shown = computed<readonly string[]>(() =>
  !showing.value ? [] : split.value && wide.value ? [split.value.left, split.value.right]
    : active.value === null ? [] : [active.value]);

export const state: {
  readonly tabs: ReadonlySignal<readonly Tab[]>;
  readonly frames: ReadonlySignal<readonly Frame[]>;
  readonly active: ReadonlySignal<string | null>;
  readonly split: ReadonlySignal<Split | null>;
  readonly shown: ReadonlySignal<readonly string[]>;
  readonly seen: ReadonlySignal<Seen | null>;
  readonly said: ReadonlySignal<string>;
} = { tabs, frames, active, split, shown, seen, said };

// Each pod the listing has, by name: read again whenever the listing's rows
// are swapped in, and added to by the finder's choice.
export const pods = new Map<string, Listed>();

export function readPods(): void {
  pods.clear();
  for (const row of document.querySelectorAll<HTMLTableRowElement>(".index-table tbody tr[data-page]")) {
    const link = row.cells[0] ? row.cells[0].querySelector("a[href]") : null;
    if (link) pods.set(row.dataset.page ?? "", { title: (link.textContent ?? "").trim(), href: link.getAttribute("href") ?? "" });
  }
}

export function isOpen(name: string): boolean {
  return tabs.value.some((tab) => tab.name === name);
}

// The pod's tab just after the active one, else last, and its frame after
// every other.
export function opened(name: string, title: string, src: string): void {
  const at = active.value === null ? -1 : tabs.value.findIndex((tab) => tab.name === active.value);
  const next = tabs.value.slice();
  next.splice(at < 0 ? next.length : at + 1, 0, { name, title });
  batch(() => {
    tabs.value = next;
    frames.value = [...frames.value, { name, src }];
  });
}

// The pod's tab and frame gone; where its tab was, else -1. A split it
// was in ends, the pod in the other half left shown alone.
export function closed(name: string): number {
  const at = tabs.value.findIndex((tab) => tab.name === name);
  if (at < 0) return -1;
  batch(() => {
    const was = split.value;
    if (was && (was.left === name || was.right === name)) {
      alone.value = was.left === name ? was.right : was.left;
      split.value = null;
    }
    tabs.value = tabs.value.filter((tab) => tab.name !== name);
    frames.value = frames.value.filter((frame) => frame.name !== name);
  });
  return at;
}

// The tab at from put at to; it is given back.
export function moved(from: number, to: number): Tab {
  const next = tabs.value.slice();
  const [tab] = next.splice(from, 1);
  next.splice(to, 0, tab!);
  tabs.value = next;
  return tab!;
}

// The pod shown, null for the listing, which keeps a split behind it.
// While split, a pod in either half makes that half active, and any other
// takes the active half's place.
export function activated(name: string | null): void {
  batch(() => {
    showing.value = name !== null;
    const was = split.value;
    if (name === null) return;
    if (!was) {
      alone.value = name;
    } else if (name === was.left || name === was.right) {
      const on = name === was.left ? "left" : "right";
      if (on !== was.on) split.value = { ...was, on };
    } else {
      split.value = { ...was, [was.on]: name };
    }
  });
}

// Two open pods side by side, shown once one of them is activated.
export function splitted(left: string, right: string): void {
  split.value = { left, right, on: "left" };
}

export function widened(matches: boolean): void {
  wide.value = matches;
}

// The active half's pod shown alone.
export function unsplit(): void {
  const was = split.value;
  if (!was) return;
  batch(() => {
    alone.value = was[was.on];
    split.value = null;
  });
}

export function answered(pages: Seen | null): void {
  seen.value = pages;
}

// Each open tab titled with its pod's title.
export function retitled(): void {
  tabs.value = tabs.value.map((tab) => {
    const title = pods.get(tab.name)?.title ?? tab.title;
    return title === tab.title ? tab : { name: tab.name, title };
  });
}

export function told(words: string): void {
  said.value = words;
}
