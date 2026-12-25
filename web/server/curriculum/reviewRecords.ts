import { createHash } from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import type { ContentType, ReviewStatus } from './types.js';

/**
 * Who read which text: `curriculum/_build/review_records.json`, the same file and
 * the same rules as `curriculum/_build/generate_content/reviews.py`.
 *
 * A record holds the fingerprint of the text that was read. It counts only while
 * the text has that fingerprint, so a change through any path ends the review.
 * Studio is the only writer of a "human" record; an "ai" record stays as it is.
 */

/** One text of an item: the lanes of reviews.py. */
export type Lane = 'radical' | 'kanji' | 'vocab' | 'examples' | 'grammar' | 'lesson' | 'pool' | 'passage';
type Entry = Record<string, unknown>;
type Reading = { by: string; on: string; text: string; errors?: unknown[] };
type Records = Record<string, { ai?: Reading; human?: Reading }>;

/** The texts that the review control of an item covers. */
const LANES: Record<ContentType, readonly Lane[]> = {
  radical: ['radical'],
  kanji: ['kanji'],
  vocabulary: ['vocab', 'examples'],
  grammar: ['lesson', 'pool'],
  reading: ['passage'],
};
/** The items with more than one text; each text has its own status and its own control. */
export const TEXTS: Partial<Record<ContentType, readonly Lane[]>> = {
  vocabulary: ['vocab', 'examples'],
  grammar: ['lesson', 'grammar', 'pool'],
};
export const FILES: Partial<Record<Lane, string>> = {
  radical: 'radicals/mnemonics.json',
  kanji: 'kanji/mnemonics.json',
  vocab: 'vocabulary/mnemonics.json',
  examples: 'vocabulary/examples.json',
  grammar: 'grammar/mnemonics.json',
  pool: 'grammar/pool.json',
};
const STORY_FIELD: Partial<Record<Lane, string>> = {
  radical: 'mnemonic_text',
  kanji: 'meaning_mnemonic',
  vocab: 'meaning_mnemonic',
  grammar: 'mnemonic_text',
};
const PASSAGE_FIELDS = ['title', 'body', 'english_translation', 'summary_ja', 'summary_en'];
const ABOUT =
  'Who read which text. A record counts while `text` is the fingerprint of the text of now. ' +
  'Written by Studio (human) and generate_content/content_review.py (ai).';

/** Sorted keys, and no `_meta` and no links: the JSON text that reviews.py hashes. */
function textOnly(value: unknown): unknown {
  if (Array.isArray(value)) return value.map(textOnly);
  if (!value || typeof value !== 'object') return value;
  const source = value as Entry;
  const keys = Object.keys(source).filter((key) => key !== '_meta' && key !== 'vocabulary_slugs');
  return Object.fromEntries(keys.sort().map((key) => [key, textOnly(source[key])]));
}

export function fingerprint(text: unknown): string {
  return createHash('sha256').update(JSON.stringify(textOnly(text))).digest('hex').slice(0, 16);
}

/** What a learner reads of an entry, or null when it has no text. */
function content(lane: Lane, entry: Entry | undefined): unknown {
  if (!entry) return null;
  if (lane === 'lesson') return { body: entry.body, caution_notes: entry.caution_notes };
  if (lane === 'examples') {
    const rows = entry.example_sentences as unknown[] | undefined;
    return rows?.length ? rows : null;
  }
  if (lane === 'pool') {
    if (!(entry.sentences as unknown[] | undefined)?.length) return null;
    return { accepted_meanings: entry.accepted_meanings ?? [], sentences: entry.sentences };
  }
  if (lane === 'passage') {
    const questions = ((entry.questions as Entry[] | undefined) ?? []).map((q) => ({
      prompt: q.prompt,
      accepted_answers: q.accepted_answers,
    }));
    return { ...Object.fromEntries(PASSAGE_FIELDS.map((key) => [key, entry[key] ?? ''])), questions };
  }
  return entry[STORY_FIELD[lane]!] ? entry : null;
}

/** The least reviewed status wins; 'none' counts as absent (`_merge_sidecar_meta` in generate.py). */
const RANK: ReviewStatus[] = ['flagged_for_rewrite', 'draft', 'reviewed', 'none'];

export function leastReviewed(statuses: ReviewStatus[]): ReviewStatus {
  return statuses.reduce((a, b) => (RANK.indexOf(b) < RANK.indexOf(a) ? b : a), 'none');
}

