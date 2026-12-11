// The shared state of the work page, kept in the address fragment so that a link or a slide can name an exact view.
// Keys: case, holder, status, producer, state (a survey state, the kinds of not-knowing among them), source, part
// (the source part whose detail stands open) and lang (de or en, the language of the interface, which the case's own
// language sets when the key is absent). Filters dim and never remove.
//
// Older addresses still resolve. The fragment keys of the regional Depot view (verwahrer, zustand with its texture
// keys, quelle) map to the new keys, and view and ansicht, which chose between the landscape and the table, are read
// and dropped, since the page has one view. A fragment is always written back in the new keys.
import type { ProducerKind, Status } from './contract.ts';
import { PRODUCER_KEYS, STATUS_KEYS, SURVEY_KEYS, type SurveyKey } from './marks.ts';

export interface ViewState {
  case: string | null;
  holder: string | null;
  state: SurveyKey | null;
  status: Status | null;
  producer: ProducerKind | null;
  source: string | null;
  part: string | null;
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
  return {
    case: p.get('case'),
    holder: p.get('holder') ?? p.get('verwahrer'),
    state: pick(stateValue, SURVEY_KEYS) ?? (stateValue ? (OLD_STATE[stateValue] ?? null) : null),
    status: pick(p.get('status'), STATUS_KEYS),
    producer: pick(p.get('producer'), PRODUCER_KEYS),
    source: p.get('source') ?? p.get('quelle'),
    part: p.get('part'),
    lang: pick(p.get('lang'), ['de', 'en'] as const),
  };
}

export function writeHash(state: ViewState): string {
  const p = new URLSearchParams();
  for (const key of ['case', 'holder', 'state', 'status', 'producer', 'source', 'part', 'lang'] as const) {
    const value = state[key];
    if (value) p.set(key, value);
  }
  const text = p.toString();
  return text ? `#${text}` : '';
}
