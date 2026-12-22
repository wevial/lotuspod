import { expect, test, type Page } from '@playwright/test';

// Two pods side by side in the index's tabs (lotuspod-index.js): "Split
// view" asks the finder for a pod to show in the right half beside the one
// shown. One half is active, its tab the active tab; a press inside a half
// makes it active, and a pod chosen shows in the active half. Pressed again,
// or once a shown pod's tab closes, the pod left shows alone. The split is
// kept in the address, and under 60rem only the active pod shows. The frames
// are placed by their classes alone: none of them loads again.
const WIDE = { width: 1280, height: 800 };
const NARROW = { width: 800, height: 800 };
test.use({ viewport: WIDE });

const ARTICLE = { name: 'capture-article', title: 'Capture article' };
const CHECKLIST = { name: 'capture-checklist', title: 'Capture checklist' };
const CONTEXT = { name: 'capture-decision-context', title: 'Capture decision context' };
// Long enough to scroll at the window's full width.
const TABLES = { name: 'capture-tables', title: 'Capture tables' };
const SECTIONS = { name: 'capture-sections', title: 'Capture sections' };
type Pod = { name: string; title: string };
type Box = { x: number; y: number; width: number; height: number };

// Errors thrown, in the index and in every frame. Signed out, the routes
// answer 401, which the console reports.
function watch(page: Page) {
  const errors: string[] = [];
  page.on('pageerror', (error) => errors.push(error.message));
  return errors;
}

const bar = (page: Page) => page.locator('.pod-tabs-bar');
const strip = (page: Page) => page.getByRole('group', { name: 'Open pods' });
const tabs = (page: Page) => strip(page).locator('.pod-tab');
const tab = (page: Page, pod: Pod) => strip(page).locator(`.pod-tab[data-page="${pod.name}"]`);
const tabTitle = (page: Page, pod: Pod) => tab(page, pod).locator('button.pod-tab-title');
const close = (page: Page, pod: Pod) => strip(page).getByRole('button', { name: `Close ${pod.title}` });
const splitButton = (page: Page) => bar(page).getByRole('button', { name: 'Split view' });
const findButton = (page: Page) => bar(page).getByRole('button', { name: /Find a pod/ });
const home = (page: Page) => bar(page).getByRole('button', { name: 'Lotuspod', exact: true });
const frame = (page: Page, pod: Pod) => page.locator(`iframe.pod-frame[title="${pod.title}"]`);
const framed = (page: Page, pod: Pod) => page.frameLocator(`iframe.pod-frame[title="${pod.title}"]`);
const finder = (page: Page) => page.getByRole('dialog', { name: 'Find a pod' });
const listingLink = (page: Page, pod: Pod) =>
  page.locator(`.index-table tbody tr[data-page="${pod.name}"] td.episode-title > a`);
const optionFor = (page: Page, pod: Pod) => finder(page).locator(`[role="option"][data-page="${pod.name}"]`);

function openNames(page: Page): Promise<string[]> {
  return tabs(page).evaluateAll((nodes) => nodes.map((node) => (node as HTMLElement).dataset.page ?? ''));
}

async function boxOf(page: Page, pod: Pod): Promise<Box> {
  const box = await frame(page, pod).boundingBox();
  expect(box, `${pod.name} has a box`).not.toBeNull();
  return box!;
}

// The tabs' fragment the index's address holds, from #.
function fragment(page: Page) {
  return new URL(page.url()).hash;
}

// The pods' tabs opened from the address, each frame's page loaded.
async function openTabs(page: Page, address: string, pods: Pod[]) {
  await page.goto(address);
  await expect(strip(page)).toHaveCount(1);
  for (const pod of pods) await expect(framed(page, pod).locator('h1')).toHaveText(pod.title);
}

