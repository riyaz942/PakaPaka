import { normalizeKana } from '@/core/answer/readingEvaluator';

const PUNCTUATION_AND_SPACE = /[\p{P}\p{S}\s]/gu;
const POLITE_ENDING = /です$/u;

/**
 * NFKC folds full-width forms, `normalizeKana` folds katakana to hiragana, then punctuation,
 * spaces and a final です are dropped.
 */
function normalizeTestAnswer(text: string): string {
  const folded = normalizeKana(text.normalize('NFKC').toLowerCase());
  return folded.replace(PUNCTUATION_AND_SPACE, '').replace(POLITE_ENDING, '');
}

/**
 * Level-test answer matching (spec §7.4): punctuation ignored, with or without です. Kana and
 * kanji forms are both accepted through the question's widened accepted answers (§7.6).
 */
export function isAcceptedAnswer(answer: string, accepted: readonly string[]): boolean {
  const normalized = normalizeTestAnswer(answer);
  if (normalized === '') return false;
  return accepted.some((entry) => {
    const candidate = normalizeTestAnswer(entry);
    return candidate !== '' && candidate === normalized;
  });
}
