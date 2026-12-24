import { isDeepStrictEqual } from 'node:util';
import fs from 'node:fs';
import path from 'node:path';
import { itemKey, type ContentType } from './types.js';

/**
 * What the word-list build wrote for review: the marks of reports/content_marks.py, the tables of
 * wordlist/build.py, reports/coverage.py and content_marks.py, and the beginner layer. Only the beginner
 * layer is written here; the operator then runs the build again.
 */

const FILES = {
  words: 'word_list.json',
  layer: 'beginner_layer.json',
  report: 'reports/word-list-report.json',
  marks: 'reports/content-marks.json',
  draft: 'reports/reference-draft.json',
} as const;

export type ReportTable = {
  id: string;
  title: string;
  note?: string;
  cols: string[];
  rows: (string | number | null)[][];
};

export type BeginnerObjective = { id: string; can_do: string; by_level: number; groups: string[]; add: string[] };

export type WordListReport = {
  tables: ReportTable[];
  /** The release checks that a person or new content must clear. */
  gate: { check: string; count: number; examples: string[] }[];
  /** type -> mark -> number of items */
  markCounts: Record<string, Record<string, number>>;
  starter: string[];
  objectives: BeginnerObjective[];
};

export type ItemReview = {
  mark: string | null;
  markReasons: string[];
  source: string | null;
  reading: string | null;
  registerLabel: string | null;
  registerNote: string | null;
  /** The level before this word list, for a word that moved. */
  levelBefore: number | null;
};

type WordRow = {
  slug: string;
  reading: string;
  source: string;
  jlpt: number | null;
  sub_rank: number | null;
  soft_pin: boolean;
  register_label: string;
  register_note: string;
  level_today: number | null;
};

type MarksFile = {
  marks: Record<string, { mark: string; reasons: string[] }>;
  gate: WordListReport['gate'];
  tables: ReportTable[];
};

type LayerFile = { starter: string[]; objectives: BeginnerObjective[] };

function fileOf(root: string, name: keyof typeof FILES): string {
  return path.join(root, 'curriculum', '_build', FILES[name]);
}

function read<T>(root: string, name: keyof typeof FILES): T {
  return JSON.parse(fs.readFileSync(fileOf(root, name), 'utf8')) as T;
}

/** content_marks.py calls a passage "passage"; Studio calls its type "reading". */
function typeOfMark(key: string): string {
  const kind = key.slice(0, key.indexOf(':'));
  return kind === 'passage' ? 'reading' : kind;
}

function sourceLabel(word: WordRow): string {
  const [kind, name] = word.source.split(':');
  const label =
    kind === 'layer'
      ? `beginner: ${name}`
      : kind === 'jlpt'
        ? `JLPT N${word.jlpt}`
        : kind === 'subtitles'
          ? `subtitles #${word.sub_rank}`
          : kind === 'apart'
            ? `apart from ${name}`
            : word.source;
  return word.soft_pin ? `${label}, soft pin` : label;
}

/** The review fields of each item. A curriculum without the build files has none. */
export function loadItemReviews(root: string): (type: ContentType, slug: string, level: number) => ItemReview {
  const marks = new Map<string, { mark: string; reasons: string[] }>();
  if (fs.existsSync(fileOf(root, 'marks'))) {
    for (const [key, value] of Object.entries(read<MarksFile>(root, 'marks').marks)) {
      marks.set(itemKey(typeOfMark(key) as ContentType, key.slice(key.indexOf(':') + 1)), value);
    }
  }
  const words = new Map<string, WordRow>(
    fs.existsSync(fileOf(root, 'words'))
      ? read<{ words: WordRow[] }>(root, 'words').words.map((w) => [w.slug, w])
      : [],
  );
  return (type, slug, level) => {
    const mark = marks.get(itemKey(type, slug));
    const word = type === 'vocabulary' ? words.get(slug) : undefined;
    return {
      mark: mark?.mark ?? null,
      markReasons: mark?.reasons ?? [],
      source: word ? sourceLabel(word) : null,
      reading: word?.reading || null,
      registerLabel: word?.register_label || null,
      registerNote: word?.register_note || null,
      levelBefore: word && word.level_today !== level ? word.level_today : null,
    };
  };
}

