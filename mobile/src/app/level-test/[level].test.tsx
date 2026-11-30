import { fireEvent, render, screen, waitFor } from '@testing-library/react-native';
import { openDatabaseAsync } from 'expo-sqlite';
import type { SQLiteDatabase } from 'expo-sqlite';
import React from 'react';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import {
  __mockResetSqlite,
  __mockSetPassagePracticeResults,
  __mockSetPassageQuestions,
  __mockSetReadingPassages,
} from '../../../__mocks__/expo-sqlite';

import { migration004PassagePracticeResults } from '@/data/migrations/004_passage_practice_results';
import { runMigrations } from '@/data/migrations/migrationRunner';
import { getPassagePracticeResults } from '@/data/user/passagePracticeRepository';
import { DatabaseContext } from '@/providers/DatabaseContext';

import LevelTestScreen from './[level]';

const mockReplace = jest.fn();
const mockBack = jest.fn();

jest.mock('expo-router', () => ({
  router: {
    back: () => mockBack(),
    replace: (href: string) => mockReplace(href),
    push: jest.fn(),
  },
  useLocalSearchParams: () => ({ level: '4' }),
  // eslint-disable-next-line @typescript-eslint/no-require-imports -- jest.mock factories cannot reference out-of-scope imports
  useFocusEffect: (callback: () => void) => require('react').useEffect(callback, [callback]),
}));

jest.mock('@/data/hooks/useHaptics', () => ({
  useHaptics: () => ({ play: jest.fn() }),
}));

// The gate read is the level gate's job (Task 13, tested there). Here it reads the real practice
// rows, so a passage is passed exactly when its stored answers say so.
const mockRefreshLevelProgress = jest.fn((..._args: unknown[]) => ({
  ok: true,
  value: { newlyCompleted: [4], activeLevel: 5 },
}));

const PASSAGES = [
  { passageId: '1', canTake: true, questionIds: ['11'] },
  { passageId: '2', canTake: false, questionIds: ['21'] },
  { passageId: '3', canTake: true, questionIds: ['31'] },
];

jest.mock('@/data/level/levelGate', () => {
  const actual = jest.requireActual('@/data/level/levelGate');
  const practice = jest.requireActual('@/data/user/passagePracticeRepository');
  return {
    ...actual,
    refreshLevelProgress: (...args: unknown[]) => mockRefreshLevelProgress(...args),
    getLevelTestProgress: (_curriculumDb: unknown, userDb: SQLiteDatabase) => {
      const passages = PASSAGES.map(({ passageId, canTake, questionIds }) => {
        const rows = practice.getPassagePracticeResults(userDb, passageId) as {
          questionId: string;
          isCorrect: boolean;
        }[];
        const passed = questionIds.every((id) =>
          rows.some((row) => row.questionId === id && row.isCorrect),
        );
        return { passageId, canTake, passed };
      });
      return {
        ok: true,
        value: {
          passed: passages.filter((passage) => passage.passed).length,
          needed: 2,
          kanjiGatePassed: true,
          passages,
        },
      };
    },
  };
});

async function setup(options: { passage3Passed?: boolean } = {}) {
  __mockResetSqlite();
  const curriculumDb = await openDatabaseAsync('curriculum.db.test');
  const userDb = await openDatabaseAsync('user.db');
  expect(runMigrations(userDb, [migration004PassagePracticeResults]).ok).toBe(true);

  __mockSetReadingPassages('curriculum.db.test', [
    { id: 1, level: 4, title: '学校', body: 'あの人は毎日あそこへ行きます。', sort_order: 1 },
    { id: 2, level: 4, title: '駅', body: '駅は近いです。', sort_order: 2 },
    { id: 3, level: 4, title: '朝', body: '朝ご飯を食べます。', sort_order: 3 },
  ]);
  __mockSetPassageQuestions('curriculum.db.test', [
    {
      id: 11,
      passage_id: 1,
      prompt: 'あの人は毎日どこへ行きますか？',
      accepted_answers: '["学校","がっこう"]',
      sort_order: 1,
    },
    { id: 21, passage_id: 2, prompt: '駅は遠いですか？', accepted_answers: '["近い"]', sort_order: 1 },
    { id: 31, passage_id: 3, prompt: '何を食べますか？', accepted_answers: '["朝ご飯"]', sort_order: 1 },
  ]);
  if (options.passage3Passed) {
    __mockSetPassagePracticeResults('user.db', [
      { passage_id: 3, question_id: 31, is_correct: 1, user_answer: '朝ご飯', answered_at: '2026-11-20' },
    ]);
  }

  render(
    <SafeAreaProvider
      initialMetrics={{
        frame: { x: 0, y: 0, width: 390, height: 844 },
        insets: { top: 0, left: 0, right: 0, bottom: 0 },
      }}>
      <DatabaseContext.Provider value={{ curriculumDb, userDb, isReady: true, error: null }}>
        <LevelTestScreen />
      </DatabaseContext.Provider>
    </SafeAreaProvider>,
  );
  return { curriculumDb, userDb };
}