// The pod alone fills the window under the strip, the active tab, with no
// other frame shown and the split button not pressed.
async function expectAlone(page: Page, pod: Pod, width = WIDE.width) {
  await expect(strip(page).locator('[aria-current="page"]')).toHaveCount(1);
  await expect(tabTitle(page, pod)).toHaveAttribute('aria-current', 'page');
  await expect(page.locator('iframe.pod-frame:visible')).toHaveCount(1);
  await expect(frame(page, pod)).toBeVisible();
  await expect(page.locator('main.index')).toBeHidden();
  await expect(strip(page).locator('.pod-tab--beside')).toHaveCount(0);
  const box = await boxOf(page, pod);
  expect(box.x).toBe(0);
  expect(box.width).toBe(width);
  if (width === WIDE.width) await expect(splitButton(page)).toHaveAttribute('aria-pressed', 'false');
  expect(fragment(page)).not.toContain('split=');
}

// The two pods side by side, left in the left half and right in the right,
// not overlapping; on's tab the active one, the other's marked as shown,
// and the split button pressed.
async function expectSplit(page: Page, left: Pod, right: Pod, on: Pod) {
  const other = on === left ? right : left;
  await expect(strip(page).locator('[aria-current="page"]')).toHaveCount(1);
  await expect(tabTitle(page, on)).toHaveAttribute('aria-current', 'page');
  await expect(tab(page, other)).toHaveClass(/pod-tab--beside/);
  await expect(strip(page).locator('.pod-tab--beside')).toHaveCount(1);
  await expect(page.locator('iframe.pod-frame:visible')).toHaveCount(2);
  await expect(frame(page, left)).toBeVisible();
  await expect(frame(page, right)).toBeVisible();
  await expect(page.locator('main.index')).toBeHidden();
  await expect(splitButton(page)).toHaveAttribute('aria-pressed', 'true');
  const leftBox = await boxOf(page, left);
  const rightBox = await boxOf(page, right);
  expect(leftBox.x).toBe(0);
  expect(leftBox.width).toBe(WIDE.width / 2);
  expect(rightBox.x).toBe(WIDE.width / 2);
  expect(rightBox.x + rightBox.width).toBe(WIDE.width);
  expect(leftBox.y).toBe(rightBox.y);
  expect(leftBox.height).toBe(rightBox.height);
  expect(fragment(page)).toMatch(new RegExp(`&on=${on.name}&split=${left.name},${right.name}(&view=activity)?$`));
}

// Press "Split view" and choose the pod in the finder.
async function splitWith(page: Page, pod: Pod) {
  await splitButton(page).click();
  await expect(finder(page)).toBeVisible();
  await optionFor(page, pod).click();
  await expect(finder(page)).toBeHidden();
}

// Each frame marked, its window and its node: a frame loaded again, or put
// anywhere in the document again, loses the mark.
async function mark(page: Page, pods: Pod[]) {
  for (const pod of pods) {
    await expect.poll(() => frame(page, pod).evaluate((node) =>
      (node as HTMLIFrameElement).contentDocument?.readyState)).toBe('complete');
    await frame(page, pod).evaluate((node) => {
      node.setAttribute('data-kept', '');
      ((node as HTMLIFrameElement).contentWindow as Window & { kept?: string }).kept = 'first load';
    });
  }
  await page.evaluate(() => {
    const box = document.querySelector('.pod-tabs-frames') as HTMLElement & { placed?: number };
    box.placed = 0;
    new MutationObserver((records) => {
      for (const record of records) box.placed! += record.addedNodes.length;
    }).observe(box, { childList: true });
  });
}

async function expectKept(page: Page, pods: Pod[]) {
  for (const pod of pods) {
    expect(await frame(page, pod).evaluate((node) => ({
      attribute: node.hasAttribute('data-kept'),
      marker: ((node as HTMLIFrameElement).contentWindow as (Window & { kept?: string }) | null)?.kept ?? null,
    })), pod.name).toEqual({ attribute: true, marker: 'first load' });
  }
  expect(await page.evaluate(() =>
    (document.querySelector('.pod-tabs-frames') as HTMLElement & { placed?: number }).placed)).toBe(0);
}

