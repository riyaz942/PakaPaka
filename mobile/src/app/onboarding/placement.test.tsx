import { fireEvent, render, screen, waitFor, within } from '@testing-library/react-native';
import { openDatabaseAsync } from 'expo-sqlite';
import React from 'react';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import {
  __mockResetSqlite,
  __mockSetItems,
  __mockSetLevelJlptEquivalence,
} from '../../../__mocks__/expo-sqlite';

import { migration001Initial } from '@/data/migrations/001_initial';
import { migration002ItemStudyStatus } from '@/data/migrations/002_item_study_status';
import { runMigrations } from '@/data/migrations/migrationRunner';
import { listStudyStatusesForItems } from '@/data/user/itemStudyStatusRepository';
import { getActiveLevel, getCompletedLevels } from '@/data/user/preferencesRepository';
import { DatabaseContext, type DatabaseContextValue } from '@/providers/DatabaseContext';

import PlacementScreen from './placement';

const mockReplace = jest.fn();
const mockPush = jest.fn();

jest.mock('expo-router', () => ({
  router: {
    replace: (...args: unknown[]) => mockReplace(...args),
    push: (...args: unknown[]) => mockPush(...args),
  },
}));

function item(itemType: string, id: number, form: string, sortOrder: number, level: number) {
  return {
    id,
    item_type: itemType,
    level,
    slug: `slug-${id}`,
    primary_form: form,
    meaning: `meaning-${id}`,
    mnemonic_text: null,
    visual_mnemonic_url: null,
    sort_order: sortOrder,
  };
}

const kanji = (id: number, form: string, sortOrder: number, level = 12) =>
  item('kanji', id, form, sortOrder, level);
const grammar = (id: number, form: string, sortOrder: number, level = 12) =>
  item('grammar', id, form, sortOrder, level);
const vocabulary = (id: number, form: string, sortOrder: number, level = 12) =>
  item('vocabulary', id, form, sortOrder, level);
const radical = (id: number, form: string, sortOrder: number, level = 1) =>
  item('radical', id, form, sortOrder, level);

/**
 * Items at level 1 and level 30, so the default range (1-10) has something to test and the ladder
 * has three ranges (1-10, 11-20, 21-30).
 */
const TOP = kanji(9000, '頂', 1, 30);
const BOTTOM = radical(9001, '丶', 1);

function renderPlacementScreen(
  curriculumDb: Awaited<ReturnType<typeof openDatabaseAsync>>,
  userDb: Awaited<ReturnType<typeof openDatabaseAsync>>,
) {
  const contextValue: DatabaseContextValue = {
    curriculumDb,
    userDb,
    isReady: true,
    error: null,
  };

  return render(
    <SafeAreaProvider
      initialMetrics={{
        frame: { x: 0, y: 0, width: 390, height: 844 },
        insets: { top: 0, left: 0, right: 0, bottom: 0 },
      }}>
      <DatabaseContext.Provider value={contextValue}>
        <PlacementScreen />
      </DatabaseContext.Provider>
    </SafeAreaProvider>,
  );
}

async function waitForRangeStep() {
  await waitFor(() => {
    expect(screen.getByTestId('placement-range')).toBeTruthy();
  });
}

/** Picks the tested ranges by their first level (1, 11, 21 ...), then starts the self-check. */
async function startCheck(fromLevel = 11, toLevel = fromLevel) {
  await waitForRangeStep();
  fireEvent.press(
    within(screen.getByTestId('placement-range-from')).getByTestId(`level-option-${fromLevel}`),
  );
  fireEvent.press(
    within(screen.getByTestId('placement-range-to')).getByTestId(`level-option-${toLevel}`),
  );
  fireEvent.press(screen.getByTestId('onboarding-primary-action'));
  await waitFor(() => {
    expect(screen.getByTestId('placement-screen')).toBeTruthy();
  });
}

function pressAnswers(known: number, unknown: number) {
  for (let i = 0; i < known; i++) fireEvent.press(screen.getByTestId('placement-answer-known'));
  for (let i = 0; i < unknown; i++) fireEvent.press(screen.getByTestId('placement-answer-unknown'));
}

async function waitForSummary() {
  await waitFor(() => {
    expect(screen.getByTestId('placement-summary')).toBeTruthy();
  });
}

