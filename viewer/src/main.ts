// The viewer of a Findbuch case. It loads the list of cases and one prebuilt projection, keeps the shared state in
// the address fragment, and draws the landscape, the table and the detail from it. Every relation, status, state and
// count comes from the projection (knowledge/viewer-contract.md); the page filters, draws and counts filter matches.
// Every colour, type and spacing value comes from design/tokens.css, and every role word from design/labels.json,
// which both live outside viewer/ and enter the build through the imports below (vite.config.ts allows the folder).
import '../../design/tokens.css';
import './styles.css';
import modelLabels from '../../design/labels.json';
import {
  type CaseEntry,
  contractProblems,
  type Holder,
  type Projection,
  type RecordItem,
  type Source,
} from './contract.ts';
import { holderDetail, sourceDetail } from './detail.ts';
import { el, holderName, icon, rowWords, sourceName } from './dom.ts';
import { cap, dateWords, type Lang, type ModelLabels, type RoleKey, type Words, wordsFor } from './labels.ts';
import { type Column, columnsOf, fold, PRODUCER_KEYS, STATUS_KEYS, SURVEY_KEYS } from './marks.ts';
import type { SceneApi } from './scene.ts';
import { readHash, type ViewState, writeHash } from './state.ts';
import { renderTable } from './table.ts';

const LABELS = modelLabels as unknown as ModelLabels;
const $ = <T extends HTMLElement = HTMLElement>(id: string): T => document.getElementById(id) as T;
const LOCAL = new Set(['localhost', '127.0.0.1', '[::1]']);
// Linked highlighting follows the pointer after a short pause, and a tooltip on a legend entry waits longer, so that
// one movement shows one effect (design book of 11 December 2026).
const PREVIEW_DELAY = 80;
const TIP_DELAY = 400;

declare global {
  interface Window {
    findbuchViewer?: { scene: SceneApi | null; case: string | null };
  }
}

// Another index or projection only on the local machine and from the same origin, so that the owner can open the
// projection of a private build locally while the address of a published copy can never point the page at other data.
function localOverride(name: string): string | null {
  const asked = new URLSearchParams(location.search).get(name);
  if (!asked || !LOCAL.has(location.hostname)) return null;
  const url = new URL(asked, location.href);
  return url.origin === location.origin ? url.href : null;
}

async function fetchJson(url: string): Promise<unknown> {
  const response = await fetch(url);
  if (!response.ok) throw new Error(`${response.url}: ${response.status}`);
  return response.json();
}

function webgl2(): boolean {
  try {
    return Boolean(document.createElement('canvas').getContext('webgl2'));
  } catch {
    return false;
  }
}

function showError(text: string): void {
  const box = $('error');
  box.textContent = text;
  box.hidden = false;
}

async function loadCases(): Promise<CaseEntry[]> {
  const single = localOverride('data');
  if (single) return [{ key: 'local', title: 'local', file: single }];
  const index = (await fetchJson(localOverride('cases') ?? 'cases/index.json')) as { cases?: CaseEntry[] };
  return Array.isArray(index.cases) ? index.cases : [];
}