// Where the framed page is scrolled to.
function scrolled(page: Page, pod: Pod) {
  return frame(page, pod).evaluate((node) => (node as HTMLIFrameElement).contentWindow!.scrollY);
}

// The first block of the framed page whose top is in its window, marked.
async function anchor(page: Page, pod: Pod) {
  const found = await frame(page, pod).evaluate((node) => {
    const framed = (node as HTMLIFrameElement).contentDocument!;
    const block = Array.from(framed.querySelectorAll('main p, main h2, main h3, main li, main tr'))
      .find((each) => each.getBoundingClientRect().top >= 0 && each.getBoundingClientRect().height > 0);
    block?.setAttribute('data-anchor', '');
    return Boolean(block);
  });
  expect(found, `${pod.name} has a block in view`).toBe(true);
}

// The marked block still showing at the top of the framed page's window,
// the page scrolled: a reflow at another width keeps the reader's place,
// give or take a line.
async function expectAnchored(page: Page, pod: Pod) {
  const at = await frame(page, pod).evaluate((node) => {
    const view = (node as HTMLIFrameElement).contentWindow!;
    const box = view.document.querySelector('[data-anchor]')!.getBoundingClientRect();
    return { scrolled: view.scrollY > 0, top: Math.round(box.top), bottom: Math.round(box.bottom), fold: view.innerHeight };
  });
  expect(at.scrolled, pod.name).toBe(true);
  expect(at.bottom, pod.name).toBeGreaterThan(0);
  expect(at.top, pod.name).toBeLessThan(at.fold / 3);
}

// A press inside the pod's frame, near its bottom left corner, on the page's
// margin: no link, and nothing scrolled into view.
async function pressIn(page: Page, pod: Pod) {
  const box = await boxOf(page, pod);
  await page.mouse.click(box.x + 6, box.y + box.height - 6);
}

test('"Split view" and a pod chosen in the finder show two pods side by side, and a finder closed with none splits nothing', async ({ page }) => {
  const errors = watch(page);
  await openTabs(page, `/#tabs=${ARTICLE.name}&on=${ARTICLE.name}`, [ARTICLE]);
  await expectAlone(page, ARTICLE);
  await expect(splitButton(page)).toBeVisible();
  // Just before "Find a pod".
  expect(await bar(page).locator('button').evaluateAll((nodes) =>
    nodes.slice(-2).map((node) => node.getAttribute('aria-label') ?? node.className)))
    .toEqual(['Split view', 'pod-tabs-find']);

  // Closed with none chosen: one pod still, and the finder opened again
  // opens a pod alone.
  await splitButton(page).click();
  await expect(finder(page)).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(finder(page)).toBeHidden();
  await expectAlone(page, ARTICLE);
  await findButton(page).click();
  await optionFor(page, CHECKLIST).click();
  await expectAlone(page, CHECKLIST);
  expect(await openNames(page)).toEqual([ARTICLE.name, CHECKLIST.name]);
  await expect(framed(page, CHECKLIST).locator('h1')).toHaveText(CHECKLIST.title);

  // The pod already shown, chosen, splits nothing.
  await splitWith(page, CHECKLIST);
  await expectAlone(page, CHECKLIST);

  // A pod open in a tab goes in the right half, the pod shown keeping the
  // left, and the chosen pod's tab has focus.
  await tabTitle(page, ARTICLE).click();
  await expectAlone(page, ARTICLE);
  await splitWith(page, CHECKLIST);
  await expectSplit(page, ARTICLE, CHECKLIST, CHECKLIST);
  await expect(tabTitle(page, CHECKLIST)).toBeFocused();

  // A pod not yet open gets its tab just after the active one.
  await splitButton(page).click();
  await expectAlone(page, CHECKLIST);
  await splitWith(page, CONTEXT);
  await expectSplit(page, CHECKLIST, CONTEXT, CONTEXT);
  expect(await openNames(page)).toEqual([ARTICLE.name, CHECKLIST.name, CONTEXT.name]);
  await expect(framed(page, CONTEXT).locator('h1')).toHaveText(CONTEXT.title);
  await expect(tabTitle(page, CONTEXT)).toBeFocused();
  expect(errors).toEqual([]);
});

