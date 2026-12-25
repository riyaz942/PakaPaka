import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';

import { loadCurriculum } from './loader.js';
import { fingerprint, openReviews } from './reviewRecords.js';
import type { ContentType, ReviewStatus } from './types.js';
import { saveItem, updateGrammarMnemonicReviewStatus, updateReviewStatus, updateReviewStatusBulk } from './writer.js';

const REPO = path.resolve(import.meta.dirname, '../../..');

/** A scratch repo: the real curriculum, with no review records. */
function scratchRepo(): string {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'studio-reviews-'));
  fs.cpSync(path.join(REPO, 'curriculum'), path.join(root, 'curriculum'), {
    recursive: true,
    filter: (src) => !src.includes(`${path.sep}_build`),
  });
  return root;
}

const read = (root: string, file: string) => JSON.parse(fs.readFileSync(path.join(root, 'curriculum', file), 'utf8'));
const records = (root: string) => {
  const { _about, ...rest } = read(root, '_build/review_records.json');
  assert.ok(_about);
  return rest as Record<string, { human?: { by: string; on: string; text: string }; ai?: unknown }>;
};
const shown = (root: string, type: ContentType, slug: string) => loadCurriculum(root).bySlug.get(`${type}:${slug}`)!;
const flip = (root: string, type: ContentType, slug: string, status: ReviewStatus) =>
  assert.deepEqual(updateReviewStatus(root, type, slug, status), { ok: true });

test('the fingerprint is the one of generate_content/reviews.py', () => {
  // The same fixture and the same value are in generate_content/test_reviews.py.
  const story = {
    meaning_mnemonic: 'A <kanji>tree</kanji>.',
    reading_mnemonic: '「き」 "key"\n',
    _meta: { review_status: 'draft' },
  };
  assert.equal(fingerprint(story), '0810f2c4637f9378');
  assert.equal(fingerprint({ body: 'The body.', caution_notes: ['Say wa, not ha.'] }), 'c9cec3ca5b261bdd');
});

test('Studio reads each lesson as reviews.py does: the records of the operator count here too', () => {
  const real: Record<string, { human?: { text: string } }> = read(REPO, '_build/review_records.json');
  const read_ = Object.keys(real).filter((key) => key.startsWith('lesson:') && real[key].human);
  const reviews = openReviews(REPO);
  const lost = read_.filter((key) => reviews.textStatuses('grammar', key.slice('lesson:'.length)).lesson !== 'reviewed');
  assert.deepEqual(lost, []);
});

test('"reviewed" records the operator for each text of a word, and "draft" takes it back', () => {
  const root = scratchRepo();
  flip(root, 'vocabulary', 'hon', 'reviewed');
  assert.deepEqual(Object.keys(records(root)).sort(), ['examples:hon', 'vocab:hon']);
  const human = records(root)['vocab:hon'].human!;
  assert.equal(human.by, 'operator');
  assert.match(human.on, /^\d{4}-\d{2}-\d{2}$/);
  assert.equal(human.text, fingerprint(read(root, 'vocabulary/mnemonics.json').hon));
  assert.equal(shown(root, 'vocabulary', 'hon').reviewStatus, 'reviewed');
  flip(root, 'vocabulary', 'hon', 'draft');
  assert.deepEqual(records(root), {});
});

test('a text that changes in Studio is a draft again, and its record does not count', () => {
  const root = scratchRepo();
  flip(root, 'vocabulary', 'hon', 'reviewed');
  const raw = shown(root, 'vocabulary', 'hon').raw;
  assert.deepEqual(saveItem(root, 'vocabulary', 'hon', { ...raw, meaning_mnemonic: 'A new <vocabulary>book</vocabulary> story.' }), { ok: true });
  assert.equal(read(root, 'vocabulary/mnemonics.json').hon._meta.review_status, 'draft');
  assert.equal(read(root, 'vocabulary/examples.json').hon._meta.review_status, 'reviewed'); // the other text did not change
  assert.equal(shown(root, 'vocabulary', 'hon').reviewStatus, 'draft');
  assert.notEqual(records(root)['vocab:hon'].human!.text, fingerprint(read(root, 'vocabulary/mnemonics.json').hon));
});

test('an edit of a flagged text takes the flag away', () => {
  const root = scratchRepo();
  flip(root, 'kanji', 'tree', 'flagged_for_rewrite');
  const raw = shown(root, 'kanji', 'tree').raw;
  assert.deepEqual(saveItem(root, 'kanji', 'tree', { ...raw, reading_mnemonic: 'New <reading>き</reading>.' }), { ok: true });
  assert.equal(shown(root, 'kanji', 'tree').reviewStatus, 'draft');
});

test('the lesson control reads the lesson and its sentences, the story control reads the story', () => {
  const root = scratchRepo();
  flip(root, 'grammar', 'wa-topic', 'reviewed');
  assert.deepEqual(Object.keys(records(root)).sort(), ['lesson:wa-topic', 'pool:wa-topic']);
  assert.deepEqual(updateGrammarMnemonicReviewStatus(root, 'wa-topic', 'reviewed'), { ok: true });
  assert.ok(records(root)['grammar:wa-topic'].human);
});