async function openPassageOne() {
  await waitFor(() => expect(screen.getByTestId('level-test-passage-1')).toBeTruthy());
  fireEvent.press(screen.getByTestId('level-test-passage-1'));
  await waitFor(() => expect(screen.getByTestId('passage-question-input-11')).toBeTruthy());
}

function answer(text: string) {
  fireEvent.changeText(screen.getByTestId('passage-question-input-11'), text);
  fireEvent.press(screen.getByTestId('passage-question-submit-11'));
}

describe('LevelTestScreen', () => {
  beforeEach(() => {
    mockReplace.mockClear();
    mockBack.mockClear();
    mockRefreshLevelProgress.mockClear();
  });

  it('lists the level’s passages; a closed one says to learn its words first and cannot open', async () => {
    await setup();

    await waitFor(() => expect(screen.getByText('Level 4 test')).toBeTruthy());
    expect(screen.getByText('学校')).toBeTruthy();
    expect(screen.getByText('朝')).toBeTruthy();

    const closed = screen.getByTestId('level-test-passage-2');
    expect(closed.props.accessibilityState).toEqual(expect.objectContaining({ disabled: true }));
    expect(screen.getByText('Learn these words first')).toBeTruthy();
    fireEvent.press(closed);
    expect(screen.queryByTestId('passage-question-input-21')).toBeNull();
  });

  it('a wrong answer says only "Not correct. Try again." — never the answer — and stores nothing', async () => {
    const { userDb } = await setup();
    await openPassageOne();

    answer('としょかん');

    const feedback = await screen.findByTestId('passage-question-feedback-11');
    expect(feedback.props.accessibilityLabel).toBe('Not correct. Try again.');
    expect(screen.getByText('Not correct. Try again.')).toBeTruthy();
    // The accepted answers appear nowhere on screen.
    const tree = JSON.stringify(screen.toJSON());
    expect(tree).not.toContain('がっこう');
    expect(tree).not.toContain('Accepted answer');
    expect(screen.getAllByText('学校')).toHaveLength(1); // the title only
    expect(getPassagePracticeResults(userDb, '1')).toEqual([]);

    // Retries are unlimited: the field stays open.
    expect(screen.getByTestId('passage-question-input-11').props.editable).toBe(true);
    answer('びょういん');
    expect(screen.getByText('Not correct. Try again.')).toBeTruthy();
    expect(JSON.stringify(screen.toJSON())).not.toContain('がっこう');
    expect(getPassagePracticeResults(userDb, '1')).toEqual([]);
  });

  it('a tolerant correct answer is stored and the passage shows Passed and 1 of 2', async () => {
    const { userDb } = await setup();
    await openPassageOne();

    answer('学校です。');

    await waitFor(() => expect(screen.getByText('Passed')).toBeTruthy());
    expect(screen.getByText('1 of 2')).toBeTruthy();
    expect(getPassagePracticeResults(userDb, '1')).toEqual([
      expect.objectContaining({ questionId: '11', isCorrect: true, userAnswer: '学校です。' }),
    ]);
    expect(mockRefreshLevelProgress).not.toHaveBeenCalled();
    expect(mockReplace).not.toHaveBeenCalled();
  });

  it('the second passed passage refreshes the level and goes back to Home', async () => {
    const { curriculumDb, userDb } = await setup({ passage3Passed: true });
    await openPassageOne();

    answer('がっこう');

    await waitFor(() => expect(mockRefreshLevelProgress).toHaveBeenCalledWith(curriculumDb, userDb));
    expect(mockReplace).toHaveBeenCalledWith('/dashboard');
  });
});