test('a press in a half makes it active, and a pod chosen there shows in that half', async ({ page }) => {
  const errors = watch(page);
  await openTabs(page, `/#tabs=${ARTICLE.name},${CHECKLIST.name},${CONTEXT.name}&on=${ARTICLE.name}`,
    [ARTICLE, CHECKLIST, CONTEXT]);
  await splitWith(page, CHECKLIST);
  await expectSplit(page, ARTICLE, CHECKLIST, CHECKLIST);
  await mark(page, [ARTICLE, CHECKLIST, CONTEXT]);

  await pressIn(page, ARTICLE);
  await expectSplit(page, ARTICLE, CHECKLIST, ARTICLE);
  await tabTitle(page, CONTEXT).click();
  await expectSplit(page, CONTEXT, CHECKLIST, CONTEXT);
  await expect(frame(page, ARTICLE)).toBeHidden();
  await expect(tab(page, ARTICLE)).toHaveCount(1);

  // The other half's pod picked: that half is active, and no pod moves.
  await tabTitle(page, CHECKLIST).click();
  await expectSplit(page, CONTEXT, CHECKLIST, CHECKLIST);

  // A link clicked in the left half opens its pod there, though the right
  // half was active.
  await framed(page, CONTEXT).getByRole('link', { name: 'the pump notes' }).first().click();
  await expectSplit(page, ARTICLE, CHECKLIST, ARTICLE);
  expect(await openNames(page)).toEqual([ARTICLE.name, CHECKLIST.name, CONTEXT.name]);

  // Focus moved into a half by key makes it active too.
  await framed(page, CHECKLIST).locator('a[href]').first().focus();
  await expectSplit(page, ARTICLE, CHECKLIST, CHECKLIST);

  // The other half's pod chosen in the finder: that half is active, and no
  // pod moves.
  await findButton(page).click();
  await optionFor(page, ARTICLE).click();
  await expectSplit(page, ARTICLE, CHECKLIST, ARTICLE);

  // The listing over both, then a tab picked there: both halves again.
  await home(page).click();
  await expect(page.locator('main.index')).toBeVisible();
  await expect(page.locator('iframe.pod-frame:visible')).toHaveCount(0);
  await expect(splitButton(page)).toHaveCount(0);
  await tabTitle(page, ARTICLE).click();
  await expectSplit(page, ARTICLE, CHECKLIST, ARTICLE);

  // A listing row too: its pod in the active half, the other half kept.
  await home(page).click();
  await expect(page.locator('main.index')).toBeVisible();
  await listingLink(page, CONTEXT).click();
  await expectSplit(page, CONTEXT, CHECKLIST, CONTEXT);
  await home(page).click();
  await listingLink(page, CHECKLIST).click();
  await expectSplit(page, CONTEXT, CHECKLIST, CHECKLIST);
  await expectKept(page, [ARTICLE, CHECKLIST, CONTEXT]);
  expect(errors).toEqual([]);
});