/** The records with the content files of now; each file is read once for each call of this function. */
export function openReviews(repoRoot: string) {
  const curriculum = path.join(repoRoot, 'curriculum');
  const recordsPath = path.join(curriculum, '_build', 'review_records.json');
  const { _about, ...records }: Records & { _about?: string } = fs.existsSync(recordsPath)
    ? JSON.parse(fs.readFileSync(recordsPath, 'utf8'))
    : {};
  const files = new Map<string, Record<string, Entry>>();

  function readFile(file: string): Record<string, Entry> {
    if (!files.has(file)) {
      const filePath = path.join(curriculum, file);
      files.set(file, fs.existsSync(filePath) ? JSON.parse(fs.readFileSync(filePath, 'utf8')) : {});
    }
    return files.get(file)!;
  }

  function entryOf(lane: Lane, slug: string): Entry | undefined {
    if (lane === 'passage') {
      const { passages } = readFile('readings/items.json') as unknown as { passages: Entry[] };
      return passages.find((p) => p.slug === slug);
    }
    if (lane === 'lesson') {
      const filePath = path.join(curriculum, 'grammar', 'lessons', `${slug}.md`);
      if (!fs.existsSync(filePath)) return undefined;
      const match = /^---\n([\s\S]*?)\n---\n([\s\S]*)$/.exec(fs.readFileSync(filePath, 'utf8'));
      if (!match) return undefined;
      const label = /^review_status:\s*(\S+)\s*$/m.exec(match[1])?.[1];
      const notes = /^caution_notes:\n((?:[ \t]*- .*(?:\n|$))*)/m.exec(match[1])?.[1] ?? '';
      const caution_notes = notes
        .split('\n')
        .filter((line) => line.trim())
        .map((line) => line.trim().slice(2).trim())
        .map((note) => (note.startsWith('"') ? (JSON.parse(note) as string) : note));
      return { body: match[2].trim(), caution_notes, _meta: { review_status: label } };
    }
    return readFile(FILES[lane]!)[slug];
  }

  /** The status that counts for the text of now: `status` in reviews.py. A passage has no label of its own. */
  function laneStatus(lane: Lane, slug: string): ReviewStatus {
    const entry = entryOf(lane, slug);
    const text = content(lane, entry);
    const now = text === null ? null : fingerprint(text);
    const { human, ai } = records[`${lane}:${slug}`] ?? {};
    const read = human !== undefined && human.text === now;
    const wrong = !read && ai !== undefined && ai.text === now && (ai.errors?.length ?? 0) > 0;
    const label = (entry?._meta as { review_status?: ReviewStatus } | undefined)?.review_status;
    if (lane === 'passage') return read ? 'reviewed' : wrong ? 'flagged_for_rewrite' : 'draft';
    if (!label) return 'none';
    if (wrong) return 'flagged_for_rewrite';
    return label === 'reviewed' && !read ? 'draft' : label;
  }

  return {
    /** The status of the shipped row: the one that generate.py writes. */
    status(type: ContentType, slug: string): ReviewStatus {
      const lanes: readonly Lane[] = type === 'grammar' ? ['lesson', 'grammar'] : LANES[type];
      return leastReviewed(lanes.map((lane) => laneStatus(lane, slug)));
    },

    /** The status of each text of an item that has more than one. */
    textStatuses(type: ContentType, slug: string): Partial<Record<Lane, ReviewStatus>> {
      return Object.fromEntries((TEXTS[type] ?? []).map((lane) => [lane, laneStatus(lane, slug)]));
    },

    /** The operator's own yes to the texts of now, or its end: one text, or each text of the item. Call it after the content files are written. */
    setHuman(targets: { type: ContentType; slug: string }[], reviewed: boolean, text?: Lane): void {
      const on = new Date().toLocaleDateString('sv'); // the local date as YYYY-MM-DD
      for (const { type, slug } of targets) {
        for (const lane of text ? [text] : LANES[type]) {
          const key = `${lane}:${slug}`;
          const text = content(lane, entryOf(lane, slug));
          const { human: _old, ...rest } = records[key] ?? {};
          records[key] =
            reviewed && text !== null
              ? { ...rest, human: { by: 'operator', on, text: fingerprint(text) } }
              : rest;
          if (Object.keys(records[key]).length === 0) delete records[key];
        }
      }
      const lines = Object.keys(records).sort().map((key) => `  ${JSON.stringify(key)}: ${JSON.stringify(records[key])}`);
      fs.mkdirSync(path.dirname(recordsPath), { recursive: true });
      fs.writeFileSync(`${recordsPath}.tmp`, `{\n${[`  "_about": ${JSON.stringify(ABOUT)}`, ...lines].join(',\n')}\n}\n`, 'utf8');
      fs.renameSync(`${recordsPath}.tmp`, recordsPath);
    },
  };
}
