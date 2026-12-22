import { focusTab } from "./focus";
import { write } from "./fragment";
import { frameOf } from "./frames";
import { askSeen, markSeen } from "./seen";
import { activated, closed, moved, opened, pods, splitted, state, unsplit, widened, type Tab } from "./state";
import { tabOf } from "./strip";

// The island's actions: each writes the state, which draws the strip and
// the frames at once, then writes the address and reads the seen route as
// the change asks.

// The pod's tab added just after the active one, its frame at the address
// its listing link gives with the fragment.
export function add(name: string, hash: string): void {
  const { title, href } = pods.get(name)!;
  opened(name, title, href + hash);
}

// Activating a tab first posts the framed page's revision, and that of a
// pod it brings to show beside it, so what they show counts as read.
export function activate(name: string): void {
  const was = state.shown.value;
  activated(name);
  write();
  tabOf(name)?.tab.scrollIntoView({ block: "nearest", inline: "nearest" });
  for (const each of state.shown.value) {
    if (each !== name && !was.includes(each)) markSeen(each, frameOf(each));
  }
  markSeen(name, frameOf(name));
}

// The open pod right shown beside left, the active one, in the right half,
// and activated there.
export function split(left: string, right: string): void {
  splitted(left, right);
  activate(right);
}

// The window wide enough for two pods side by side, or not: a pod that
// comes to show beside the active one counts as read.
export function widen(matches: boolean): void {
  const was = state.shown.value;
  widened(matches);
  for (const each of state.shown.value) {
    if (!was.includes(each)) markSeen(each, frameOf(each));
  }
}

// The active pod shown alone, the other keeping its tab.
export function join(): void {
  unsplit();
  write();
  askSeen();
}

// Each time the listing shows again, the index's own script is told, so it
// reads its marks and counts again.
export function showListing(): void {
  activated(null);
  write();
  askSeen();
  document.dispatchEvent(new CustomEvent("lotuspod:listing"));
}

// The tab closed, its right neighbour activated if it was active, else its
// left, else the listing; while split, the pod in the other half instead.
export function close(name: string): void {
  const was = state.active.value;
  const at = closed(name);
  if (at < 0) return;
  if (name === was) {
    const tabs = state.tabs.value;
    const beside = state.active.value === name ? null : state.active.value;
    const next = beside ?? tabs[at]?.name ?? tabs[at - 1]?.name ?? null;
    if (next) activate(next);
    else showListing();
  } else {
    write();
    askSeen();
  }
  const now = state.active.value === null ? null : tabOf(state.active.value);
  if (now) focusTab(now.title);
  else document.getElementById("index-search")?.focus();
}

// The tab at from moved to to, its title focused again: a node put back in
// place loses focus. The active tab and the dots stay as they were.
export function move(from: number, to: number): Tab {
  const focused = document.activeElement;
  const tab = moved(from, to);
  write();
  const nodes = tabOf(tab.name);
  if (focused && nodes && nodes.tab.contains(focused)) focusTab(nodes.title);
  return tab;
}
