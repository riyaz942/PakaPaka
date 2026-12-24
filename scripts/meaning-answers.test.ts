/**
 * Holds every card of the curriculum against the app's own meaning evaluator. The generator decides which answers a card
 * stores, and the app decides which text is right, so only the app's code can show that the two agree.
 */
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { deriveMeaningCandidates, evaluateMeaning, normalizeMeaning } from '../mobile/src/core/answer/meaningEvaluator';

type Item = {
  slug: string;
  primary_form: string;
  meaning: string;
  accepted_answers?: { answer_type: string; answer_text: string }[];
};

const CURRICULUM = join(__dirname, '..', 'curriculum');
const read = (path: string) => JSON.parse(readFileSync(join(CURRICULUM, path), 'utf8'));
const items = (type: string): Item[] => read(`${type}/items.json`).items;
const cards = ['radicals', 'kanji', 'vocabulary', 'grammar'].flatMap((type) => items(type).map((item) => ({ ...item, type })));
const words = new Map(items('vocabulary').map((w) => [w.slug, w]));

const stored = (item: Item) =>
  (item.accepted_answers ?? []).filter((a) => a.answer_type === 'meaning').map((a) => a.answer_text);
/** The same key as buildAnswerKey in mobile/src/data/hooks/useReviewQueue.ts, without the learner's own synonyms. */
const answerKey = (item: Item) => [...new Set([...stored(item), ...deriveMeaningCandidates(item.meaning)])];
const result = (item: Item, typed: string) => evaluateMeaning(typed, answerKey(item)).result;
const word = (slug: string) => {
  const found = words.get(slug);
  if (!found) throw new Error(`no word ${slug}`);
  return found;
};

/** The parts of a text, split at / and ; outside brackets and not inside a fraction (1/10). */
const split = (text: string) => text.split(/(?:;|(?<!\d)\/|\/(?!\d))(?![^(]*\))/).map((part) => part.trim());
const noBrackets = (part: string) => part.replace(/\s*\([^()]*\)/g, ' ').replace(/\s+/g, ' ').trim();
const noNote = (part: string) => part.replace(/\s*\([^()]*\)$/, '');
const noEdgeDots = (part: string) => part.replace(/^[\s,]*(\.{3}|…)[\s,]*|[\s,]*(\.{3}|…)[\s,!?]*$/g, '');

/** Answers that are right only with the words in their brackets. */
const NOT_ALONE: Record<string, string> = {
  'causative-passive': 'have to',
  'teiru-result': 'is',
  tearu: 'is done',
  teshimau: 'do',
  mono: 'would',
  ageku: 'finally',
};

/** The review rejected this answer, but the card still shows it: the operator has not approved the new card yet
 *  (docs/superpowers/specs/2026-12-25-beginner-card-proposals.md). Empty this list when the cards change. */
const WAITS_FOR_APPROVAL = ['曜: weekday'];

describe('the answers of each card in the app', () => {
  it.each([
    ['v-ijou-3', 'or more'],
    ['v-ika', 'or less'],
    ['v-ika', 'or fewer'],
    ['v-iki-3', 'bound for'],
    ['v-aru', 'a certain'],
    ['v-muke', 'intended for'],
    ['v-mochi', 'owner of'],
    ['v-nai', 'within'],
    ['v-dai-2', 'number'],
    ['v-mataha', 'or'],
    ['v-mataha', 'either or'],
    ['v-ikou-3', 'on and after'],
    ['v-ikou-3', 'onward'],
    ['v-narabini', 'and'],
    ['v-narabini', 'and also'],
    ['v-narabini', 'as well as'],
    ['v-nante', 'how'],
    ['chichi', 'my father'],
    ['zenzen', 'not at all'],
    ['v-okosu', 'to wake someone up'],
    ['v-banme', 'th'],
  ])('%s takes "%s"', (slug, typed) => {
    expect(result(word(slug), typed)).toBe('correct');
  });

  it.each([
    ['v-mataha', 'either'],
    ['v-ikou-3', 'from onward'],
    ['v-ikou-3', 'after'],
    ['v-narabini', 'both and'],
    ['v-narabini', 'both'],
  ])('%s does not take the fragment "%s"', (slug, typed) => {
    expect(result(word(slug), typed)).not.toBe('correct');
  });

  it('takes each part of a card without the dots that mark another word', () => {
    const wrong = cards.flatMap((card) =>
      [card.meaning, ...stored(card)].flatMap(split).filter((part) => part)
        .map((part) => noEdgeDots(noBrackets(part)))
        .filter((typed) => typed && typed !== NOT_ALONE[card.slug] && result(card, typed) !== 'correct')
        .map((typed) => `${card.type} ${card.slug}: ${typed}`),
    );
    expect(wrong).toEqual([]);
  });

  it('takes the words in brackets at the start or in the middle of an answer', () => {
    const wrong = cards.flatMap((card) =>
      split(card.meaning).map(noNote)
        .filter((part) => /\([^+,;/]*\)/.test(part))
        .map((part) => part.replace(/[()]/g, ''))
        .filter((typed) => result(card, typed) !== 'correct')
        .map((typed) => `${card.type} ${card.slug}: ${typed}`),
    );
    expect(wrong).toEqual([]);
  });

  it('stores no answer that nobody can type', () => {
    const wrong = cards.flatMap((card) =>
      stored(card)
        .filter((text) => text !== card.meaning)
        .filter((text) => {
          const normalized = normalizeMeaning(text);
          return !normalized || normalized !== normalized.trim() || text.split('(').length !== text.split(')').length;
        })
        .map((text) => `${card.type} ${card.slug}: ${text}`),
    );
    expect(wrong).toEqual([]);
  });

  it('does not take an answer that the review rejected', () => {
    const rejected: Record<string, string[]> = read('_build/word_list_overrides.json').not_accepted;
    const byName = new Map(
      items('vocabulary').map((w) => [`${w.primary_form}(${w.accepted_answers?.find((a) => a.answer_type === 'reading')?.answer_text})`, w]),
    );
    const wrong = Object.entries(rejected).flatMap(([name, answers]) => {
      const card = byName.get(name);
      return card ? answers.filter((typed) => result(card, typed) === 'correct').map((typed) => `${name}: ${typed}`) : [`${name}: no such word`];
    });
    expect(wrong).toEqual([]);
  });

  it('does not take a kanji answer that the review rejected', () => {
    const kanji = new Map(items('kanji').map((k) => [k.primary_form, k]));
    const decided: Record<string, { not?: string[] }> = read('_build/kanji_cards.json');
    const wrong = Object.entries(decided).flatMap(([char, card]) =>
      (card.not ?? []).filter((typed) => result(kanji.get(char)!, typed) === 'correct').map((typed) => `${char}: ${typed}`),
    );
    expect(wrong).toEqual(WAITS_FOR_APPROVAL);
  });

  it('keeps 礻 and 示 apart', () => {
    const radicals = new Map(items('radicals').map((r) => [r.primary_form, r]));
    expect(radicals.get('礻')!.slug).toBe('cult'); // the slug and the id stay
    expect(result(radicals.get('礻')!, 'offering table')).toBe('correct');
    expect(result(radicals.get('礻')!, 'altar')).toBe('incorrect');
    expect(result(radicals.get('示')!, 'altar')).toBe('correct');
    expect(result(radicals.get('示')!, 'offering table')).toBe('incorrect');
  });
});
