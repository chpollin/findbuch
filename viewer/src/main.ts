/// <reference types="vite/client" />
// The viewer of a Findbuch case, a work page in a fixed reading order: the sentence with the work bar, the work list,
// the matrix of not-knowing and the parties per source (knowledge/design.md, Work page). It loads the list of cases and one
// prebuilt projection, keeps the shared state in the address fragment, and draws the page from it. Every relation,
// status, state and count comes from the projection (knowledge/viewer-contract.md); the page counts, sorts and dims.
// Every colour, type and spacing value comes from design/tokens.css, and every role word from design/labels.json,
// which both live outside viewer/ and enter the build through the imports below (vite.config.ts allows the folder).
import '../../design/tokens.css';
import './styles.css';
import modelLabels from '../../design/labels.json';
import { renderHead, renderMultiples } from './bar.ts';
import { contextOf, type PageContext } from './context.ts';
import { type CaseEntry, contractProblems, type Projection } from './contract.ts';
import { el } from './dom.ts';
import { dateWords, type Lang, type ModelLabels, wordsFor } from './labels.ts';
import { renderList } from './list.ts';
import { filterActive, matches, type Part } from './marks.ts';
import { renderMatrix } from './matrix.ts';
import { movePartyFocus, renderParties } from './parties.ts';
import { readHash, type ViewState, writeHash } from './state.ts';

const LABELS = modelLabels as unknown as ModelLabels;
const $ = <T extends HTMLElement = HTMLElement>(id: string): T => document.getElementById(id) as T;
const LOCAL = new Set(['localhost', '127.0.0.1', '[::1]']);
const NARROW = matchMedia('(max-width: 40rem)');
const REDUCED = matchMedia('(prefers-reduced-motion: reduce)');
const TIP_DELAY = 350;
const SECTIONS = ['work', 'list-section', 'nk-section', 'parties'];

// Another index or projection only on the local machine and from the same origin, so that the owner can open the
// projection of a private build locally while the address of a published copy can never point the
// page at other data.
function localOverride(name: string): string | null {
  const asked = new URLSearchParams(location.search).get(name);
  if (!asked || !LOCAL.has(location.hostname)) return null;
  const url = new URL(asked, location.href);
  return url.origin === location.origin ? url.href : null;
}

async function fetchJson(url: string): Promise<unknown> {
  if (new URL(url, location.href).origin !== location.origin) throw new Error('Origin');
  const response = await fetch(url, { mode: 'same-origin', redirect: 'error' });
  if (!response.ok) throw new Error(`${response.status}`);
  return response.json();
}

async function loadCases(): Promise<CaseEntry[]> {
  const single = localOverride('data');
  if (single) return [{ key: 'local', title: 'local', file: single }];
  const index = (await fetchJson(localOverride('cases') ?? 'cases/index.json')) as { cases?: CaseEntry[] };
  return Array.isArray(index.cases) ? index.cases : [];
}

/** A failure the reader gets as one sentence in the language of the page; the sections and every control that would
 * have nothing to act on leave the page. */
function showError(text: string, lang: Lang): void {
  document.documentElement.lang = lang;
  const box = $('error');
  box.textContent = text;
  box.hidden = false;
  for (const id of [...SECTIONS, 'switches']) $(id).hidden = true;
  $('foot').textContent = '';
  document.body.dataset.ready = 'error';
}