describe('PlacementScreen', () => {
  beforeEach(() => {
    __mockResetSqlite();
    mockReplace.mockClear();
    mockPush.mockClear();
  });

  async function createDatabases() {
    const userDb = await openDatabaseAsync('user.db');
    const curriculumDb = await openDatabaseAsync('curriculum.db.test');

    const migrationResult = runMigrations(userDb, [
      migration001Initial,
      migration002ItemStudyStatus,
    ]);
    expect(migrationResult.ok).toBe(true);

    __mockSetLevelJlptEquivalence('curriculum.db.test', [
      { jlpt: 'N5', first_level: 1, last_level: 16 },
      { jlpt: 'N4', first_level: 17, last_level: 22 },
    ]);
    __mockSetItems('curriculum.db.test', [
      kanji(11, '会', 1),
      kanji(12, '同', 2),
      kanji(13, '事', 3),
      kanji(14, '自', 4),
      radical(1, '一', 1),
      radical(2, '口', 2),
      TOP,
      BOTTOM,
    ]);

    return { userDb, curriculumDb };
  }

  it('walks the self-check and applies the placement on confirm', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11);
    // 4 kanji of levels 11-20 sampled → know, know, not yet, not yet.
    pressAnswers(2, 2);
    await waitForSummary();

    // A wide range puts steppers past the fold; unreachable ones cannot be adjusted.
    expect(screen.getByTestId('placement-summary-scroll')).toBeTruthy();

    fireEvent.press(screen.getByRole('button', { name: 'Sounds right' }));

    // Ratio 0.5 → first two kanji known; the level 1 radicals below the range marked known.
    const statuses = listStudyStatusesForItems(userDb, ['11', '12', '13', '14', '1', '2']);
    expect(statuses.get('11')).toBe('known');
    expect(statuses.get('12')).toBe('known');
    expect(statuses.get('13')).toBeUndefined();
    expect(statuses.get('14')).toBeUndefined();
    expect(statuses.get('1')).toBe('known');
    expect(statuses.get('2')).toBe('known');
    expect(getActiveLevel(userDb)).toBe(11);

    expect(mockPush).toHaveBeenCalledWith('/onboarding/complete');
  });

  it('passing range 1-10 suggests level 11 and completes levels 1-10', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    __mockSetItems('curriculum.db.test', [
      // One kanji per level 1-10, two at level 12.
      ...Array.from({ length: 10 }, (_, i) => kanji(100 + i, `k${i}`, i + 1, i + 1)),
      kanji(201, '会', 1),
      kanji(202, '同', 2),
      TOP,
    ]);
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(1, 11);
    // Range 1-10: its 10 kanji, all known. Range 11-20: its 2 kanji, both not yet.
    pressAnswers(10, 2);
    await waitForSummary();

    expect(screen.getByTestId('placement-start-level')).toHaveTextContent(
      'Start at Level 11 · N5 range',
    );

    fireEvent.press(screen.getByRole('button', { name: 'Sounds right' }));

    expect(getCompletedLevels(userDb)).toEqual([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]);
    expect(getActiveLevel(userDb)).toBe(11);
    const statuses = listStudyStatusesForItems(userDb, ['100', '109', '201', '202']);
    expect(statuses.get('100')).toBe('known');
    expect(statuses.get('109')).toBe('known');
    expect(statuses.get('201')).toBeUndefined();
    expect(statuses.get('202')).toBeUndefined();
  });

  it('keeps the start at the lowest tested range when that range is not passed', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    __mockSetItems('curriculum.db.test', [
      ...Array.from({ length: 10 }, (_, i) => kanji(100 + i, `k${i}`, i + 1, i + 1)),
      TOP,
    ]);
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(1);
    // 8 of 10 is below the 90% pass mark.
    pressAnswers(8, 2);
    await waitForSummary();

    expect(screen.getByTestId('placement-start-level')).toHaveTextContent(
      'Start at Level 1 · N5 range',
    );
    fireEvent.press(screen.getByRole('button', { name: 'Sounds right' }));

    expect(getCompletedLevels(userDb)).toEqual([]);
    expect(getActiveLevel(userDb)).toBe(1);
  });

  it('skip check still marks the levels below the range known without marking range items', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11);
    fireEvent.press(screen.getByTestId('onboarding-primary-action'));

    const statuses = listStudyStatusesForItems(userDb, ['11', '12', '1', '2']);
    expect(statuses.get('11')).toBeUndefined();
    expect(statuses.get('1')).toBe('known');
    expect(statuses.get('2')).toBe('known');
    expect(getActiveLevel(userDb)).toBe(11);

    expect(mockPush).toHaveBeenCalledWith('/onboarding/complete');
  });

  it('start from scratch on the summary marks nothing inside the range', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11);
    pressAnswers(4, 0);
    await waitForSummary();

    fireEvent.press(screen.getByRole('button', { name: 'Start from scratch instead' }));

    const statuses = listStudyStatusesForItems(userDb, ['11', '12', '13', '14', '1', '2']);
    expect(statuses.get('11')).toBeUndefined();
    expect(statuses.get('14')).toBeUndefined();
    expect(statuses.get('1')).toBe('known');
    expect(statuses.get('2')).toBe('known');
    expect(getActiveLevel(userDb)).toBe(11);
  });

  it('defaults both range endpoints to levels 1-10', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    renderPlacementScreen(curriculumDb, userDb);
    await waitForRangeStep();

    const from = within(screen.getByTestId('placement-range-from'));
    const to = within(screen.getByTestId('placement-range-to'));
    expect(from.getByTestId('level-option-1').props.accessibilityState.selected).toBe(true);
    expect(to.getByTestId('level-option-1').props.accessibilityState.selected).toBe(true);
    expect(from.getByText('Levels 1–10')).toBeTruthy();
    expect(from.getByText('Levels 21–30')).toBeTruthy();
    expect(from.queryByTestId('level-option-31')).toBeNull();
  });

  it('disables "test up to" ranges below "test from" rather than snapping back', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    renderPlacementScreen(curriculumDb, userDb);
    await waitForRangeStep();

    fireEvent.press(
      within(screen.getByTestId('placement-range-from')).getByTestId('level-option-11'),
    );

    const to = within(screen.getByTestId('placement-range-to'));
    // 1-10 sits below the 11-20 start — visibly unavailable, not a silent no-op.
    expect(to.getByTestId('level-option-1').props.accessibilityState.disabled).toBe(true);
    fireEvent.press(to.getByTestId('level-option-1'));

    expect(to.getByTestId('level-option-11').props.accessibilityState.selected).toBe(true);
    expect(to.getByTestId('level-option-1').props.accessibilityState.selected).toBe(false);
  });

  it('scores each item type independently inside one range', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    // One range, two types: 6 kanji all known, 6 grammar all unknown. A single
    // blended ratio would mark half of each — the bug AC #3 exists to fix.
    __mockSetItems('curriculum.db.test', [
      ...Array.from({ length: 6 }, (_, i) => kanji(100 + i, `k${i}`, i + 1)),
      ...Array.from({ length: 6 }, (_, i) => grammar(200 + i, `g${i}`, i + 1)),
      TOP,
      BOTTOM,
    ]);
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11);
    // 12 cards per range, two types → 6 kanji then 6 grammar.
    pressAnswers(6, 6);
    await waitForSummary();

    // The divergence is shown, not just applied: one stepper per item type, at
    // the granularity the cutoffs are actually computed at.
    expect(screen.getByTestId('placement-known-count-11-kanji-value')).toHaveTextContent('6');
    expect(screen.getByTestId('placement-known-count-11-grammar-value')).toHaveTextContent('0');

    fireEvent.press(screen.getByRole('button', { name: 'Sounds right' }));

    const statuses = listStudyStatusesForItems(userDb, [
      '100',
      '101',
      '102',
      '103',
      '104',
      '105',
      '200',
      '201',
      '202',
      '203',
      '204',
      '205',
    ]);
    // Every kanji known, no grammar at all.
    for (let i = 0; i < 6; i++) {
      expect(statuses.get(String(100 + i))).toBe('known');
      expect(statuses.get(String(200 + i))).toBeUndefined();
    }
  });

  it('adjusts one item type without touching another in the same range', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    // 6 kanji and 6 grammar: kanji all known, grammar 5 of 6 → below 90%, so the
    // range is not passed and both cells keep their steppers.
    __mockSetItems('curriculum.db.test', [
      ...Array.from({ length: 6 }, (_, i) => kanji(100 + i, `k${i}`, i + 1)),
      ...Array.from({ length: 6 }, (_, i) => grammar(200 + i, `g${i}`, i + 1)),
      TOP,
      BOTTOM,
    ]);
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11);
    pressAnswers(10, 2);
    await waitForSummary();

    const decrement = screen.getByTestId('placement-known-count-11-grammar-decrement');
    for (let i = 0; i < 20 && !decrement.props.accessibilityState.disabled; i++) {
      fireEvent.press(decrement);
    }

    expect(screen.getByTestId('placement-known-count-11-grammar-value')).toHaveTextContent('0');
    // Untouched — a per-range stepper could not express this.
    expect(screen.getByTestId('placement-known-count-11-kanji-value')).toHaveTextContent('6');

    fireEvent.press(screen.getByRole('button', { name: 'Sounds right' }));

    const statuses = listStudyStatusesForItems(userDb, ['100', '105', '200', '205']);
    expect(statuses.get('100')).toBe('known');
    expect(statuses.get('105')).toBe('known');
    expect(statuses.get('200')).toBeUndefined();
    expect(statuses.get('205')).toBeUndefined();
  });

  it('lets the summary stepper reach zero even when the step does not divide evenly', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    // 60 kanji, 7 ruled out → 53 adjustable, so step = round(53 / 20) = 3. With
    // a fixed-step decrement that leaves both 0 and 53 permanently unreachable.
    __mockSetItems('curriculum.db.test', [
      ...Array.from({ length: 60 }, (_, i) => kanji(300 + i, `k${i}`, i + 1)),
      TOP,
      BOTTOM,
    ]);
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11);
    pressAnswers(5, 7);
    await waitForSummary();

    const decrement = screen.getByTestId('placement-known-count-11-kanji-decrement');
    for (let i = 0; i < 40 && !decrement.props.accessibilityState.disabled; i++) {
      fireEvent.press(decrement);
    }
    expect(screen.getByTestId('placement-known-count-11-kanji-value')).toHaveTextContent('0');

    const increment = screen.getByTestId('placement-known-count-11-kanji-increment');
    for (let i = 0; i < 40 && !increment.props.accessibilityState.disabled; i++) {
      fireEvent.press(increment);
    }
    // 60 items − 7 answered "not yet" = 53 reachable, and the ceiling is reached.
    expect(screen.getByTestId('placement-known-count-11-kanji-value')).toHaveTextContent('53');
    expect(screen.getByText(/53 of 53 marked as known/)).toBeTruthy();
  });

  it('samples every range of a widened test and scores each one separately', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    __mockSetItems('curriculum.db.test', [
      radical(1, '一', 1),
      radical(2, '口', 2),
      kanji(11, '会', 1),
      kanji(12, '同', 2),
      kanji(21, '政', 1, 25),
      kanji(22, '議', 2, 25),
      vocabulary(31, '会社', 1),
      vocabulary(32, '政治', 1, 25),
      grammar(41, 'から', 1),
      grammar(42, 'ので', 1, 25),
      TOP,
      BOTTOM,
    ]);
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11, 21);
    // 11-20 first (2 kanji + 1 vocabulary + 1 grammar, all known), then 21-30
    // (the same four plus the top kanji, all unknown).
    pressAnswers(4, 5);
    await waitForSummary();

    // 11-20 is passed, so it has no stepper: all of it is marked known.
    expect(screen.queryByTestId('placement-known-count-11-kanji-value')).toBeNull();
    expect(screen.getByTestId('placement-known-count-21-kanji-value')).toHaveTextContent('0');
    expect(screen.getByTestId('placement-start-level')).toHaveTextContent(
      'Start at Level 21 · N4 range',
    );

    fireEvent.press(screen.getByRole('button', { name: 'Sounds right' }));

    const statuses = listStudyStatusesForItems(userDb, ['1', '11', '12', '21', '22']);
    expect(statuses.get('1')).toBe('known');
    expect(statuses.get('11')).toBe('known');
    expect(statuses.get('12')).toBe('known');
    expect(statuses.get('21')).toBeUndefined();
    expect(statuses.get('22')).toBeUndefined();
    expect(getActiveLevel(userDb)).toBe(21);
  });

  it('applies a hand-adjusted known count for a range', async () => {
    const { userDb, curriculumDb } = await createDatabases();
    renderPlacementScreen(curriculumDb, userDb);

    await startCheck(11);
    pressAnswers(2, 2);
    await waitForSummary();

    // Computed 2, and 2 answered "not yet" are ruled out → 2 adjustable. Nudge
    // down to 1; the caption follows the value and the reachable denominator.
    fireEvent.press(screen.getByTestId('placement-known-count-11-kanji-decrement'));
    expect(screen.getByTestId('placement-known-count-11-kanji-value')).toHaveTextContent('1');
    expect(screen.getByText(/1 of 2 marked as known/)).toBeTruthy();

    fireEvent.press(screen.getByRole('button', { name: 'Sounds right' }));

    const statuses = listStudyStatusesForItems(userDb, ['11', '12']);
    expect(statuses.get('11')).toBe('known');
    expect(statuses.get('12')).toBeUndefined();
  });
});
