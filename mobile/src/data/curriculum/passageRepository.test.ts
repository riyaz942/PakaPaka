import { openDatabaseAsync } from 'expo-sqlite';

import {
  __mockResetSqlite,
  __mockSetPassageGrammarLinks,
  __mockSetPassageQuestions,
  __mockSetPassageVocabularyLinks,
  __mockSetReadingPassages,
} from '../../../__mocks__/expo-sqlite';

import {
  getAllPassageLinkedItemIds,
  getPassageById,
  getPassageLinkedItemIds,
  getPassageQuestions,
  getPassageWordIds,
  listAllPassages,
  listPassagesByLevel,
} from '@/data/curriculum/passageRepository';

describe('passageRepository', () => {
  beforeEach(() => {
    __mockResetSqlite();
  });

  async function seedPassages() {
    const db = await openDatabaseAsync('curriculum.db.test');

    __mockSetReadingPassages('curriculum.db.test', [
      {
        id: 2,
        level: 1,
        title: '買い物',
        body: '店で水を買います。',
        sort_order: 2,
      },
      {
        id: 1,
        level: 1,
        title: '自己紹介',
        body: '私は学生です。',
        sort_order: 1,
      },
      {
        id: 3,
        level: 2,
        title: '将来',
        body: '将来は日本に行きたいです。',
        sort_order: 1,
      },
    ]);

    __mockSetPassageQuestions('curriculum.db.test', [
      {
        id: 1,
        passage_id: 1,
        prompt: 'この人は何ですか？',
        accepted_answers: '["学生","がくせい"]',
        sort_order: 1,
      },
      {
        id: 2,
        passage_id: 2,
        prompt: '何を買いますか？',
        accepted_answers: '["水","みず"]',
        sort_order: 1,
      },
    ]);

    return db;
  }

  it('lists passages by level ordered by sort_order with question counts', async () => {
    const db = await seedPassages();
    const passages = listPassagesByLevel(db, 1);

    expect(passages).toHaveLength(2);
    expect(passages[0]).toEqual({
      id: '1',
      title: '自己紹介',
      level: 1,
      sortOrder: 1,
      questionCount: 1,
    });
    expect(passages[1]).toEqual({
      id: '2',
      title: '買い物',
      level: 1,
      sortOrder: 2,
      questionCount: 1,
    });
  });

  it('returns empty list for levels without passages', async () => {
    const db = await seedPassages();
    expect(listPassagesByLevel(db, 5)).toEqual([]);
  });

  it('returns passage detail by id', async () => {
    const db = await seedPassages();
    const passage = getPassageById(db, '1');

    expect(passage).toEqual({
      id: '1',
      title: '自己紹介',
      body: '私は学生です。',
      bodyFurigana: null,
      summaryJa: null,
      summaryEn: null,
      level: 1,
      sortOrder: 1,
    });
  });

  it('returns null for unknown passage id', async () => {
    const db = await seedPassages();
    expect(getPassageById(db, '999')).toBeNull();
  });

  it('returns questions ordered by sort_order with parsed accepted answers', async () => {
    const db = await seedPassages();
    const questions = getPassageQuestions(db, '1');

    expect(questions).toHaveLength(1);
    expect(questions[0]).toEqual({
      id: '1',
      passageId: '1',
      prompt: 'この人は何ですか？',
      promptFurigana: null,
      acceptedAnswers: ['学生', 'がくせい'],
      sortOrder: 1,
    });
  });

  it('lists all passages easiest level first, then sort order', async () => {
    const db = await seedPassages();
    const all = listAllPassages(db);

    expect(all.map((p) => p.id)).toEqual(['1', '2', '3']);
    expect(all[0].level).toBe(1);
  });

  it('returns combined vocab + grammar linked item ids for a passage', async () => {
    const db = await seedPassages();
    __mockSetPassageVocabularyLinks('curriculum.db.test', [
      { passage_id: 1, vocabulary_item_id: 10 },
      { passage_id: 1, vocabulary_item_id: 11 },
      { passage_id: 2, vocabulary_item_id: 12 },
    ]);
    __mockSetPassageGrammarLinks('curriculum.db.test', [
      { passage_id: 1, grammar_item_id: 30 },
    ]);

    expect(getPassageLinkedItemIds(db, '1')).toEqual(['10', '11', '30']);
    expect(getPassageLinkedItemIds(db, '3')).toEqual([]);
  });

  it('returns only the word (vocabulary) ids of a passage, not its grammar', async () => {
    const db = await seedPassages();
    __mockSetPassageVocabularyLinks('curriculum.db.test', [
      { passage_id: 1, vocabulary_item_id: 10 },
      { passage_id: 1, vocabulary_item_id: 11 },
      { passage_id: 2, vocabulary_item_id: 12 },
    ]);
    __mockSetPassageGrammarLinks('curriculum.db.test', [
      { passage_id: 1, grammar_item_id: 30 },
    ]);

    expect(getPassageWordIds(db, '1')).toEqual(['10', '11']);
    expect(getPassageWordIds(db, '3')).toEqual([]);
  });

  it('batches linked item ids for every passage in one pass', async () => {
    const db = await seedPassages();
    __mockSetPassageVocabularyLinks('curriculum.db.test', [
      { passage_id: 1, vocabulary_item_id: 10 },
      { passage_id: 1, vocabulary_item_id: 11 },
      { passage_id: 2, vocabulary_item_id: 12 },
    ]);
    __mockSetPassageGrammarLinks('curriculum.db.test', [
      { passage_id: 1, grammar_item_id: 30 },
      { passage_id: 2, grammar_item_id: 31 },
    ]);

    const byPassage = getAllPassageLinkedItemIds(db);

    expect(byPassage.get('1')).toEqual(['10', '11', '30']);
    expect(byPassage.get('2')).toEqual(['12', '31']);
    // Passage 3 has no links at all and is simply absent from the map.
    expect(byPassage.has('3')).toBe(false);
  });

  it('exposes passage summaries alongside the body', async () => {
    const db = await openDatabaseAsync('curriculum.db.test');
    __mockSetReadingPassages('curriculum.db.test', [
      {
        id: 1,
        level: 1,
        title: '自己紹介',
        body: '私は学生です。',
        summary_ja: '学生の自己紹介。',
        summary_en: 'A student introduces themselves.',
        sort_order: 1,
      },
    ]);

    const passage = getPassageById(db, '1');

    expect(passage?.summaryJa).toBe('学生の自己紹介。');
    expect(passage?.summaryEn).toBe('A student introduces themselves.');
  });

});
