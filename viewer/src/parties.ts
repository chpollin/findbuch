// Part 5 of the work page: the parties of the case, one row per local node in the order the build gives, the doubted
// first, then the open, the not reconciled, the identified and last the rejected (knowledge/design.md, Work page).
// Every row names the kind of the node with sign and word, its producers, how firmly it is identified and who judged
// that, and one cell per source in the fixed order of the sources. A cell holds the records that name the node there,
// in graphite while one is unreviewed, in ink when all are judged and as the black label when one is doubted, and the
// gaps of the survey about the node in the words of the matrix. An empty cell means nothing is recorded. The build
// counts everything; the page only words what the projection states (knowledge/viewer-contract.md, Parties).
//
// With few sources the parties stand in a grid with one column per source. On a narrow screen, and with more sources
// than fit as columns, each party lists only the sources where something is recorded, and with many sources it groups
// them by holder, so that nothing scrolls sideways.
import type { PageContext } from './context.ts';
import type { Decision, Occurrence, Party, Row, Source } from './contract.ts';
import { el, icon, producerWord, svg } from './dom.ts';

/** Up to this many sources each source has a column of its own at 1280 px. */
export const PARTY_COLUMNS_MAX = 12;

/** The local name of a model value or an address, as the key of a word or a short name of a candidate. */
const localName = (key: string): string => key.split(/[#/]/).pop() ?? key;

function kindChip(party: Party, ctx: PageContext): HTMLElement {
  const { kind } = party;
  if (!kind) return el('span', { class: 'p-kind' });
  const sign = svg('svg', { class: `entity-sign entity-${kind}`, 'aria-hidden': 'true', focusable: 'false' });
  sign.append(svg('use', { href: `#e-${kind}` }));
  // The hue of a kind always stands with its sign and its word.
  return el(
    'span',
    { class: 'p-kind' },
    el('span', { class: `chip chip-${kind}` }, sign),
    el('span', { class: 'p-kind-word', text: ctx.w.kind[kind] }),
  );
}

function producers(party: Party, ctx: PageContext): HTMLElement {
  const box = el('span', { class: 'p-producer' });
  for (const kind of party.producerKinds) {
    box.append(icon(kind));
    // The sparkle stands alone; a rule program or a person with sign and word, as in the work list.
    box.append(el('span', { class: kind === 'llmAgent' ? 'sr-only' : 'pword', text: producerWord(kind, ctx.w) }));
  }
  return box;
}

const count = (n: number | undefined, ctx: PageContext): string => ctx.w.num(n ?? 0);

function identity(party: Party, ctx: PageContext, titles: Map<string, string>): HTMLElement {
  const { w } = ctx;
  const id = party.identity;
  const by = id.byStatus;
  const text = w.identity(id.state, count(by.proposal, ctx), count(by.doubted, ctx), count(by.rejected, ctx));
  const live = id.candidates.filter((c) => c.proof.status !== 'rejected');
  // The tooltip names each candidate by the end of its address, its status and kind of match, and the sources the
  // reconciliations rest on; a withheld party has no addresses.
  const named = id.candidates.map((c) =>
    [
      c.targetLabel ?? (c.target ? localName(c.target) : w.withheld),
      w.role[c.proof.status].word,
      c.matchKind === 'partOf' ? w.modelWord('partOf')?.word : null,
      c.proof.asserter === 'source' ? w.sourceAsserts : null,
    ]
      .filter(Boolean)
      .join(', '),
  );
  const sources = [...new Set(id.candidates.flatMap((c) => c.sources))].map((s) => titles.get(s) ?? s);
  const tip = [named.join('; '), sources.length ? w.restsOn(sources.join(', ')) : ''].filter(Boolean).join('. ');
  const box = el('span', {
    class: `p-identity id-${id.state} ${id.state === 'open' ? 'pencil' : 'ink'} p-stop`,
    tabindex: '-1',
    'data-tip': tip || null,
  });
  // Doubted alone takes the black inverse label; a rejected candidate is struck through.
  if (id.state === 'doubted') box.append(el('span', { class: 'doubted-label', text: text }));
  else if (id.state === 'rejectedOnly') box.append(el('span', { class: 'struck', text }));
  else box.append(text);
  if (live.some((c) => c.proof.asserter === 'source')) box.append(`, ${w.sourceAsserts}`);
  return box;
}

function judgement(decision: Decision | null, state: Party['identity']['state'], ctx: PageContext): string {
  if (!decision) return '';
  const { w } = ctx;
  return [
    `${w.role[decision.verdict].word}${decision.by ? ` ${w.by} ${decision.by}` : ''}`,
    w.date(decision.on, ctx.narrow),
    state === 'doubted' ? w.unsettled : '',
  ]
    .filter(Boolean)
    .join(', ');
}

function gapWordFor(row: Row, ctx: PageContext): string {
  const { w } = ctx;
  if (row.state === 'absenceStated') return `${w.sourceSays}: ${w.absent}`;
  return w.role[row.state === 'noResult' ? 'noResult' : 'notChecked'].word;
}

/** The words of a gap about the party, as the matrix of not-knowing writes them. */
function gapWords(row: Row, ctx: PageContext): HTMLElement {
  const { w } = ctx;
  const cls = `p-gap ${row.proof.decision ? 'ink' : 'pencil'} st-${row.proof.status}`;
  if (row.state === 'absenceStated')
    return el('span', { class: cls }, `${w.sourceSays}: `, el('i', { text: w.absent }));
  return el('span', { class: cls, text: w.role[row.state === 'noResult' ? 'noResult' : 'notChecked'].word });
}

/** One cell: the records of the source that name the party, their open roles and name matches, and the gaps. */
function cell(o: Occurrence, src: Source, ctx: PageContext, rows: Map<string, Row>): HTMLElement {
  const { w } = ctx;
  const title = src.title ?? w.withheld;
  const box = el('span', { class: 'pc p-stop', tabindex: '-1', role: 'img', 'data-source': src.key });
  const said: string[] = [title];
  if (o.records) {
    const state = o.byState.doubted ? 'doubted' : o.byState.proposal ? 'pencil' : 'ink';
    const n = w.num(o.records);
    box.append(
      state === 'doubted'
        ? el('span', { class: 'pc-n doubted-label', text: n })
        : el('span', { class: `pc-n ${state}`, text: n }),
    );
    said.push(
      [
        w.recordsOf(n),
        o.byState.doubted ? `${w.num(o.byState.doubted)} ${w.role.doubted.word}` : '',
        o.byState.proposal ? `${w.num(o.byState.proposal)} ${w.unreviewed}` : '',
      ]
        .filter(Boolean)
        .join(', '),
    );
  } else if (o.rejected) {
    box.append(el('span', { class: 'pc-n ink struck', text: w.num(o.rejected) }));
    said.push(w.rejectedRecords(w.num(o.rejected)));
  }
  // An open role and a name match are properties of the records and stand in ink, never in graphite.
  if (o.roleOpen) box.append(el('span', { class: 'pc-note', text: w.roleOpen }));
  const nameMatch = w.modelWord('nameMatch')?.word ?? '';
  if (o.nameMatchOnly) box.append(el('span', { class: 'pc-note', text: w.nameOnly }));
  // Role words with their counts, which overlap and are never summed or drawn as parts of a whole.
  const roles = o.roles.map(
    (r) => `${(w.modelWord(localName(r.key))?.word ?? r.label ?? w.withheld).trim()} ${w.num(r.records)}`,
  );
  if (roles.length) said.push(roles.join(', '));
  if (o.roleOpen) said.push(`${w.roleOpen} ${w.num(o.roleOpen)}`);
  if (o.nameMatchOnly) said.push(`${nameMatch} ${w.num(o.nameMatchOnly)}`);
  for (const key of o.gaps) {
    const row = rows.get(key);
    if (!row) continue;
    box.append(gapWords(row, ctx));
    said.push(
      [
        gapWordFor(row, ctx),
        row.query && !row.restricted ? w.quote(row.query) : '',
        row.proof.status === 'rejected' ? w.role.rejected.word : '',
      ]
        .filter(Boolean)
        .join(' '),
    );
  }
  const text = said.join('. ');
  box.dataset.tip = text;
  box.setAttribute('aria-label', text);
  return box;
}

function head(party: Party, ctx: PageContext): HTMLElement {
  return el(
    'span',
    { class: 'p-head' },
    kindChip(party, ctx),
    el('span', {
      class: `p-name${party.restricted ? ' is-withheld' : ''}`,
      lang: ctx.data.case.language,
      text: party.label ?? ctx.w.withheld,
    }),
  );
}

export function renderParties(ctx: PageContext, host: HTMLElement): void {
  const { w, data } = ctx;
  host.replaceChildren();
  if (!data.parties.length) {
    host.append(el('p', { class: 'p-empty', text: w.partiesEmpty }));
    return;
  }
  const titles = new Map(data.sources.map((s) => [s.key, s.title ?? w.withheld]));
  const rows = new Map(data.sources.flatMap((s) => s.rows.map((r) => [r.key, r] as const)));
  if (!ctx.narrow && data.sources.length <= PARTY_COLUMNS_MAX) host.append(grid(ctx, titles, rows));
  else host.append(stacked(ctx, titles, rows));
}

/** One column per source: the source titles stand turned in the head, one cell per party below them. */
function grid(ctx: PageContext, titles: Map<string, string>, rows: Map<string, Row>): HTMLTableElement {
  const { w, data } = ctx;
  const table = el('table', { class: 'parties-grid' });
  const colgroup = el('colgroup');
  for (const c of ['party', 'producer', 'identity', 'decided']) colgroup.append(el('col', { class: `c-${c}` }));
  for (const _ of data.sources) colgroup.append(el('col', { class: 'c-src' }));
  const headRow = el(
    'tr',
    {},
    el('th', { scope: 'col', class: 'ph c-party', text: w.colParty }),
    el('th', { scope: 'col', class: 'ph c-producer', text: w.colProducer }),
    el('th', { scope: 'col', class: 'ph c-identity', text: w.colIdentity }),
    el('th', { scope: 'col', class: 'ph c-decided', text: w.colDecided }),
  );
  for (const src of data.sources)
    headRow.append(
      el(
        'th',
        { scope: 'col', class: 'ph c-src' },
        el('span', { class: 'src-title', lang: data.case.language, text: titles.get(src.key) ?? src.key }),
      ),
    );
  table.append(colgroup, el('thead', {}, headRow));
  const body = el('tbody');
  for (const party of data.parties) {
    const at = new Map(party.occurrences.map((o) => [o.source, o]));
    const tr = el(
      'tr',
      { class: `party id-${party.identity.state}`, 'data-party': party.key },
      el('th', { scope: 'row', class: 'pg c-party' }, head(party, ctx)),
      el('td', { class: 'pg c-producer' }, producers(party, ctx)),
      el('td', { class: 'pg c-identity' }, identity(party, ctx, titles)),
      el('td', { class: 'pg c-decided', text: judgement(party.identity.decision, party.identity.state, ctx) }),
    );
    for (const src of data.sources) {
      const o = at.get(src.key);
      tr.append(el('td', { class: 'pg c-src' }, o ? cell(o, src, ctx, rows) : null));
    }
    body.append(tr);
  }
  table.append(body);
  firstStops(table);
  return table;
}

/** Each party as a block that lists the sources where something is recorded, in the fixed order of the sources, and
 * with many sources grouped under their holder. */
function stacked(ctx: PageContext, titles: Map<string, string>, rows: Map<string, Row>): HTMLElement {
  const { data } = ctx;
  const sources = new Map(data.sources.map((s) => [s.key, s]));
  const byHolder = data.sources.length > PARTY_COLUMNS_MAX;
  const holderOrder = new Map(data.holders.map((h, i) => [h.key, i]));
  const list = el('ul', { class: `parties-list${byHolder ? ' by-holder' : ''}` });
  for (const party of data.parties) {
    const said = judgement(party.identity.decision, party.identity.state, ctx);
    const item = el(
      'li',
      { class: `party id-${party.identity.state}`, 'data-party': party.key },
      el('div', { class: 'p-line' }, head(party, ctx), producers(party, ctx)),
      el(
        'div',
        { class: 'p-line p-id-line' },
        identity(party, ctx, titles),
        said ? el('span', { class: 'p-decided', text: said }) : null,
      ),
    );
    const occ = party.occurrences.filter((o) => sources.has(o.source));
    if (byHolder) {
      const groups = new Map<string, Occurrence[]>();
      const ordered = [...occ].sort(
        (a, b) =>
          (holderOrder.get(sources.get(a.source)?.holder ?? '') ?? 0) -
          (holderOrder.get(sources.get(b.source)?.holder ?? '') ?? 0),
      );
      for (const o of ordered) {
        const h = sources.get(o.source)?.holder ?? '';
        groups.set(h, [...(groups.get(h) ?? []), o]);
      }
      const box = el('div', { class: 'p-holders' });
      for (const [h, list2] of groups)
        box.append(
          el(
            'div',
            { class: 'p-holder' },
            el('span', { class: 'p-holder-name', text: ctx.holderLabel(h) }),
            ...list2.map((o) => cell(o, sources.get(o.source) as Source, ctx, rows)),
          ),
        );
      item.append(box);
    } else {
      const box = el('div', { class: 'p-occ' });
      for (const o of occ)
        box.append(
          el('span', { class: 'p-src', lang: data.case.language, text: titles.get(o.source) ?? o.source }),
          cell(o, sources.get(o.source) as Source, ctx, rows),
        );
      item.append(box);
    }
    list.append(item);
  }
  firstStops(list);
  return list;
}

/** One tab stop per party, its first stop; the arrow keys move within and between the parties. */
function firstStops(host: HTMLElement): void {
  for (const party of host.querySelectorAll<HTMLElement>('.party')) {
    const first = party.querySelector<HTMLElement>('.p-stop');
    if (first) first.tabIndex = 0;
  }
}

/** Arrow keys within the parties: left and right along the stops of one party, up and down to the first stop of the
 * party before or after, Home and End to the ends of the party. Returns whether it moved the focus. */
export function movePartyFocus(e: KeyboardEvent): boolean {
  const at = (e.target as Element).closest?.<HTMLElement>('#parties-list .p-stop');
  if (!at) return false;
  const party = at.closest<HTMLElement>('.party');
  if (!party) return false;
  const stops = [...party.querySelectorAll<HTMLElement>('.p-stop')];
  const i = stops.indexOf(at);
  const parties = [...document.querySelectorAll<HTMLElement>('#parties-list .party')];
  const p = parties.indexOf(party);
  const neighbour = (d: number) => parties[p + d]?.querySelector<HTMLElement>('.p-stop') ?? undefined;
  const to = (
    {
      ArrowRight: stops[i + 1],
      ArrowLeft: stops[i - 1],
      Home: stops[0],
      End: stops[stops.length - 1],
      ArrowDown: neighbour(1),
      ArrowUp: neighbour(-1),
    } as Record<string, HTMLElement | undefined>
  )[e.key];
  if (!to) return false;
  e.preventDefault();
  // Every party keeps one tab stop, the stop last focused in it.
  for (const s of to.closest<HTMLElement>('.party')?.querySelectorAll<HTMLElement>('.p-stop') ?? []) s.tabIndex = -1;
  to.tabIndex = 0;
  to.focus();
  return true;
}
