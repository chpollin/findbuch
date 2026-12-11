// The matrix of sources against the kinds of not-knowing, grouped by who speaks: our survey over not counted, not
// checked and no result, the source over its own stated absence. Each item is a filter for its source and kind.
import type { PageContext } from './context.ts';
import { breakSign, el } from './dom.ts';
import { nkWords } from './list.ts';
import { NK_KINDS, NK_SOURCE, NK_SURVEY, nkOf, type Part, type SurveyKey } from './marks.ts';

export function renderMatrix(ctx: PageContext, table: HTMLTableElement): void {
  const { w } = ctx;
  table.replaceChildren();
  const bySource = new Map<string, Part[]>();
  for (const p of ctx.parts) if (nkOf(p.row)) bySource.set(p.source.key, [...(bySource.get(p.source.key) ?? []), p]);
  if (!bySource.size) {
    table.append(el('caption', { text: w.nkEmpty }));
    return;
  }
  // The source's own absence reads „fehlt“ under the head „laut Quelle“; its model word stays in the tooltip.
  const kindWord = (kind: SurveyKey) => (kind === 'absenceStated' ? w.absent : w.role[kind].word);
  const material = (kind: SurveyKey) => (NK_SOURCE.includes(kind) ? ' m-material' : '');
  const groups = el(
    'tr',
    { class: 'm-groups' },
    el('th', { scope: 'col', rowspan: '2', class: 'm-source', text: w.nkSource }),
    el('th', { scope: 'colgroup', colspan: String(NK_SURVEY.length), text: w.ourSurvey }),
    el('th', { scope: 'colgroup', class: 'm-material', text: w.sourceSays }),
  );
  const head = el('tr');
  for (const kind of NK_KINDS) {
    const role = w.role[kind];
    const tip = kind === 'absenceStated' ? [role.word, role.tip].filter(Boolean).join(': ') : role.tip;
    const th = el('th', { scope: 'col', class: `m-kind m-${kind}${material(kind)}`, tabindex: '0', 'data-tip': tip });
    // The break line gets its legend sample here, beside the word it stands for.
    if (kind === 'notCounted') th.append(breakSign(), ' ');
    th.append(kindWord(kind));
    head.append(th);
  }
  table.append(el('thead', {}, groups, head));

  const body = el('tbody');
  const collator = new Intl.Collator('de');
  const title = (items: Part[]) => (items[0] as Part).source.title ?? w.withheld;
  const rows = [...bySource.values()].sort((a, b) => collator.compare(title(a), title(b)));
  for (const items of rows) {
    const source = (items[0] as Part).source;
    const tr = el(
      'tr',
      { 'data-source': source.key },
      el('th', { scope: 'row', class: 'm-source', lang: ctx.data.case.language, text: title(items) }),
    );
    for (const kind of NK_KINDS) {
      // data-word names the kind beside its items where the narrow layout stacks the columns.
      const td = el('td', {
        class: `m-kind m-${kind}${material(kind)}`,
        'data-word': kind === 'absenceStated' ? w.sourceSays : w.role[kind].word,
      });
      for (const p of items.filter((x) => nkOf(x.row) === kind)) {
        td.append(
          el(
            'span',
            {
              class: `m-item ${p.decided ? 'ink' : 'pencil'} st-${p.status}`,
              role: 'button',
              tabindex: '0',
              'data-k': p.k,
              'data-source': source.key,
              'data-kind': kind,
              'aria-pressed': 'false',
              lang: ctx.data.case.language,
            },
            nkWords(p, ctx, true),
          ),
        );
      }
      tr.append(td);
    }
    body.append(tr);
  }
  table.append(body);
}