test('"Split view" pressed again, or a shown pod\'s tab closed, leaves one pod filling the window', async ({ page }) => {
  const errors = watch(page);
  await openTabs(page, `/#tabs=${ARTICLE.name},${CHECKLIST.name},${CONTEXT.name}&on=${ARTICLE.name}`,
    [ARTICLE, CHECKLIST, CONTEXT]);
  await splitWith(page, CHECKLIST);
  await pressIn(page, ARTICLE);
  await expectSplit(page, ARTICLE, CHECKLIST, ARTICLE);

  await splitButton(page).click();
  await expectAlone(page, ARTICLE);
  expect(await openNames(page)).toEqual([ARTICLE.name, CHECKLIST.name, CONTEXT.name]);

  // The active pod's tab closed: the other one fills the window.
  await splitWith(page, CONTEXT);
  await expectSplit(page, ARTICLE, CONTEXT, CONTEXT);
  await close(page, CONTEXT).click();
  await expectAlone(page, ARTICLE);
  await expect(tabTitle(page, ARTICLE)).toBeFocused();
  expect(await openNames(page)).toEqual([ARTICLE.name, CHECKLIST.name]);

  // The other pod's tab closed: the active one fills the window.
  await splitWith(page, CHECKLIST);
  await expectSplit(page, ARTICLE, CHECKLIST, CHECKLIST);
  await close(page, ARTICLE).click();
  await expectAlone(page, CHECKLIST);
  expect(await openNames(page)).toEqual([CHECKLIST.name]);
  expect(errors).toEqual([]);
});

test('splitting, changing the active half and unsplitting load no frame again and keep each pod\'s scroll position', async ({ page }) => {
  const errors = watch(page);
  await openTabs(page, `/#tabs=${TABLES.name},${SECTIONS.name}&on=${SECTIONS.name}`, [TABLES, SECTIONS]);
  // Each pod scrolled down its page, the block then at its top kept.
  for (const pod of [SECTIONS, TABLES]) {
    await tabTitle(page, pod).click();
    await expect.poll(() => frame(page, pod).evaluate((node) =>
      (node as HTMLIFrameElement).contentDocument?.readyState)).toBe('complete');
    await expect(async () => {
      await frame(page, pod).evaluate((node) => (node as HTMLIFrameElement).contentWindow!.scrollTo(0, 300));
      expect(await scrolled(page, pod)).toBe(300);
    }).toPass();
    await anchor(page, pod);
  }
  await mark(page, [TABLES, SECTIONS]);

  // Half as wide, each page reflows around the block it was at.
  await splitWith(page, SECTIONS);
  await expectSplit(page, TABLES, SECTIONS, SECTIONS);
  await expectKept(page, [TABLES, SECTIONS]);
  for (const pod of [TABLES, SECTIONS]) await expectAnchored(page, pod);

  // The active half changed: neither page moves at all.
  const split = { tables: await scrolled(page, TABLES), sections: await scrolled(page, SECTIONS) };
  await tabTitle(page, TABLES).click();
  await expectSplit(page, TABLES, SECTIONS, TABLES);
  await pressIn(page, SECTIONS);
  await expectSplit(page, TABLES, SECTIONS, SECTIONS);
  await expectKept(page, [TABLES, SECTIONS]);
  expect({ tables: await scrolled(page, TABLES), sections: await scrolled(page, SECTIONS) }).toEqual(split);

  // Whole again, hidden or shown.
  await splitButton(page).click();
  await expectAlone(page, SECTIONS);
  await expectKept(page, [TABLES, SECTIONS]);
  for (const pod of [TABLES, SECTIONS]) await expectAnchored(page, pod);
  await tabTitle(page, TABLES).click();
  await expectAlone(page, TABLES);
  await expectAnchored(page, TABLES);
  await expectKept(page, [TABLES, SECTIONS]);
  expect(errors).toEqual([]);
});