// Tooltips. A legend entry explains itself in one line in the band below the legend; every other tooltip stands in
// one line beside its target, inside the table or the detail, never over the figure. Both open at once on keyboard
// focus and on hover (a legend entry after a pause), close on leave, blur, Escape and a mouse click, and hold nothing a
// task needs (yardstick rule 30).
let tipTimer = 0;
function showTip(target: HTMLElement): void {
  const text = target.dataset.tip;
  if (!text) return;
  const host = target.closest<HTMLElement>('#legend-host');
  const tip = $(host ? 'legend-tip' : 'tip');
  tip.textContent = text;
  tip.hidden = false;
  const r = target.getBoundingClientRect();
  if (host) {
    const h = host.getBoundingClientRect();
    const bar = $('legend').getBoundingClientRect();
    tip.style.left = `${Math.min(Math.max(0, r.left - h.left), Math.max(0, h.width - tip.offsetWidth))}px`;
    tip.style.top = `${bar.bottom - h.top + 2}px`;
  } else {
    // A tooltip in the detail aligns its right edge with its target, so it stays inside the detail column.
    const inDetail = Boolean(target.closest('#detail'));
    const width = tip.offsetWidth;
    const viewport = document.documentElement.clientWidth;
    const x = inDetail ? r.right - width : r.left;
    const below = r.bottom + 6 + tip.offsetHeight < innerHeight;
    tip.style.left = `${Math.min(Math.max(8, x), viewport - width - 8)}px`;
    tip.style.top = `${below ? r.bottom + 6 : r.top - tip.offsetHeight - 6}px`;
  }
  target.setAttribute('aria-describedby', tip.id);
}
function hideTips(target?: Element | null): void {
  clearTimeout(tipTimer);
  $('tip').hidden = true;
  $('legend-tip').hidden = true;
  if (target?.getAttribute('aria-describedby')?.includes('tip')) target.removeAttribute('aria-describedby');
}
function wireTips(): void {
  const tipped = (e: Event) => (e.target as Element | null)?.closest?.<HTMLElement>('[data-tip]') ?? null;
  document.addEventListener('pointerover', (e) => {
    const t = tipped(e);
    if (!t) return;
    clearTimeout(tipTimer);
    if (t.closest('#legend')) tipTimer = window.setTimeout(() => showTip(t), TIP_DELAY);
    else showTip(t);
  });
  document.addEventListener('pointerout', (e) => {
    const t = tipped(e);
    if (!t || t.contains(e.relatedTarget as Node | null)) return;
    clearTimeout(tipTimer);
    // A mouse click leaves focus on a button without :focus-visible, so the tooltip closes with the pointer.
    if (!t.matches(':focus-visible')) hideTips(t);
  });
  document.addEventListener('focusin', (e) => {
    const t = tipped(e);
    if (t?.matches(':focus-visible')) showTip(t);
  });
  document.addEventListener('focusout', (e) => {
    const t = tipped(e);
    if (t) hideTips(t);
  });
  document.addEventListener('pointerdown', (e) => {
    if (e.pointerType === 'mouse') hideTips(document.activeElement);
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape' && (!$('tip').hidden || !$('legend-tip').hidden)) hideTips(document.activeElement);
  });
}

let current: { dispose: () => void } | null = null;

async function open(cases: CaseEntry[], state: ViewState): Promise<void> {
  const entry = cases.find((c) => c.key === state.case) ?? cases[0];
  if (!entry) {
    showError('no case');
    return;
  }
  const base = new URL('cases/', location.href);
  const data = await fetchJson(new URL(entry.file, base).href);
  const problems = contractProblems(data);
  current?.dispose();
  current = null;
  $('error').hidden = true;
  if (problems.length) {
    const lang = state.lang ?? ((data as { case?: { language?: string } })?.case?.language === 'en' ? 'en' : 'de');
    // The reader gets one sentence in the language of the page; the problems name fields of the contract and go to
    // the console for whoever builds the projection. Without a case the controls of the header have nothing to act
    // on, so they leave the page instead of standing there dead.
    console.warn('Projection refused:', problems.join(', '));
    for (const id of ['views', 'lang']) $(id).hidden = true;
    ($('search').parentElement as HTMLElement).hidden = true;
    document.documentElement.lang = lang;
    showError(wordsFor(lang, LABELS).contractError);
    return;
  }
  current = start(data as Projection, cases, entry.key, state);
}

type GroupName = 'state' | 'status' | 'producer';
interface LegendGroup {
  name: GroupName;
  title: string;
  keys: RoleKey[];
  has: (c: Column, k: string) => boolean;
}