test('a change of a caution note ends the review of the lesson', () => {
  const root = scratchRepo();
  const lesson = () => openReviews(root).textStatuses('grammar', 'wa-topic').lesson;
  assert.deepEqual(updateReviewStatus(root, 'grammar', 'wa-topic', 'reviewed', 'lesson'), { ok: true });
  assert.equal(lesson(), 'reviewed');
  const file = path.join(root, 'curriculum/grammar/lessons/wa-topic.md');
  fs.writeFileSync(file, fs.readFileSync(file, 'utf8').replace('is pronounced wa, not ha', 'is pronounced ha, not wa'));
  assert.equal(lesson(), 'draft');
});

test('each text of a word and of a grammar point has its own status', () => {
  const root = scratchRepo();
  const story = read(root, 'vocabulary/mnemonics.json').hon;
  assert.deepEqual(updateReviewStatus(root, 'vocabulary', 'hon', 'flagged_for_rewrite', 'examples'), { ok: true });
  assert.equal(read(root, 'vocabulary/examples.json').hon._meta.review_status, 'flagged_for_rewrite');
  assert.deepEqual(read(root, 'vocabulary/mnemonics.json').hon, story); // the lanes keep the story
  assert.equal(shown(root, 'vocabulary', 'hon').reviewStatus, 'flagged_for_rewrite');
  assert.equal(openReviews(root).textStatuses('vocabulary', 'hon').examples, 'flagged_for_rewrite');

  const lesson = fs.readFileSync(path.join(root, 'curriculum/grammar/lessons/wa-topic.md'), 'utf8');
  assert.deepEqual(updateReviewStatus(root, 'grammar', 'wa-topic', 'flagged_for_rewrite', 'pool'), { ok: true });
  assert.equal(read(root, 'grammar/pool.json')['wa-topic']._meta.review_status, 'flagged_for_rewrite');
  assert.equal(fs.readFileSync(path.join(root, 'curriculum/grammar/lessons/wa-topic.md'), 'utf8'), lesson);
  assert.deepEqual(records(root), {});

  assert.deepEqual(updateReviewStatus(root, 'grammar', 'wa-topic', 'reviewed', 'pool'), { ok: true });
  assert.deepEqual(Object.keys(records(root)), ['pool:wa-topic']);
  assert.equal(openReviews(root).textStatuses('grammar', 'wa-topic').pool, 'reviewed');
});

test('a text that the item does not have is refused', () => {
  const root = scratchRepo();
  assert.equal(updateReviewStatus(root, 'kanji', 'tree', 'flagged_for_rewrite', 'pool').ok, false);
  const file = path.join(root, 'curriculum/grammar/mnemonics.json');
  fs.writeFileSync(file, '{}');
  assert.equal(updateReviewStatus(root, 'grammar', 'wa-topic', 'flagged_for_rewrite', 'grammar').ok, false); // no story yet
  assert.equal(fs.readFileSync(file, 'utf8'), '{}');
});

test('a passage has a review through its record only', () => {
  const root = scratchRepo();
  const slug = 'tabemasen-ka';
  assert.equal(shown(root, 'reading', slug).reviewStatus, 'draft');
  flip(root, 'reading', slug, 'reviewed');
  assert.equal(shown(root, 'reading', slug).reviewStatus, 'reviewed');
  assert.equal('_meta' in shown(root, 'reading', slug).raw, false); // the schema of a passage has no _meta

  const refused = updateReviewStatus(root, 'reading', slug, 'flagged_for_rewrite');
  assert.equal(refused.ok, false);

  const file = path.join(root, 'curriculum/readings/items.json');
  fs.writeFileSync(file, fs.readFileSync(file, 'utf8').replace(shown(root, 'reading', slug).raw.title as string, 'x'));
  assert.equal(shown(root, 'reading', slug).reviewStatus, 'draft');
});

test('an AI review stays, and its error shows on a text that no human read', () => {
  const root = scratchRepo();
  const file = path.join(root, 'curriculum/_build/review_records.json');
  const text = fingerprint(read(root, 'kanji/mnemonics.json').tree);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const ai = { by: 'some-model', on: '2026-12-25', text, errors: [{ code: 'M', quote: 'x', fix: 'y' }] };
  fs.writeFileSync(file, JSON.stringify({ _about: 'x', 'kanji:tree': { ai } }));
  flip(root, 'kanji', 'tree', 'draft');
  assert.equal(shown(root, 'kanji', 'tree').reviewStatus, 'flagged_for_rewrite');
  flip(root, 'kanji', 'tree', 'reviewed');
  assert.equal(shown(root, 'kanji', 'tree').reviewStatus, 'reviewed'); // the operator outranks it
  assert.deepEqual(records(root)['kanji:tree'].ai, ai);
});

test('a bulk flip records every item', () => {
  const root = scratchRepo();
  const items = [{ type: 'kanji' as const, slug: 'tree' }, { type: 'vocabulary' as const, slug: 'hon' }];
  assert.deepEqual(updateReviewStatusBulk(root, items, 'reviewed'), { ok: true, updated: 2 });
  assert.deepEqual(Object.keys(records(root)).sort(), ['examples:hon', 'kanji:tree', 'vocab:hon']);
});