// Tooltips. One tooltip of one line beside its target. It opens at once on keyboard focus, after a pause on hover,
// and with a tap on touch, and closes on leave, blur, Escape and a mouse click. It holds nothing a task needs
// (yardstick rule 30).
let tipTimer = 0;
function showTip(target: HTMLElement): void {
  const text = target.dataset.tip;
  if (!text) return;
  const tip = $('tip');
  tip.textContent = text;
  tip.hidden = false;
  const r = target.getBoundingClientRect();
  const width = tip.offsetWidth;
  const viewport = document.documentElement.clientWidth;
  const below = r.bottom + 6 + tip.offsetHeight < innerHeight;
  tip.style.left = `${Math.min(Math.max(8, r.left), viewport - width - 8)}px`;
  tip.style.top = `${below ? r.bottom + 6 : r.top - tip.offsetHeight - 6}px`;
  target.setAttribute('aria-describedby', 'tip');
}
function hideTip(): void {
  clearTimeout(tipTimer);
  $('tip').hidden = true;
  for (const t of document.querySelectorAll('[aria-describedby="tip"]')) t.removeAttribute('aria-describedby');
}
let pointerKind = 'mouse';
function wireTips(): void {
  const tipped = (e: Event) => (e.target as Element | null)?.closest?.<HTMLElement>('[data-tip]') ?? null;
  document.addEventListener('pointerover', (e) => {
    const t = tipped(e);
    clearTimeout(tipTimer);
    if (t && e.pointerType === 'mouse') tipTimer = window.setTimeout(() => showTip(t), TIP_DELAY);
  });
  document.addEventListener('pointerout', (e) => {
    const t = tipped(e);
    if (!t || t.contains(e.relatedTarget as Node | null) || t.matches(':focus-visible')) return;
    hideTip();
  });
  document.addEventListener('pointerdown', (e) => {
    pointerKind = e.pointerType;
    hideTip();
  });
  document.addEventListener('focusin', (e) => {
    const t = tipped(e);
    if (t?.matches(':focus-visible')) showTip(t);
    else hideTip();
  });
  document.addEventListener('focusout', hideTip);
  // On touch a tap explains what it pressed, since a finger cannot hover.
  document.addEventListener('click', (e) => {
    const t = tipped(e);
    if (t && pointerKind === 'touch') showTip(t);
  });
}

let current: { dispose: () => void } | null = null;

let imported: unknown;

function showImport(lang: Lang) {
  document.documentElement.lang = lang;
  for (const id of [...SECTIONS, 'switches']) $(id).hidden = true;
  $('import').hidden = false;
  if (lang === 'en') {
    $('import-title').textContent = 'Open a finding aid';
    $('import-note').textContent = 'Choose a local Findbuch projection in JSON format. The file stays in this browser.';
  }
  document.body.dataset.ready = 'import';
}

async function open(cases: CaseEntry[], state: ViewState, search = ''): Promise<void> {
  const entry = cases.find((c) => c.key === state.case) ?? cases[0];
  const fallback: Lang = state.lang ?? 'de';
  if (!entry) {
    showImport(fallback);
    return;
  }
  const data = entry.file ? await fetchJson(new URL(entry.file, new URL('cases/', location.href)).href) : imported;
  current?.dispose();
  current = null;
  const problems = contractProblems(data);
  if (problems.length) {
    const lang = state.lang ?? ((data as { case?: { language?: string } })?.case?.language === 'en' ? 'en' : 'de');
    // The problems name fields of the contract and go to the console for whoever builds the projection.
    console.warn('Projection refused:', problems.join(', '));
    showError(wordsFor(lang, LABELS).contractError, lang);
    return;
  }
  const projection = data as Projection;
  if (import.meta.env.MODE !== 'test' && projection.case.invented !== false) {
    showImport(fallback);
    showError(
      fallback === 'de'
        ? 'Bitte eine Projektion mit echten Bestandsdaten auswählen.'
        : 'Select a projection with real records.',
      fallback,
    );
    return;
  }
  if (entry.file && projection.release !== 'public' && !LOCAL.has(location.hostname)) {
    showError(wordsFor(fallback, LABELS).contractError, fallback);
    return;
  }
  // Keep local search terms out of URLs and never carry them to a different case.
  $<HTMLInputElement>('part-query').value = search;
  current = start(projection, cases, entry.key, state);
  $('import').hidden = true;
}