function start(data: Projection, cases: CaseEntry[], caseKey: string, initial: ViewState) {
  const lang: Lang = initial.lang ?? data.case.language;
  const w: Words = wordsFor(lang, LABELS);
  document.documentElement.lang = lang;
  document.title = data.case.title;
  const columns = new Map<string, Column[]>(data.sources.map((s) => [s.key, columnsOf(s)]));
  const holders = new Map<string, Holder>(data.holders.map((h) => [h.key, h]));
  const bySource = new Map<string, Source>(data.sources.map((s) => [s.key, s]));
  const producers = new Map(data.producers.map((p) => [p.key, p]));
  const recordsOf = new Map<string, RecordItem[]>();
  for (const r of data.records) recordsOf.set(r.source, [...(recordsOf.get(r.source) ?? []), r]);
  const producerLabel = (key: string | null) => (key ? (producers.get(key)?.label ?? null) : null);
  const state: ViewState = { ...initial, case: cases.length > 1 ? caseKey : null };
  let query = '';
  const pointer: { key: string | null; holder: string | null } = { key: null, holder: null };
  let cursor: string | null = null;
  const cleanups: (() => void)[] = [];
  const sanitise = () => {
    if (state.holder && !holders.has(state.holder)) state.holder = null;
    if (state.source && !bySource.has(state.source)) state.source = null;
  };
  sanitise();
  // The address states the case and language at once, before the scene has loaded and the first update runs.
  history.replaceState(null, '', writeHash(state) || location.pathname + location.search);

  // Header and footer. Names from the projection keep the language of the case.
  for (const id of ['views', 'lang']) $(id).hidden = false;
  ($('search').parentElement as HTMLElement).hidden = false;
  const title = $('title');
  title.textContent = data.case.title;
  title.lang = data.case.language;
  $('unit').textContent = [data.case.invented ? w.invented : '', `${w.countUnit} ${data.case.countUnit.label}`]
    .filter(Boolean)
    .join(', ');
  const caseSelect = $<HTMLSelectElement>('case');
  $('case-label').hidden = cases.length < 2;
  $('case-word').textContent = w.caseSwitch;
  caseSelect.replaceChildren(...cases.map((c) => el('option', { value: c.key, text: c.title })));
  caseSelect.value = caseKey;
  $('to-landscape').textContent = w.views.landscape;
  $('to-table').textContent = w.views.table;
  $('search-word').textContent = w.search;
  $('views-word').textContent = w.viewsWord;
  const langButton = $('lang');
  langButton.textContent = w.otherLanguage;
  langButton.lang = w.otherLang;
  const search = $<HTMLInputElement>('search');
  search.placeholder = w.search;
  search.value = '';
  $('keys').textContent = w.sceneKeys;
  $('scene').setAttribute('aria-label', w.sceneLabel);
  $('labels').lang = data.case.language;
  $('caption').textContent = w.records;
  const built = [w.footerBuilt(dateWords(data.built, lang)), w.release[data.release]].join(', ');
  $('foot').textContent = `${built}. ${w.notListed}`;
  $('empty').textContent = w.empty;
  $('empty').hidden = data.sources.length > 0;

  // Legend and filter in one: each entry is a sign with its word, pressing it mutes what does not match. Two rows at
  // 1280 px with the group names in a column of their own, survey with origin and status with the holder group;
  // at 360 px each group is one row that scrolls sideways (yardstick rule 43). KI leads its group.
  const legend = $('legend');
  legend.setAttribute('role', 'group');
  legend.setAttribute('aria-label', w.legend);
  legend.replaceChildren();
  const drawn = [...columns.values()].flat();
  const groups: LegendGroup[] = [
    { name: 'state', title: w.groups.survey, keys: SURVEY_KEYS, has: (c, k) => c.survey.has(k as never) },
    {
      name: 'producer',
      title: w.groups.origin,
      keys: ['llmAgent', ...PRODUCER_KEYS.filter((k) => k !== 'llmAgent')],
      has: (c, k) => c.producer === k,
    },
    { name: 'status', title: w.groups.status, keys: STATUS_KEYS, has: (c, k) => c.status === k },
  ];
  const buttons: { group: LegendGroup; key: RoleKey; button: HTMLButtonElement }[] = [];
  groups.forEach((group, index) => {
    const present = group.keys.filter((k) => drawn.some((c) => group.has(c, k)));
    if (!present.length) return;
    const row = el(
      'div',
      { class: `legend-group legend-${group.name}`, role: 'group', 'aria-label': group.title },
      el('span', { class: 'legend-name', 'aria-hidden': 'true', text: group.title }),
    );
    for (const key of present) {
      const role = w.role[key];
      const button = el('button', {
        type: 'button',
        class: 'entry',
        'aria-pressed': 'false',
        'data-filter': group.name,
        'data-value': key,
        'data-tip': role.tip ?? `${cap(role.word)}: ${role.sign}`,
      });
      if (key === 'llmAgent') {
        button.setAttribute('aria-label', cap(role.word));
        button.append(icon(key), el('span', { class: 'ki-word', text: w.ai }));
      } else button.append(icon(key), el('span', { text: cap(role.word) }));
      buttons.push({ group, key, button });
      row.append(button);
    }
    legend.append(row);
    if (index === 1) legend.append(el('span', { class: 'legend-break', 'aria-hidden': 'true' }));
  });
  const plain = el(
    'div',
    { class: 'legend-group legend-plain', role: 'group', 'aria-label': w.holderGroup },
    el('span', { class: 'legend-name', 'aria-hidden': 'true', text: w.holderGroup }),
  );
  const loose = data.holders.find((h) => h.kind === 'none');
  if (loose) {
    plain.append(
      el(
        'span',
        { class: 'key', tabindex: '0', 'data-tip': `${cap(w.holders.none)}: ${w.looseSign}` },
        icon('loose'),
        el('span', { text: cap(w.holders.none) }),
      ),
    );
  }
  const holderChip = el('span', { class: 'chip', hidden: '' });
  plain.append(holderChip);
  legend.append(plain);
  const count = $('legend-count');

  const searched = (src: Source) => {
    const words = fold(query).split(/\s+/).filter(Boolean);
    return words.every((x) => src.search.includes(x));
  };
  const colMatches = (src: Source, col: Column | null) =>
    (state.holder === null || src.holder === state.holder) &&
    searched(src) &&
    (col === null
      ? true
      : (state.state === null || col.survey.has(state.state)) &&
        (state.status === null || col.status === state.status) &&
        (state.producer === null || col.producer === state.producer));
  const srcMatches = (src: Source) =>
    (columns.get(src.key) ?? []).some((c) => colMatches(src, c)) ||
    (!(columns.get(src.key) ?? []).length && colMatches(src, null));
  // What stands in full under the filter: matching and drawn, since a rejected row is drawn only under its filter.
  const standsInFull = (src: Source, col: Column) =>
    colMatches(src, col) && (col.status !== 'rejected' || state.status === 'rejected');

  const detail = $('detail');
  const live = $('live');
  const host = $('scene');
  const table = $<HTMLTableElement>('table');
  const hover = $('hover');
  const main = $('main');
  let scene: SceneApi | null = null;
  const detailCtx = {
    data,
    words: w,
    holders,
    columns,
    recordsOf,
    producerLabel,
    onClose: () => {
      state.source = null;
      state.holder = null;
      cursor = null;
      update();
      host.focus();
    },
  };

  // Linked highlighting. Hover or keyboard focus on a legend entry brings its columns forward in the landscape; hover
  // on a source in the landscape brings its legend entries forward. Only what stands in full under the filter takes
  // part, so a preview never lifts anything above the filter state, and leaving restores that state exactly.
  let previewTimer = 0;
  const clearPreview = () => {
    clearTimeout(previewTimer);
    scene?.preview(null);
    legend.classList.remove('previewing');
    for (const b of buttons) b.button.classList.remove('is-lit');
  };
  const schedulePreview = (fn: () => void) => {
    clearTimeout(previewTimer);
    previewTimer = window.setTimeout(fn, PREVIEW_DELAY);
  };
  const previewEntry = (button: HTMLElement) => {
    const entry = buttons.find((b) => b.button === button);
    if (!entry) return;
    const keys = new Set<string>();
    for (const src of data.sources)
      for (const c of columns.get(src.key) ?? [])
        if (entry.group.has(c, entry.key) && standsInFull(src, c)) keys.add(c.key);
    scene?.preview(keys.size ? keys : null);
  };
  const previewSource = (key: string | null) => {
    legend.classList.remove('previewing');
    for (const b of buttons) b.button.classList.remove('is-lit');
    const src = key ? bySource.get(key) : undefined;
    if (!src) return;
    const cols = (columns.get(src.key) ?? []).filter((c) => standsInFull(src, c));
    let lit = 0;
    for (const b of buttons) {
      if (cols.some((c) => b.group.has(c, b.key))) {
        b.button.classList.add('is-lit');
        lit += 1;
      }
    }
    if (lit) legend.classList.add('previewing');
  };
  // After the pointer leaves the legend, the entry that holds keyboard focus keeps its preview.
  let pressedEntry: HTMLElement | null = null;
  const restoreFocusPreview = () => {
    clearPreview();
    const active = document.activeElement as HTMLElement | null;
    if (active?.matches('#legend .entry:focus-visible') && active !== pressedEntry) previewEntry(active);
  };

  function showDetail() {
    const key = state.source;
    let nodes: Node[] = [];
    if (key && bySource.has(key))
      nodes = sourceDetail(bySource.get(key) as Source, detailCtx, state.view !== 'table' && scene !== null);
    else if (state.holder && holders.has(state.holder))
      nodes = holderDetail(holders.get(state.holder) as Holder, detailCtx);
    detail.replaceChildren(...nodes);
    detail.hidden = !nodes.length;
    main.classList.toggle('has-detail', nodes.length > 0);
    const hoverKey = pointer.key ?? cursor;
    if (hoverKey && bySource.has(hoverKey) && hoverKey !== key) {
      const src = bySource.get(hoverKey) as Source;
      hover.textContent = `${sourceName(src)}, ${holderName(holders.get(src.holder), w)}`;
      hover.hidden = false;
    } else if (pointer.holder && !pointer.key) {
      const h = holders.get(pointer.holder);
      hover.textContent = h ? `${holderName(h, w)}, ${w.sources(h.counts.sources)}` : '';
      hover.hidden = !h;
    } else hover.hidden = true;
    scene?.highlight([...new Set([pointer.key, cursor, state.source].filter((k): k is string => Boolean(k)))]);
  }

  const reset = () => {
    state.state = null;
    state.status = null;
    state.producer = null;
    state.holder = null;
    query = '';
    search.value = '';
    update();
    search.focus();
  };

  function update() {
    clearPreview();
    let pressed: HTMLButtonElement | null = null;
    for (const b of buttons) {
      const active = state[b.group.name] === b.key;
      b.button.setAttribute('aria-pressed', String(active));
      if (active) {
        b.button.setAttribute('aria-describedby', 'legend-count');
        pressed = b.button;
      } else if (b.button.getAttribute('aria-describedby') === 'legend-count')
        b.button.removeAttribute('aria-describedby');
    }
    // The number of drawn rows the pressed filter keeps stands in the band under its entry, so pressing moves nothing.
    count.hidden = !pressed;
    if (pressed) {
      const entry = buttons.find((b) => b.button === pressed);
      const n = entry ? drawn.filter((c) => entry.group.has(c, entry.key)).length : 0;
      count.textContent = w.claims(n);
      placeCount();
    }
    holderChip.replaceChildren();
    holderChip.hidden = !state.holder;
    if (state.holder) {
      const clear = el('button', { type: 'button', text: w.allHolders(holderName(holders.get(state.holder), w)) });
      clear.addEventListener('click', () => {
        state.holder = null;
        update();
        host.focus();
      });
      holderChip.append(clear);
    }
    const table_ = state.view === 'table' || !scene;
    $('landscape').hidden = table_ || !scene;
    $('lookup').hidden = !table_;
    $('to-landscape').setAttribute('aria-pressed', String(!table_));
    $('to-table').setAttribute('aria-pressed', String(table_));
    const active = document.activeElement;
    const focusKey = table.contains(active)
      ? (active?.closest('[data-source], [data-holder]') as HTMLElement | null)
      : null;
    renderTable(table, {
      holders: data.holders,
      countUnit: data.case.countUnit.key,
      sources: data.sources,
      columns,
      matches: colMatches,
      selected: state.source,
      words: w,
      dataLang: data.case.language,
      onSource: (k) => {
        state.source = state.source === k ? null : k;
        update();
      },
      onHolder: chooseHolder,
      onReset: reset,
    });
    if (focusKey) {
      const sel = focusKey.dataset.source
        ? `tr.source[data-source="${CSS.escape(focusKey.dataset.source)}"] a`
        : `[data-holder="${CSS.escape(focusKey.dataset.holder ?? '')}"] a`;
      table.querySelector<HTMLElement>(sel)?.focus();
    }
    scene?.setFilter({
      state: state.state,
      status: state.status,
      producer: state.producer,
      holder: state.holder,
      sources: query ? new Set(data.sources.filter(searched).map((s) => s.key)) : null,
    });
    showDetail();
    const hash = writeHash(state);
    history.replaceState(null, '', hash || location.pathname + location.search);
  }

  function placeCount() {
    const pressed = legend.querySelector<HTMLElement>('.entry[aria-pressed="true"]');
    if (!pressed || count.hidden) return;
    const h = $('legend-host').getBoundingClientRect();
    const r = pressed.getBoundingClientRect();
    count.style.left = `${Math.min(Math.max(0, r.left - h.left), Math.max(0, h.width - count.offsetWidth))}px`;
    count.style.top = `${legend.getBoundingClientRect().bottom - h.top + 2}px`;
  }

  const chooseHolder = (key: string) => {
    state.holder = state.holder === key ? null : key;
    state.source = null;
    update();
  };

  function announce(key: string) {
    const src = bySource.get(key) as Source;
    const first = columns.get(key)?.[0];
    const words = first ? rowWords(first.row, w) : w.statement[src.statement];
    live.textContent = `${sourceName(src)}, ${holderName(holders.get(src.holder), w)}: ${w.statement[src.statement]}, ${words}`;
  }

  // The cursor walks the sources a filter keeps, in the order of the projection.
  function step(delta: number) {
    const pool = data.sources.filter(srcMatches);
    const list = pool.length ? pool : data.sources;
    if (!list.length) return;
    const at = list.findIndex((s) => s.key === (cursor ?? state.source));
    cursor = (list[(at + delta + list.length) % list.length] as Source).key;
    announce(cursor);
    showDetail();
  }

  const listen = <K extends keyof WindowEventMap>(
    node: HTMLElement | Window,
    type: K,
    fn: (e: WindowEventMap[K]) => void,
  ) => {
    node.addEventListener(type, fn as EventListener);
    cleanups.push(() => node.removeEventListener(type, fn as EventListener));
  };

  // On touch the first tap on a legend entry explains it and the second filters.
  let pointerKind = 'mouse';
  let explained: string | null = null;
  listen(legend, 'pointerdown', (e) => {
    pointerKind = e.pointerType;
  });
  listen(legend, 'click', (e) => {
    const target = (e.target as Element).closest<HTMLButtonElement>('.entry');
    const entry = buttons.find((b) => b.button === target);
    if (!target || !entry) return;
    if (pointerKind === 'touch' && explained !== entry.key) {
      explained = entry.key;
      showTip(target);
      return;
    }
    explained = null;
    pressedEntry = target;
    hideTips(target);
    state[entry.group.name] = (state[entry.group.name] === entry.key ? null : entry.key) as never;
    update();
  });
  listen(legend, 'pointerover', (e) => {
    const b = (e.target as Element).closest<HTMLElement>('.entry');
    if (b && b !== pressedEntry) schedulePreview(() => previewEntry(b));
  });
  listen(legend, 'pointerleave', restoreFocusPreview);
  listen(legend, 'focusin', (e) => {
    const b = (e.target as Element).closest<HTMLElement>('.entry');
    if (b !== pressedEntry) pressedEntry = null;
    if (b?.matches(':focus-visible') && b !== pressedEntry) schedulePreview(() => previewEntry(b));
  });
  listen(legend, 'focusout', clearPreview);

  listen(host, 'keydown', (e) => {
    const turn = (
      { ArrowLeft: [-0.15, 0], ArrowRight: [0.15, 0], ArrowUp: [0, -0.1], ArrowDown: [0, 0.1] } as Record<
        string,
        [number, number]
      >
    )[e.key];
    if (turn && e.shiftKey) scene?.orbit(...turn);
    else if (e.key === 'ArrowRight' || e.key === 'ArrowDown') step(1);
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') step(-1);
    else if (e.key === '+' || e.key === '=') scene?.zoom(1.25);
    else if (e.key === '-') scene?.zoom(0.8);
    else if (e.key === 'Home' || e.key === '0') scene?.reset();
    else if ((e.key === 'Enter' || e.key === ' ') && cursor) {
      state.source = state.source === cursor ? null : cursor;
      update();
    } else if (e.key === 'Escape' && (state.source || cursor || state.holder)) {
      state.source = null;
      cursor = null;
      live.textContent = '';
      update();
    } else return;
    e.preventDefault();
  });
  listen(detail, 'keydown', (e) => {
    if (e.key !== 'Escape') return;
    e.preventDefault();
    state.source = null;
    update();
    host.focus();
  });
  listen($('to-landscape'), 'click', () => {
    state.view = 'landscape';
    update();
  });
  listen($('to-table'), 'click', () => {
    state.view = 'table';
    update();
  });
  listen(search, 'input', () => {
    query = search.value;
    update();
  });
  listen(caseSelect, 'change', () => {
    void open(cases, { ...state, case: caseSelect.value, holder: null, source: null });
  });
  // The language switch rebuilds the page in the other language and keeps every other part of the state.
  listen(langButton, 'click', () => {
    void open(cases, { ...state, case: caseKey, lang: w.otherLang }).then(() => $('lang').focus());
  });
  listen(window, 'hashchange', () => {
    const next = readHash(location.hash);
    if (
      (next.case && next.case !== caseKey && cases.some((c) => c.key === next.case)) ||
      (next.lang && next.lang !== lang)
    ) {
      void open(cases, next);
      return;
    }
    Object.assign(state, next, { case: state.case, lang: state.lang });
    sanitise();
    update();
  });
  listen(window, 'resize', placeCount);

  const legendHeight = () => {
    const legendHost = $('legend-host');
    const overlay = getComputedStyle(legendHost).position === 'absolute';
    host.style.setProperty('--scene-inset-top', overlay ? `${legendHost.offsetHeight + 8}px` : '0px');
  };
  if (data.sources.length && webgl2()) {
    legendHeight();
    void import('./scene.ts')
      .then(({ createScene }) => {
        scene = createScene(host, {
          holders: data.holders,
          sources: data.sources,
          columns,
          labelHost: $('labels'),
          holderLabel: (h) =>
            [holderName(h, w), w.sources(h.counts.sources), h.notKnowing.length ? w.unplaced : '']
              .filter(Boolean)
              .join(', '),
          onHover(hit) {
            Object.assign(pointer, hit);
            showDetail();
            schedulePreview(() => previewSource(hit.key));
          },
          onPick(hit) {
            if (hit.key) {
              state.source = state.source === hit.key ? null : hit.key;
              cursor = hit.key;
            } else if (hit.holder) chooseHolder(hit.holder);
            else {
              state.source = null;
              cursor = null;
            }
            update();
          },
        });
      })
      .catch((err: unknown) => {
        console.warn('The landscape could not be built; the table stays.', err);
      })
      .finally(() => {
        if (!scene) {
          $('views').hidden = true;
          if (data.sources.length) showError(w.needsWebgl);
        }
        update();
        document.body.dataset.ready = scene ? 'scene' : 'table';
        window.findbuchViewer = { scene, case: caseKey };
      });
  } else {
    // Without WebGL 2 the table is the view, with one line that says why; an empty case keeps the empty floor.
    if (data.sources.length) {
      $('views').hidden = true;
      showError(w.needsWebgl);
    }
    update();
    if (!data.sources.length) {
      $('landscape').hidden = false;
      $('lookup').hidden = true;
      $('views').hidden = true;
      ($('search').parentElement as HTMLElement).hidden = true;
    }
    document.body.dataset.ready = 'table';
    window.findbuchViewer = { scene: null, case: caseKey };
  }

  return {
    dispose() {
      clearTimeout(previewTimer);
      hideTips();
      for (const c of cleanups) c();
      scene?.dispose();
      document.body.dataset.ready = '';
    },
  };
}

wireTips();
loadCases()
  .then((cases) => open(cases, readHash(location.hash)))
  .catch((err: unknown) => {
    showError(
      wordsFor(readHash(location.hash).lang ?? 'de', LABELS).loadError(
        err instanceof Error ? err.message : String(err),
      ),
    );
  });
