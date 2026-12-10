// The viewer of a Findbuch case. It loads the list of cases and one prebuilt projection, keeps the shared state in
// the address fragment, and draws the landscape, the table and the detail from it. Every relation, status, state and
// count comes from the projection (knowledge/viewer-contract.md); the page filters, draws and counts filter matches.
import './styles.css';
import {
  type CaseEntry,
  contractProblems,
  type Holder,
  type Projection,
  type RecordItem,
  type Source,
} from './contract.ts';
import { holderDetail, sourceDetail } from './detail.ts';
import { el, icon, rowWords, sourceName } from './dom.ts';
import { dateWords, WORDS, type Words } from './labels.ts';
import { type Column, columnsOf, fold, PRODUCER_KEYS, STATUS_KEYS, SURVEY_KEYS } from './marks.ts';
import type { SceneApi } from './scene.ts';
import { readHash, type ViewState, writeHash } from './state.ts';
import { renderTable } from './table.ts';

const $ = <T extends HTMLElement = HTMLElement>(id: string): T => document.getElementById(id) as T;
const LOCAL = new Set(['localhost', '127.0.0.1', '[::1]']);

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
    const lang = (data as { case?: { language?: string } })?.case?.language === 'en' ? 'en' : 'de';
    showError(WORDS[lang].contractError(problems.join(', ')));
    return;
  }
  current = start(data as Projection, cases, entry.key, state);
}

function start(data: Projection, cases: CaseEntry[], caseKey: string, initial: ViewState) {
  const w: Words = WORDS[data.case.language];
  const lang = data.case.language;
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

  // Header and footer.
  $('title').textContent = data.case.title;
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
  const search = $<HTMLInputElement>('search');
  search.placeholder = w.search;
  search.value = '';
  $('keys').textContent = w.sceneKeys;
  $('scene').setAttribute('aria-label', w.sceneLabel);
  $('caption').textContent = w.records;
  $('table-head').replaceChildren(
    ...[w.sourceCol, w.unitCol, w.takenCol, w.inSourceCol, w.stateCol, w.proofCol].map((t, i) =>
      el('th', { scope: 'col', class: i === 2 || i === 3 ? 'num' : '', text: t }),
    ),
  );
  const built = [w.footerBuilt(dateWords(data.built, lang)), w.release[data.release]].join(', ');
  $('foot').textContent = `${built}. ${w.notListed}`;
  $('empty').textContent = w.empty;
  $('empty').hidden = data.sources.length > 0;

  // Legend and filter in one: each entry is a mark with its word, pressing it mutes what does not match.
  const legend = $('legend');
  legend.replaceChildren();
  const drawn = [...columns.values()].flat();
  const groups: { name: 'state' | 'status' | 'producer'; keys: string[]; has: (c: Column, k: string) => boolean }[] = [
    { name: 'state', keys: SURVEY_KEYS, has: (c, k) => c.survey.has(k as never) },
    { name: 'status', keys: STATUS_KEYS, has: (c, k) => c.status === k },
    { name: 'producer', keys: PRODUCER_KEYS, has: (c, k) => c.producer === k },
  ];
  const buttons: { group: (typeof groups)[number]; key: string; button: HTMLButtonElement; count: HTMLElement }[] = [];
  for (const group of groups) {
    const present = group.keys.filter((k) => drawn.some((c) => group.has(c, k)));
    if (!present.length) continue;
    const list = el('ul', { class: `legend-group legend-${group.name}` });
    for (const key of present) {
      const word =
        group.name === 'state'
          ? w.survey[key as never]
          : group.name === 'status'
            ? w.status[key as never]
            : w.producer[key as never];
      const count = el('span', { class: 'count' });
      const button = el(
        'button',
        { type: 'button', 'aria-pressed': 'false', 'data-filter': group.name, 'data-value': key },
        icon(key),
        el('span', { text: word }),
        count,
      );
      button.addEventListener('click', () => {
        state[group.name] = (state[group.name] === key ? null : key) as never;
        update();
      });
      buttons.push({ group, key, button, count });
      list.append(el('li', {}, button));
    }
    legend.append(el('li', {}, list));
  }
  if (data.holders.some((h) => h.kind === 'none')) {
    legend.append(el('li', { class: 'key' }, icon('loose'), el('span', { text: holders.get('_none')?.label ?? '' })));
  }
  const holderChip = el('li', { class: 'chip', hidden: '' });
  legend.append(holderChip);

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
      hover.textContent = `${sourceName(src)}, ${holders.get(src.holder)?.label ?? ''}`;
      hover.hidden = false;
    } else if (pointer.holder && !pointer.key) {
      const h = holders.get(pointer.holder);
      hover.textContent = h ? `${h.label}, ${w.sources(h.counts.sources)}` : '';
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
    for (const b of buttons) {
      const active = state[b.group.name] === b.key;
      b.button.setAttribute('aria-pressed', String(active));
      // The number of drawn rows a filter keeps, shown at the pressed entry only, with its unit.
      const n = active ? drawn.filter((c) => b.group.has(c, b.key)).length : 0;
      b.count.textContent = active ? w.claims(n) : '';
    }
    holderChip.replaceChildren();
    holderChip.hidden = !state.holder;
    if (state.holder) {
      const clear = el('button', { type: 'button', text: w.allHolders(holders.get(state.holder)?.label ?? '') });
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
      producerLabel,
      matches: colMatches,
      selected: state.source,
      words: w,
      language: lang,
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

  const chooseHolder = (key: string) => {
    state.holder = state.holder === key ? null : key;
    state.source = null;
    update();
  };

  function announce(key: string) {
    const src = bySource.get(key) as Source;
    const first = columns.get(key)?.[0];
    const words = first ? rowWords(first.row, w) : w.statement[src.statement];
    live.textContent = `${sourceName(src)}, ${holders.get(src.holder)?.label ?? ''}: ${w.statement[src.statement]}, ${words}`;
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
  listen(window, 'hashchange', () => {
    const next = readHash(location.hash);
    if (next.case && next.case !== caseKey && cases.some((c) => c.key === next.case)) {
      void open(cases, next);
      return;
    }
    Object.assign(state, next, { case: state.case });
    sanitise();
    update();
  });

  const legendHeight = () => {
    const overlay = getComputedStyle(legend).position === 'absolute';
    host.style.setProperty('--scene-inset-top', overlay ? `${legend.offsetHeight + 8}px` : '0px');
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
            [h.label, w.sources(h.counts.sources), h.notKnowing.length ? w.unplaced : ''].filter(Boolean).join(', '),
          onHover(hit) {
            Object.assign(pointer, hit);
            showDetail();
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
    }
    document.body.dataset.ready = 'table';
    window.findbuchViewer = { scene: null, case: caseKey };
  }

  return {
    dispose() {
      for (const c of cleanups) c();
      scene?.dispose();
      document.body.dataset.ready = '';
    },
  };
}

loadCases()
  .then((cases) => open(cases, readHash(location.hash)))
  .catch((err: unknown) => {
    showError(WORDS.de.loadError(err instanceof Error ? err.message : String(err)));
  });