test('a reload shows the same pods in the same halves, and a split naming a pod not listed opens the active pod alone', async ({ page }) => {
  const errors = watch(page);
  await openTabs(page, `/#tabs=${ARTICLE.name},${CHECKLIST.name}&on=${ARTICLE.name}`, [ARTICLE, CHECKLIST]);
  await splitWith(page, CHECKLIST);
  await pressIn(page, ARTICLE);
  await expectSplit(page, ARTICLE, CHECKLIST, ARTICLE);
  expect(fragment(page)).toBe(`#tabs=${ARTICLE.name},${CHECKLIST.name}&on=${ARTICLE.name}&split=${ARTICLE.name},${CHECKLIST.name}`);

  await page.reload();
  await expect(strip(page)).toHaveCount(1);
  await expectSplit(page, ARTICLE, CHECKLIST, ARTICLE);
  for (const pod of [ARTICLE, CHECKLIST]) await expect(framed(page, pod).locator('h1')).toHaveText(pod.title);

  // The right half active, and the listing's Recent activity view after it.
  await page.goto('about:blank');
  await page.goto(`/#tabs=${ARTICLE.name},${CHECKLIST.name}&on=${CHECKLIST.name}&split=${ARTICLE.name},${CHECKLIST.name}&view=activity`);
  await expect(strip(page)).toHaveCount(1);
  await expectSplit(page, ARTICLE, CHECKLIST, CHECKLIST);
  expect(fragment(page)).toMatch(/&split=capture-article,capture-checklist&view=activity$/);

  // A pod the listing does not have: the active pod alone, as ever.
  await page.goto('about:blank');
  await page.goto(`/#tabs=${ARTICLE.name},no-such-pod&on=${ARTICLE.name}&split=${ARTICLE.name},no-such-pod`);
  await expect(strip(page)).toHaveCount(1);
  await expectAlone(page, ARTICLE);
  expect(fragment(page)).toBe(`#tabs=${ARTICLE.name}&on=${ARTICLE.name}`);

  // Listed, but on neither of the two: dropped too.
  await page.goto('about:blank');
  await page.goto(`/#tabs=${ARTICLE.name},${CHECKLIST.name},${CONTEXT.name}&on=${CONTEXT.name}` +
    `&split=${ARTICLE.name},${CHECKLIST.name}`);
  await expect(strip(page)).toHaveCount(1);
  await expectAlone(page, CONTEXT);
  expect(errors).toEqual([]);
});

test('a narrow window shows the active pod alone, and both halves again once wide', async ({ page }) => {
  const errors = watch(page);
  await openTabs(page, `/#tabs=${ARTICLE.name},${CHECKLIST.name}&on=${ARTICLE.name}`, [ARTICLE, CHECKLIST]);
  await splitWith(page, CHECKLIST);
  await expectSplit(page, ARTICLE, CHECKLIST, CHECKLIST);

  await page.setViewportSize(NARROW);
  await expect(splitButton(page)).toBeHidden();
  await expect(page.locator('iframe.pod-frame:visible')).toHaveCount(1);
  await expect(frame(page, CHECKLIST)).toBeVisible();
  await expect(frame(page, ARTICLE)).toBeHidden();
  const box = await boxOf(page, CHECKLIST);
  expect(box.x).toBe(0);
  expect(box.width).toBe(NARROW.width);
  await expect(tabTitle(page, CHECKLIST)).toHaveAttribute('aria-current', 'page');
  await expect(strip(page).locator('.pod-tab--beside')).toHaveCount(0);

  // The pod hidden is not read: the listing left for the active pod posts
  // its opening alone, and widening the window posts the other's.
  const posted: string[] = [];
  page.on('request', (request) => {
    if (new URL(request.url()).pathname === '/api/seen' && request.method() === 'POST') {
      posted.push(request.postDataJSON()?.page ?? '');
    }
  });
  await home(page).click();
  await expect(page.locator('main.index')).toBeVisible();
  await tabTitle(page, CHECKLIST).click();
  await expect(frame(page, CHECKLIST)).toBeVisible();
  await expect.poll(() => posted).toContain(CHECKLIST.name);
  await expect(frame(page, ARTICLE)).toBeHidden();
  expect(posted).not.toContain(ARTICLE.name);

  await page.setViewportSize(WIDE);
  await expect(splitButton(page)).toBeVisible();
  await expectSplit(page, ARTICLE, CHECKLIST, CHECKLIST);
  await expect.poll(() => posted).toContain(ARTICLE.name);
  expect(errors).toEqual([]);
});
