import assert from 'node:assert/strict';
import fs from 'node:fs';
import type { AddressInfo } from 'node:net';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';

import express from 'express';

import { createCurriculumRouter } from './api.js';
import { loadCurriculum, reload } from './loader.js';
import { itemKey } from './types.js';
import { readWordListReport, updateBeginnerLayer } from './wordListReport.js';

const LAYER = `{
"starter": ["はい", "これ"],
"objectives": [
{"id": "hello", "can_do": "say hello", "by_level": 1, "groups": [], "add": ["水", "一"], "sentences": [
    {"ja": "はい。", "grammar": []}
]},
{"id": "greet", "can_do": "greet people", "by_level": 2, "groups": ["GREETINGS_EXPR"], "add": [], "sentences": []}
]
}
`;

function fixture(withReports = true): string {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), 'studio-word-list-'));
  const write = (rel: string, data: unknown) => {
    const file = path.join(root, 'curriculum', rel);
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, typeof data === 'string' ? data : JSON.stringify(data));
  };
  write('metadata.json', { version: '1' });
  write('vocabulary/items.json', {
    items: [
      { slug: 'mizu', level: 3, primary_form: '水', meaning: 'water', sort_order: 1 },
      { slug: 'v-atarashii', level: 3, primary_form: '新', meaning: 'new', sort_order: 2 },
      { slug: 'hai', level: 1, primary_form: 'はい', meaning: 'yes', sort_order: 1 },
    ],
  });
  write('kanji/items.json', { items: [{ slug: 'mizu', level: 3, primary_form: '水', meaning: 'water', sort_order: 1 }] });
  write('readings/items.json', { passages: [{ slug: 'p1', level: 3, title: 't' }] });
  write('_build/beginner_layer.json', LAYER);
  if (!withReports) return root;
  const word = { reading: '', register_label: '', register_note: '', jlpt: null, sub_rank: null, soft_pin: false, level_today: null };
  write('_build/word_list.json', {
    words: [
      { ...word, slug: 'mizu', reading: 'みず', source: 'jlpt', jlpt: 5, soft_pin: true, level_today: 6 },
      { ...word, slug: 'v-atarashii', source: 'subtitles', sub_rank: 812, register_label: 'formal', register_note: 'formal speech' },
      { ...word, slug: 'hai', source: 'layer:hello', level_today: 1 },
    ],
  });
  write('_build/reports/content-marks.json', {
    marks: {
      'vocabulary:mizu': { mark: 'regenerate-later-word', reasons: ['regenerate-later-word: example 1 uses 茶 (level 9)'] },
      'vocabulary:v-atarashii': { mark: 'new', reasons: ['new'] },
      'kanji:mizu': { mark: 'keep', reasons: [] },
      'passage:p1': { mark: 'keep', reasons: [] },
    },
    gate: [{ check: 'spellings with an open decision', count: 1, examples: ['うち'] }],
    tables: [{ id: 'beginner-sentences', title: 'Sentences', cols: ['Objective'], rows: [['hello']] }],
  });
  write('_build/reports/word-list-report.json', { tables: [{ id: 'merges', title: 'Merges', cols: ['A'], rows: [['x']] }] });
  write('_build/reports/reference-draft.json', {
    references: [{ where: 'grammar', id: 'grammar:x#1', old_slug: 'gone', text: '部屋', reason: 'the word left the list' }],
  });
  return root;
}

const layerOf = (root: string) => fs.readFileSync(path.join(root, 'curriculum/_build/beginner_layer.json'), 'utf8');

test('an item gets its mark, its source and its old level', () => {
  const { bySlug } = loadCurriculum(fixture());
  const mizu = bySlug.get(itemKey('vocabulary', 'mizu'))!;
  assert.equal(mizu.mark, 'regenerate-later-word');
  assert.deepEqual(mizu.markReasons, ['regenerate-later-word: example 1 uses 茶 (level 9)']);
  assert.equal(mizu.source, 'JLPT N5, soft pin');
  assert.equal(mizu.reading, 'みず');
  assert.equal(mizu.levelBefore, 6);
  const fresh = bySlug.get(itemKey('vocabulary', 'v-atarashii'))!;
  assert.equal(fresh.source, 'subtitles #812');
  assert.equal(fresh.registerLabel, 'formal');
  assert.equal(fresh.registerNote, 'formal speech');
  assert.equal(fresh.levelBefore, null);
  const hai = bySlug.get(itemKey('vocabulary', 'hai'))!;
  assert.equal(hai.source, 'beginner: hello');
  assert.equal(hai.levelBefore, null, 'a word that did not move has no old level');
  assert.equal(hai.mark, null);
  // the kanji and the word share a slug; a passage is a "reading" here
  assert.equal(bySlug.get(itemKey('kanji', 'mizu'))!.mark, 'keep');
  assert.equal(bySlug.get(itemKey('kanji', 'mizu'))!.source, null);
  assert.equal(bySlug.get(itemKey('reading', 'p1'))!.mark, 'keep');
});

