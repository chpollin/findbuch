// The shared state of all views, kept in the address fragment so that a link or a slide can name an exact view.
// Keys: case, view (landscape or table), holder, state, status, producer, source and lang (de or en, the language of
// the interface, which the case's own language sets when the key is absent). The search text never enters the
// address, since it may hold a personal name.
//
// The fragment keys of the Depot view of the regional case still resolve (knowledge/interface-plan.md, Coordinated
// views): verwahrer as holder, zustand as state with its texture keys mapped to the survey keys, quelle as source and
// ansicht=tabelle as view=table. A fragment is always written back in the new keys.
import type { ProducerKind, Status } from './contract.ts';
import { PRODUCER_KEYS, STATUS_KEYS, SURVEY_KEYS, type SurveyKey } from './marks.ts';

export interface ViewState {
  case: string | null;
  view: 'landscape' | 'table';
  holder: string | null;
  state: SurveyKey | null;
  status: Status | null;
  producer: ProducerKind | null;
  source: string | null;
  lang: 'de' | 'en' | null;
}

const OLD_STATE: Record<string, SurveyKey> = {
  uebernommen: 'taken',
  'nicht-uebernommen': 'inSource',
  unbekannt: 'notCounted',
  'nicht-angesehen': 'notChecked',
  'ohne-treffer': 'noResult',
  'laut-quelle-keine': 'absenceStated',
};

const pick = <T extends string>(value: string | null, allowed: readonly T[]): T | null =>
  value !== null && (allowed as readonly string[]).includes(value) ? (value as T) : null;

export function readHash(hash: string): ViewState {
  const p = new URLSearchParams(hash.replace(/^#/, ''));
  const stateValue = p.get('state') ?? p.get('zustand');
  const view = p.get('view') ?? (p.get('ansicht') === 'tabelle' ? 'table' : null);
  return {
    case: p.get('case'),
    view: view === 'table' ? 'table' : 'landscape',
    holder: p.get('holder') ?? p.get('verwahrer'),
    state: pick(stateValue, SURVEY_KEYS) ?? (stateValue ? (OLD_STATE[stateValue] ?? null) : null),
    status: pick(p.get('status'), STATUS_KEYS),
    producer: pick(p.get('producer'), PRODUCER_KEYS),
    source: p.get('source') ?? p.get('quelle'),
    lang: pick(p.get('lang'), ['de', 'en'] as const),
  };
}

export function writeHash(state: ViewState): string {
  const p = new URLSearchParams();
  if (state.case) p.set('case', state.case);
  if (state.view === 'table') p.set('view', 'table');
  if (state.holder) p.set('holder', state.holder);
  if (state.state) p.set('state', state.state);
  if (state.status) p.set('status', state.status);
  if (state.producer) p.set('producer', state.producer);
  if (state.source) p.set('source', state.source);
  if (state.lang) p.set('lang', state.lang);
  const text = p.toString();
  return text ? `#${text}` : '';
}