function start(data: Projection, cases: CaseEntry[], caseKey: string, initial: ViewState) {
  const lang: Lang = initial.lang ?? data.case.language;
  const w = wordsFor(lang, LABELS);
  let ctx: PageContext = contextOf(data, w, NARROW.matches);
  const state: ViewState = { ...initial, case: cases.length > 1 ? caseKey : null };
  const cleanups: (() => void)[] = [];
  const listen = <E extends Event>(node: EventTarget, type: string, fn: (e: E) => void) => {
    node.addEventListener(type, fn as EventListener);
    cleanups.push(() => node.removeEventListener(type, fn as EventListener));
  };
  const sanitise = () => {
    if (state.holder && !ctx.holders.has(state.holder)) state.holder = null;
    if (state.source && !data.sources.some((s) => s.key === state.source)) state.source = null;
    if (state.part && !ctx.byK.has(state.part)) state.part = null;
  };
  sanitise();

  document.documentElement.lang = lang;
  document.title = data.case.title;
  $('error').hidden = true;
  for (const id of [...SECTIONS, 'switches']) $(id).hidden = false;
  const title = $('title');
  title.textContent = data.case.title;
  title.lang = data.case.language;
  $('invented').textContent = data.case.invented ? w.invented : '';
  const caseSelect = $<HTMLSelectElement>('case');
  $('case-label').hidden = cases.length < 2;
  $('case-word').textContent = w.caseSwitch;
  caseSelect.replaceChildren(...cases.map((c) => el('option', { value: c.key, text: c.title })));
  caseSelect.value = caseKey;
  const langButton = $('lang');
  langButton.textContent = w.otherLanguage;
  langButton.lang = w.otherLang;
  $('bar').setAttribute('role', 'group');
  $('bar').setAttribute('aria-label', w.barLabel);
  $('list-section').setAttribute('aria-label', w.listLabel);
  $('nk-heading').textContent = w.nkHeading;
  $('parties-heading').textContent = w.partiesHeading;
  $('foot').textContent =
    `${[w.footerBuilt(dateWords(data.built, lang)), w.release[data.release]].join(', ')}. ${w.notListed}`;
  const empty = !data.sources.length;
  // An empty case says so in one sentence and shows nothing else.
  for (const id of ['list-section', 'nk-section', 'parties']) $(id).hidden = empty;

  const list = $<HTMLTableElement>('list');
  const live = $('live');
  const query = $<HTMLInputElement>('part-query');
  const prompt = lang === 'de' ? 'Quelle oder Quellenteil suchen' : 'Find a source or part';
  query.setAttribute('aria-label', prompt);
  query.placeholder = prompt;
  $('find-parts').hidden = !ctx.multiples;
  const titles = new Map(ctx.parts.map((p) => [p.k, ctx.partTitle(p).toLocaleLowerCase(lang)]));
  function searchList() {
    if (!ctx.multiples) return;
    const term = query.value.trim().toLocaleLowerCase(lang);
    const statuses = new Set<string>();

    let count = 0;
    for (const row of list.querySelectorAll<HTMLTableRowElement>('tr.part, tr.detail-row')) {
      const k = row.dataset.k ?? row.dataset.detail ?? '';
      row.hidden = !!term && !titles.get(k)?.includes(term);
      if (!row.hidden && row.dataset.k) {
        count++;
        statuses.add(ctx.byK.get(k)?.status ?? '');
      }
    }
    for (const heading of list.querySelectorAll<HTMLTableRowElement>('tr.status-row')) {
      heading.hidden = !statuses.has(heading.dataset.status ?? '');
    }
    // Source-wide gaps and parties cannot be assigned to a matching part.
    for (const id of ['nk-section', 'parties']) $(id).hidden = empty || !!term;
    $('part-total').hidden = !term || count === ctx.parts.length;
    $('part-total').textContent =
      w.num(count) +
      (lang === 'de'
        ? count === 1
          ? ' Quellenteil'
          : ' Quellenteile'
        : count === 1
          ? ' source part'
          : ' source parts');
  }
  listen(query, 'input', searchList);

  function render() {
    // A dense case keeps the short form of the uncounted extent in the narrow stacked rows.
    document.body.classList.toggle('dense', ctx.multiples);
    renderHead(ctx, $('lead'), $('bar'), $('samples'), state.holder);
    renderMultiples(ctx, $('multiples'));
    // Identical marks add no distinctions. Keep the existing status and holder filters.
    if (ctx.multiples && new Set(ctx.parts.map((p) => p.status)).size === 1) $('multiples').hidden = true;
    renderList(ctx, list, state.part);
    renderMatrix(ctx, $<HTMLTableElement>('matrix'));
    renderParties(ctx, $('parties-list'));
    applyFilter();
    resetRoving();
  }

  // Filters dim and never remove. A status, a holder, a producer, a survey state and a source can be active at once.
  function applyFilter() {
    searchList();
    const active = filterActive(state);
    const hit = (p: Part | undefined) => !active || (p !== undefined && matches(p, state));
    for (const node of document.querySelectorAll<HTMLElement>(
      '#list tr.part, #bar .cell[data-k], #multiples .cell[data-k]',
    ))
      node.classList.toggle('is-dim', !hit(ctx.byK.get(node.dataset.k ?? '')));
    for (const tr of document.querySelectorAll<HTMLElement>('#list tr.status-row'))
      tr.classList.toggle('is-dim', active && !ctx.parts.some((p) => p.status === tr.dataset.status && hit(p)));
    for (const b of document.querySelectorAll<HTMLElement>('#bar .key'))
      b.setAttribute('aria-pressed', String(state.status === b.dataset.status));
    for (const b of document.querySelectorAll<HTMLElement>('#samples .producer'))
      b.setAttribute('aria-pressed', String(state.producer === b.dataset.producer));
    for (const m of document.querySelectorAll<HTMLElement>('#multiples .mult'))
      m.classList.toggle('is-dim', Boolean(state.holder) && m.dataset.holder !== state.holder);
    const sources = new Set(ctx.parts.filter(hit).map((p) => p.source.key));
    for (const tr of document.querySelectorAll<HTMLElement>('#matrix tbody tr'))
      tr.classList.toggle('is-dim', active && !sources.has(tr.dataset.source ?? ''));
    for (const item of document.querySelectorAll<HTMLElement>('#matrix .m-item'))
      item.setAttribute(
        'aria-pressed',
        String(state.source === item.dataset.source && state.state === item.dataset.kind),
      );
    const select = document.getElementById('holder-filter') as HTMLSelectElement | null;
    if (select) select.value = state.holder ?? '';
    live.textContent = active ? w.matching(w.num(ctx.parts.filter(hit).length), w.num(ctx.parts.length)) : '';
    history.replaceState(null, '', writeHash(state) || location.pathname + location.search);
  }

  const clearFilter = () => {
    query.value = '';
    state.status = null;
    state.holder = null;
    state.producer = null;
    state.state = null;
    state.source = null;
    applyFilter();
  };

  const firstMatchIntoView = () => {
    const first = [...list.querySelectorAll<HTMLElement>('tr.part')].find(
      (tr) => !tr.hidden && !tr.classList.contains('is-dim'),
    );
    first?.scrollIntoView({ block: 'nearest', behavior: REDUCED.matches ? 'auto' : 'smooth' });
  };

  // Linked highlighting: a row lights its cell in the bar and its source in the matrix, a cell lights its row.
  const light = (k: string, on: boolean) => {
    const p = ctx.byK.get(k);
    if (!p) return;
    for (const c of document.querySelectorAll(`.cell[data-k="${CSS.escape(k)}"]`)) c.classList.toggle('is-lit', on);
    for (const tr of document.querySelectorAll(`#list tr.part[data-k="${CSS.escape(k)}"]`))
      tr.classList.toggle('is-lit', on);
    for (const tr of document.querySelectorAll(`#matrix tbody tr[data-source="${CSS.escape(p.source.key)}"]`))
      tr.classList.toggle('is-lit', on);
  };
  const lit = (e: Event) => (e.target as Element).closest?.<HTMLElement>('#list tr.part, .cell[data-k]');
  listen<Event>(document, 'pointerover', (e) => {
    const t = lit(e);
    if (t?.dataset.k) light(t.dataset.k, true);
  });
  listen<Event>(document, 'pointerout', (e) => {
    const t = lit(e);
    if (t?.dataset.k) light(t.dataset.k, false);
  });
  listen<Event>(document, 'focusin', (e) => {
    const t = lit(e);
    if (t?.dataset.k) light(t.dataset.k, true);
  });
  listen<Event>(document, 'focusout', (e) => {
    const t = lit(e);
    if (t?.dataset.k) light(t.dataset.k, false);
  });

  const cellsInOrder = () =>
    [...document.querySelectorAll<HTMLElement>('#bar .cell[data-k], #multiples .cell[data-k]')].filter(
      (c) => c.getClientRects().length,
    );
  function resetRoving() {
    for (const c of document.querySelectorAll<HTMLElement>('.cell[data-k]')) c.tabIndex = -1;
    const first = cellsInOrder()[0];
    if (first) first.tabIndex = 0;
  }
  function activateCell(cell: HTMLElement) {
    const p = ctx.byK.get(cell.dataset.k ?? '');
    if (!p) return;
    const holder = cell.closest('#multiples') ? p.holder : state.holder;
    const same = state.status === p.status && state.holder === holder;
    state.status = same ? null : p.status;
    state.holder = same ? null : holder;
    applyFilter();
    if (!same) firstMatchIntoView();
  }
  function toggleNk(item: HTMLElement) {
    const same = state.source === item.dataset.source && state.state === item.dataset.kind;
    state.source = same ? null : (item.dataset.source ?? null);
    state.state = same ? null : ((item.dataset.kind as ViewState['state']) ?? null);
    applyFilter();
    if (!same) firstMatchIntoView();
    item.focus();
  }
  // A row opens its detail directly below itself, so that the row stays in view on every screen.
  function toggleDetail(k: string) {
    state.part = state.part === k ? null : k;
    renderList(ctx, list, state.part);
    applyFilter();
    list.querySelector<HTMLElement>(`tr.part[data-k="${CSS.escape(k)}"]`)?.focus({ preventScroll: true });
  }

  listen<MouseEvent>(document, 'click', (e) => {
    const target = e.target as Element;
    const key = target.closest<HTMLElement>('#bar .key');
    if (key) {
      state.status = state.status === key.dataset.status ? null : ((key.dataset.status as ViewState['status']) ?? null);
      applyFilter();
      return;
    }
    const producer = target.closest<HTMLElement>('#samples .producer');
    if (producer) {
      const kind = producer.dataset.producer as ViewState['producer'];
      state.producer = state.producer === kind ? null : (kind ?? null);
      applyFilter();
      return;
    }
    const cell = target.closest<HTMLElement>('#bar .cell[data-k], #multiples .cell[data-k]');
    if (cell) {
      activateCell(cell);
      return;
    }
    const item = target.closest<HTMLElement>('#matrix .m-item');
    if (item) {
      toggleNk(item);
      return;
    }
    const row = target.closest<HTMLElement>('#list tr.part');
    if (row?.dataset.k && !target.closest('a, select')) toggleDetail(row.dataset.k);
  });
  listen<KeyboardEvent>(document, 'keydown', (e) => {
    const target = e.target as Element;
    if (e.key === 'Escape') {
      hideTip();
      // Escape closes the detail where focus stands in it or on its row, and otherwise clears every filter.
      const at = target.closest?.<HTMLElement>('#list tr.part, #list tr.detail-row');
      const k = at?.dataset.k ?? at?.dataset.detail;
      if (state.part && k === state.part) toggleDetail(k);
      else clearFilter();
      return;
    }
    if (movePartyFocus(e)) return;
    const cell = target.closest?.<HTMLElement>('.cell[data-k]');
    if (cell) {
      const cells = cellsInOrder();
      const i = cells.indexOf(cell);
      const next = (
        {
          ArrowRight: i + 1,
          ArrowDown: i + 1,
          ArrowLeft: i - 1,
          ArrowUp: i - 1,
          Home: 0,
          End: cells.length - 1,
        } as Record<string, number>
      )[e.key];
      const to = next === undefined ? undefined : cells[next];
      if (to) {
        e.preventDefault();
        cell.tabIndex = -1;
        to.tabIndex = 0;
        to.focus();
      } else if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        activateCell(cell);
        cell.focus();
      }
      return;
    }
    if (e.key !== 'Enter' && e.key !== ' ') return;
    const item = target.closest?.<HTMLElement>('#matrix .m-item');
    if (item) {
      e.preventDefault();
      toggleNk(item);
      return;
    }
    if (target.matches?.('#list tr.part')) {
      e.preventDefault();
      toggleDetail((target as HTMLElement).dataset.k ?? '');
    }
  });
  listen<Event>(document, 'change', (e) => {
    const target = e.target as HTMLElement;
    if (target.id === 'holder-filter') {
      state.holder = (target as HTMLSelectElement).value || null;
      applyFilter();
      if (state.holder) firstMatchIntoView();
    }
  });
  listen(caseSelect, 'change', () => {
    void open(cases, { ...state, case: caseSelect.value, holder: null, source: null, part: null });
  });
  // The language switch rebuilds the page in the other language and keeps every other part of the state.
  listen(langButton, 'click', () => {
    void open(cases, { ...state, case: caseKey, lang: w.otherLang }, query.value).then(() => $('lang').focus());
  });
  function showLinkedPart() {
    // Leave room for the source immediately below the linked row.
    if (state.part)
      list.querySelector(`tr.part[data-k="${CSS.escape(state.part)}"]`)?.scrollIntoView({ block: 'center' });
  }
  listen(window, 'hashchange', () => {
    const next = readHash(location.hash);
    if (
      (next.case && next.case !== caseKey && cases.some((c) => c.key === next.case)) ||
      (next.lang && next.lang !== lang)
    ) {
      void open(cases, next, next.case && next.case !== caseKey ? '' : query.value);
      return;
    }
    const reopen = next.part !== state.part;
    Object.assign(state, next, { case: state.case, lang: state.lang });
    sanitise();
    if (reopen) renderList(ctx, list, state.part);
    applyFilter();
    if (reopen) showLinkedPart();
  });
  // The narrow layout writes dates in numbers, so the page is drawn again when the width crosses it.
  listen(NARROW, 'change', () => {
    ctx = contextOf(data, w, NARROW.matches);
    render();
  });

  render();
  showLinkedPart();
  document.body.dataset.ready = empty ? 'empty' : 'work';

  return {
    dispose() {
      hideTip();
      for (const c of cleanups) c();
      document.body.dataset.ready = '';
    },
  };
}

const input = $<HTMLInputElement>('projection');
input.onchange = async () => {
  const file = input.files?.[0];
  if (!file) return;
  const state = readHash(location.hash);
  const lang = state.lang ?? 'de';
  input.disabled = true;
  try {
    imported = JSON.parse(await file.text());
    await open([{ key: 'local', title: '', file: '' }], state);
  } catch {
    showError(wordsFor(lang, LABELS).contractError, lang);
  } finally {
    input.value = '';
    input.disabled = false;
  }
};

wireTips();
loadCases()
  .then((cases) => open(cases, readHash(location.hash)))
  .catch((err: unknown) => {
    const lang = readHash(location.hash).lang ?? 'de';
    console.warn(err);
    showError(wordsFor(lang, LABELS).loadError(err instanceof Error ? err.message : String(err)), lang);
  });