test('a curriculum with no reports still loads', () => {
  const { bySlug } = loadCurriculum(fixture(false));
  assert.equal(bySlug.get(itemKey('vocabulary', 'mizu'))!.mark, null);
  assert.equal(bySlug.get(itemKey('vocabulary', 'mizu'))!.source, null);
});

test('the report holds the tables of each file, the mark counts and the beginner layer', () => {
  const report = readWordListReport(fixture());
  assert.deepEqual(report.tables.map((t) => t.id), ['merges', 'beginner-sentences', 'reference-draft']);
  assert.deepEqual(report.tables[2].rows, [['grammar:x#1', '部屋', 'gone', 'the word left the list']]);
  assert.deepEqual(report.markCounts.vocabulary, { 'regenerate-later-word': 1, new: 1 });
  assert.equal(report.gate[0].count, 1);
  assert.deepEqual(report.starter, ['はい', 'これ']);
  assert.deepEqual(report.objectives.map((o) => [o.id, o.add]), [['hello', ['水', '一']], ['greet', []]]);
});

test('a change of the beginner layer touches only the word lists', () => {
  const root = fixture();
  const change = { objectives: [{ id: 'hello', add: ['人(ひと)'], remove: ['一'] }, { id: 'greet', add: ['$&'], remove: [] }] };
  assert.deepEqual(updateBeginnerLayer(root, change), { ok: true });
  assert.equal(layerOf(root), LAYER.replace('"水", "一"', '"水", "人(ひと)"').replace('"add": []', () => '"add": ["$&"]'));
});

test('a wrong change writes nothing', () => {
  const root = fixture();
  const one = (o: unknown) => ({ objectives: [o] });
  for (const [body, message] of [
    [null, /objectives/],
    [{ objectives: 'hello' }, /objectives/],
    [one(null), /id/],
    [one({ id: 'nobody', add: [], remove: [] }), /nobody/],
    [one({ id: 'hello', add: [5], remove: [] }), /add/],
    [one({ id: 'hello', add: [' '], remove: [] }), /add/],
    [one({ id: 'hello', add: ['人(ひと'], remove: [] }), /人\(ひと/],
    [one({ id: 'hello', add: ['a", "b]'], remove: [] }), /a", "b\]/],
    [one({ id: 'hello', add: ['水'], remove: [] }), /水/],
    [one({ id: 'hello', add: [], remove: ['犬'] }), /犬/],
  ] as const) {
    const result = updateBeginnerLayer(root, body);
    assert.ok(!result.ok, JSON.stringify(body));
    assert.match(result.errors.join(' '), message);
  }
  assert.equal(layerOf(root), LAYER);
});

test('the routes: filter by mark and source, read the report, change the layer', async () => {
  const root = fixture();
  reload(root);
  const app = express();
  app.use('/api', express.json(), createCurriculumRouter(root, root));
  const server = app.listen(0);
  try {
    const base = `http://127.0.0.1:${(server.address() as AddressInfo).port}/api`;
    const slugs = async (qs: string) =>
      ((await (await fetch(`${base}/items?type=vocabulary&${qs}`)).json()) as { items: { slug: string }[] }).items.map((i) => i.slug);
    assert.deepEqual(await slugs('mark=new'), ['v-atarashii']);
    assert.deepEqual(await slugs('mark=none'), ['hai']);
    assert.deepEqual(await slugs('source=soft+pin'), ['mizu']);
    assert.deepEqual(await slugs('source=beginner'), ['hai']);

    assert.equal((await fetch(`${base}/curriculum/word-list`)).status, 200);
    const put = (body: unknown) =>
      fetch(`${base}/curriculum/word-list/beginner-layer`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(body),
      });
    assert.equal((await put({ objectives: [{ id: 'hello', add: [5], remove: [] }] })).status, 400);
    assert.equal((await put({ objectives: [{ id: 'hello', add: ['犬'], remove: [] }] })).status, 200);
    assert.match(layerOf(root), /"水", "一", "犬"/);
  } finally {
    server.close();
  }
});