export function readWordListReport(root: string): WordListReport {
  const marks = read<MarksFile>(root, 'marks');
  const layer = read<LayerFile>(root, 'layer');
  const draft = read<{ references: { id: string; old_slug: string; text: string; reason: string }[] }>(root, 'draft');
  const markCounts: WordListReport['markCounts'] = {};
  for (const [key, { mark }] of Object.entries(marks.marks)) {
    const counts = (markCounts[typeOfMark(key)] ??= {});
    counts[mark] = (counts[mark] ?? 0) + 1;
  }
  return {
    tables: [
      ...read<{ tables: ReportTable[] }>(root, 'report').tables,
      ...marks.tables,
      {
        id: 'reference-draft',
        title: 'Old references that wait in the draft',
        note: 'These sentences and passages link a word that left. generate.py leaves them out until new content replaces them.',
        cols: ['Where', 'Text', 'Old word', 'Why'],
        rows: draft.references.map((r) => [r.id, r.text, r.old_slug, r.reason]),
      },
    ],
    gate: marks.gate,
    markCounts,
    starter: layer.starter,
    objectives: layer.objectives.map(({ id, can_do, by_level, groups, add }) => ({ id, can_do, by_level, groups, add })),
  };
}

/** 水 or 人(ひと): the spelling, and the reading when the spelling has more than one. */
const WORD = /^[^()[\]"\\\s]+(\([ぁ-ゟァ-ヿ]+\))?$/;

function isStringList(value: unknown): value is string[] {
  return Array.isArray(value) && value.every((v) => typeof v === 'string' && v.trim() !== '');
}

/**
 * Adds and removes words of objectives. The file is laid out by hand, so only the `add` lists change in it.
 * The next run of wordlist/build.py checks that each word is in the dictionary.
 */
export function updateBeginnerLayer(root: string, body: unknown): { ok: true } | { ok: false; errors: string[] } {
  const changes = (body as { objectives?: unknown } | null)?.objectives;
  if (!Array.isArray(changes)) return { ok: false, errors: ['objectives must be a list'] };

  const filePath = fileOf(root, 'layer');
  let text = fs.readFileSync(filePath, 'utf8');
  const layer = JSON.parse(text) as LayerFile;
  const errors: string[] = [];
  for (const change of changes as ({ id?: unknown; add?: unknown; remove?: unknown } | null)[]) {
    const objective = layer.objectives.find((o) => o.id === change?.id);
    if (!objective) {
      errors.push(`no objective has the id ${String(change?.id)}`);
      continue;
    }
    const { add, remove } = change!;
    if (!isStringList(add) || !isStringList(remove)) {
      errors.push(`${objective.id}: add and remove must be lists of words`);
      continue;
    }
    for (const word of add) {
      if (!WORD.test(word)) errors.push(`${word}: write a word as 水 or 人(ひと)`);
      else if (objective.add.includes(word)) errors.push(`${objective.id} has ${word} already`);
    }
    for (const word of remove) {
      if (!objective.add.includes(word)) errors.push(`${objective.id} does not have ${word}`);
    }
    objective.add = [...objective.add.filter((w) => !remove.includes(w)), ...new Set(add)];
    const from = text.indexOf('"add": [', text.indexOf(`{"id": ${JSON.stringify(objective.id)}`));
    const list = objective.add.map((w) => JSON.stringify(w)).join(', ');
    text = `${text.slice(0, from)}"add": [${list}]${text.slice(text.indexOf(']', from) + 1)}`;
  }
  if (errors.length > 0) return { ok: false, errors };
  if (!isDeepStrictEqual(JSON.parse(text), layer)) {
    return { ok: false, errors: ['beginner_layer.json has a new layout: change it by hand'] };
  }
  fs.writeFileSync(`${filePath}.tmp`, text, 'utf8');
  fs.renameSync(`${filePath}.tmp`, filePath);
  return { ok: true };
}
