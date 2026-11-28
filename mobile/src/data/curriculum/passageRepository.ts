import type { SQLiteDatabase } from 'expo-sqlite';

export type PassageListItem = {
  id: string;
  title: string;
  level: number;
  sortOrder: number;
  questionCount: number;
};

export type PassageDetail = {
  id: string;
  title: string;
  body: string;
  bodyFurigana: string | null;
  /** Bilingual one-line summaries (FR66); null until authored. */
  summaryJa: string | null;
  summaryEn: string | null;
  level: number;
  sortOrder: number;
};

export type PassageQuestion = {
  id: string;
  passageId: string;
  prompt: string;
  promptFurigana: string | null;
  acceptedAnswers: string[];
  sortOrder: number;
};

type PassageListRow = {
  id: number | string;
  title: string;
  level: number;
  sort_order: number;
  question_count: number;
};

type PassageDetailRow = {
  id: number | string;
  title: string;
  body: string;
  body_furigana: string | null;
  summary_ja: string | null;
  summary_en: string | null;
  level: number;
  sort_order: number;
};

type PassageQuestionRow = {
  id: number | string;
  passage_id: number | string;
  prompt: string;
  prompt_furigana: string | null;
  accepted_answers: string;
  sort_order: number;
};

function mapPassageListRow(row: PassageListRow): PassageListItem {
  return {
    id: String(row.id),
    title: row.title,
    level: row.level,
    sortOrder: row.sort_order,
    questionCount: row.question_count,
  };
}

function mapPassageDetailRow(row: PassageDetailRow): PassageDetail {
  return {
    id: String(row.id),
    title: row.title,
    body: row.body,
    bodyFurigana: row.body_furigana ?? null,
    summaryJa: row.summary_ja ?? null,
    summaryEn: row.summary_en ?? null,
    level: row.level,
    sortOrder: row.sort_order,
  };
}

export function listPassagesByLevel(
  db: SQLiteDatabase,
  level: number,
): PassageListItem[] {
  const rows = db.getAllSync<PassageListRow>(
    `SELECT rp.id, rp.title, rp.level, rp.sort_order,
            (SELECT COUNT(*) FROM passage_questions pq WHERE pq.passage_id = rp.id) AS question_count
     FROM reading_passages rp
     WHERE rp.level = ?
     ORDER BY rp.sort_order ASC`,
    level,
  );
  return rows.map(mapPassageListRow);
}

export function getPassageById(db: SQLiteDatabase, id: string): PassageDetail | null {
  const row = db.getFirstSync<PassageDetailRow>(
    `SELECT id, title, body, body_furigana, summary_ja, summary_en, level, sort_order
     FROM reading_passages WHERE id = ?`,
    Number(id),
  );
  return row ? mapPassageDetailRow(row) : null;
}

export type PassageSummary = {
  id: string;
  title: string;
  level: number;
  sortOrder: number;
};

/** All passages, lowest level first then sort order (readiness scan). */
export function listAllPassages(db: SQLiteDatabase): PassageSummary[] {
  const rows = db.getAllSync<{
    id: number | string;
    title: string;
    level: number;
    sort_order: number;
  }>(`SELECT id, title, level, sort_order FROM reading_passages`);

  return rows
    .map((row) => ({
      id: String(row.id),
      title: row.title,
      level: row.level,
      sortOrder: row.sort_order,
    }))
    .sort((left, right) => {
      const levelCompare = left.level - right.level;
      if (levelCompare !== 0) return levelCompare;
      return left.sortOrder - right.sortOrder;
    });
}

/**
 * Linked vocab + grammar item IDs for a passage (FR68 derived unlock inputs).
 * Reads the compiled `passage_vocabulary_links` / `passage_grammar_links`.
 */
export function getPassageLinkedItemIds(db: SQLiteDatabase, passageId: string): string[] {
  const vocabRows = db.getAllSync<{ vocabulary_item_id: number | string }>(
    `SELECT vocabulary_item_id FROM passage_vocabulary_links WHERE passage_id = ?`,
    Number(passageId),
  );
  const grammarRows = db.getAllSync<{ grammar_item_id: number | string }>(
    `SELECT grammar_item_id FROM passage_grammar_links WHERE passage_id = ?`,
    Number(passageId),
  );
  return [
    ...vocabRows.map((row) => String(row.vocabulary_item_id)),
    ...grammarRows.map((row) => String(row.grammar_item_id)),
  ];
}

/** The word (vocabulary) item ids of a passage, without its grammar: the level test (§7.4). */
export function getPassageWordIds(db: SQLiteDatabase, passageId: string): string[] {
  const rows = db.getAllSync<{ vocabulary_item_id: number | string }>(
    `SELECT vocabulary_item_id FROM passage_vocabulary_links WHERE passage_id = ?`,
    Number(passageId),
  );
  return rows.map((row) => String(row.vocabulary_item_id));
}

/**
 * Linked vocab + grammar item IDs for every passage, in one pass per link
 * table. Callers that evaluate unlock across the whole library (Browse's lock
 * facet, Home reading readiness) use this instead of calling
 * `getPassageLinkedItemIds` per passage, which was an N+1 (deferred from 2.2).
 *
 * Passages with no links at all are simply absent from the map; callers decide
 * what an unlinked passage means (see `listPassageUnlockStates`).
 */
export function getAllPassageLinkedItemIds(db: SQLiteDatabase): Map<string, string[]> {
  const byPassageId = new Map<string, string[]>();

  const append = (passageId: string, itemId: string): void => {
    const existing = byPassageId.get(passageId);
    if (existing) {
      existing.push(itemId);
    } else {
      byPassageId.set(passageId, [itemId]);
    }
  };

  const vocabRows = db.getAllSync<{
    passage_id: number | string;
    vocabulary_item_id: number | string;
  }>(`SELECT passage_id, vocabulary_item_id FROM passage_vocabulary_links`);
  for (const row of vocabRows) {
    append(String(row.passage_id), String(row.vocabulary_item_id));
  }

  const grammarRows = db.getAllSync<{
    passage_id: number | string;
    grammar_item_id: number | string;
  }>(`SELECT passage_id, grammar_item_id FROM passage_grammar_links`);
  for (const row of grammarRows) {
    append(String(row.passage_id), String(row.grammar_item_id));
  }

  return byPassageId;
}

export function getPassageQuestions(db: SQLiteDatabase, passageId: string): PassageQuestion[] {
  const rows = db.getAllSync<PassageQuestionRow>(
    `SELECT id, passage_id, prompt, prompt_furigana, accepted_answers, sort_order
     FROM passage_questions WHERE passage_id = ? ORDER BY sort_order ASC`,
    Number(passageId),
  );
  return rows.map((row) => ({
    id: String(row.id),
    passageId: String(row.passage_id),
    prompt: row.prompt,
    promptFurigana: row.prompt_furigana ?? null,
    acceptedAnswers: JSON.parse(row.accepted_answers) as string[],
    sortOrder: row.sort_order,
  }));
}
