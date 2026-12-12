export type ImportSource = 'wanikani' | 'bunpro' | 'anki';

export type FsrsStateName = 'new' | 'learning' | 'review' | 'relearning';

export type FsrsImportState = {
  stability: number;
  difficulty: number;
  dueDate: string;
  state: FsrsStateName;
  reps: number;
  lapses: number;
  /** ts-fsrs learning-step index. Imported cards carry real stability, so they always start at step 0. */
  learningSteps: number;
  isBurned: boolean;
  srsStageLabel: string;
};

/** The fields the import reads. The live API sends no `srs_stage_name`, and `id` is outside `data`. */
export type WaniKaniAssignment = {
  subject_id: number;
  srs_stage: number;
  burned_at: string | null;
};

/** A WaniKani subject: `object` is radical, kanji, vocabulary or kana_vocabulary. */
export type WaniKaniSubject = {
  id: number;
  object: string;
  characters: string | null;
};

export type MappedImportItem = {
  itemId: string;
  externalId: string;
  srsStage: number;
  srsStageName: string;
  fsrsState: FsrsImportState;
};

export type UnmatchedImportItem = {
  externalId: string;
  srsStage: number;
  srsStageName: string;
};

export type ImportSummary = {
  source: ImportSource;
  mappedCount: number;
  unmatchedCount: number;
  burnedCount: number;
  apprenticeCount: number;
  warningMessage?: string;
};

export type ImportPreview = {
  source: ImportSource;
  mapped: MappedImportItem[];
  unmatched: UnmatchedImportItem[];
  summary: ImportSummary;
};

export type WaniKaniMapResult = {
  mapped: MappedImportItem[];
  unmatched: UnmatchedImportItem[];
  summary: ImportSummary;
};

export type BunproGrammarItem = {
  grammarPointId: string;
  srsStage: number;
  srsStageName: string;
};

export type BunproGrammarProgress = {
  items: BunproGrammarItem[];
  unavailableLevelCount: number;
};

export type BunproMapResult = {
  mapped: MappedImportItem[];
  unmatched: UnmatchedImportItem[];
  summary: ImportSummary;
};

export type AnkiCard = {
  id: number;
  nid: number;
  did: number;
  ivl: number;
  factor: number;
  reps: number;
  lapses: number;
  queue: number;
  type: number;
};

export type AnkiNote = {
  id: number;
  guid: string;
  mid: number;
  flds: string;
  sfld: string;
  tags: string;
};

export type AnkiParseResult = {
  notes: AnkiNote[];
  cards: AnkiCard[];
  deckName: string;
};

export type AnkiMapResult = {
  mapped: MappedImportItem[];
  unmatched: UnmatchedImportItem[];
  summary: ImportSummary;
};
