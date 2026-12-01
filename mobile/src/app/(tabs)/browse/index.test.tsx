import { act, fireEvent, render, screen, waitFor } from '@testing-library/react-native';
import React from 'react';
import { SafeAreaProvider } from 'react-native-safe-area-context';

import {
  countBrowse,
  listBrowsePage,
  listPassageUnlockStates,
  type BrowseRowModel,
} from '@/data/curriculum/browseRepository';

import BrowseScreen from './index';

jest.mock('@/data/hooks/useReducedMotion', () => ({
  useReducedMotion: () => ({ reducedMotion: true }),
}));

jest.mock('@/data/user/preferencesRepository', () => ({
  ...jest.requireActual('@/data/user/preferencesRepository'),
  getSeenUnlockedPassageIds: jest.fn(() => null),
  setSeenUnlockedPassageIds: jest.fn(),
}));

const mockPush = jest.fn();
const mockSetParams = jest.fn();
const mockUseLocalSearchParams = jest.fn(() => ({}) as Record<string, string | string[]>);

jest.mock('expo-router', () => ({
  router: {
    push: (...args: unknown[]) => mockPush(...args),
    setParams: (...args: unknown[]) => mockSetParams(...args),
  },
  useLocalSearchParams: () => mockUseLocalSearchParams(),
  // eslint-disable-next-line @typescript-eslint/no-require-imports -- jest.mock factories cannot reference out-of-scope imports
  useFocusEffect: (callback: () => void) => require('react').useEffect(callback, [callback]),
}));

// Signed out: sync stays idle, so the screen never reloads for a merge.
jest.mock('@/providers/SyncProvider', () => ({
  useSync: () => ({
    phase: 'idle',
    lastSyncedAt: null,
    error: null,
    conflicts: null,
    appliedVersion: 0,
  }),
}));

jest.mock('@/data/hooks/useDatabase', () => {
  const handles = { curriculumDb: {}, userDb: {}, isReady: true, error: null };
  return { useDatabase: () => handles };
});

/** In-memory stand-in for the `card_seen` table (Epic 7). */
const mockSeenGuidanceCards = new Set<string>();

jest.mock('@/data/user/cardSeenRepository', () => ({
  isCardSeen: (_userDb: unknown, cardId: string) => mockSeenGuidanceCards.has(cardId),
  markCardSeen: (_userDb: unknown, cardId: string) => {
    mockSeenGuidanceCards.add(cardId);
  },
}));

jest.mock('@/data/curriculum/levelRepository', () => ({
  getMaxLevel: () => 60,
  getJlptEquivalence: () => [
    { jlpt: 'N5', firstLevel: 1, lastLevel: 16 },
    { jlpt: 'N4', firstLevel: 17, lastLevel: 22 },
  ],
}));

jest.mock('@/data/curriculum/browseRepository', () => ({
  listBrowsePage: jest.fn(),
  countBrowse: jest.fn(),
  listPassageUnlockStates: jest.fn(),
}));

const mockListBrowsePage = listBrowsePage as jest.MockedFunction<typeof listBrowsePage>;
const mockCountBrowse = countBrowse as jest.MockedFunction<typeof countBrowse>;
const mockListPassageUnlockStates = listPassageUnlockStates as jest.MockedFunction<
  typeof listPassageUnlockStates
>;

const KANJI_ROW: BrowseRowModel = {
  kind: 'item',
  id: '1',
  level: 1,
  sortOrder: 1,
  itemType: 'kanji',
  primaryForm: '水',
  meaning: 'water',
  reading: 'みず',
  studyStatus: 'not_started',
  srsStage: null,
  hasMnemonic: true,
};

const LOCKED_PASSAGE_ROW: BrowseRowModel = {
  kind: 'passage',
  id: '9',
  level: 1,
  sortOrder: 2,
  title: '市場で',
  summaryJa: null,
  summaryEn: 'A short trip to the market.',
  locked: true,
  itemsRemainingToUnlock: 3,
};

function renderBrowse() {
  return render(
    <SafeAreaProvider
      initialMetrics={{
        frame: { x: 0, y: 0, width: 390, height: 844 },
        insets: { top: 0, left: 0, right: 0, bottom: 0 },
      }}>
      <BrowseScreen />
    </SafeAreaProvider>,
  );
}

/**
 * Runs the pending timers inside act(): the drawer's debounced count and the
 * deferred list change after Apply / Clear. While a count runs, the drawer's
 * chips and Apply are disabled, so tests run it before the next tap.
 */
async function runPendingTimers() {
  await act(async () => {
    jest.runOnlyPendingTimers();
  });
}

/** Opens a facet drawer once the count started on mount has landed. */
async function openFilterDrawer(facet: string) {
  await runPendingTimers();
  fireEvent.press(screen.getByTestId(`browse-filter-pill-${facet}`));
}

// Fake timers, run explicitly inside act(): timer-driven updates outside act()
// print a warning per update, which made these tests slow enough to time out
// in a loaded full-suite run.
beforeEach(() => {
  jest.useFakeTimers();
  jest.clearAllMocks();
  mockSeenGuidanceCards.clear();
  mockUseLocalSearchParams.mockReturnValue({});
  mockListPassageUnlockStates.mockReturnValue(new Map());
  mockListBrowsePage.mockReturnValue([KANJI_ROW, LOCKED_PASSAGE_ROW]);
  mockCountBrowse.mockReturnValue(2);
});

afterEach(() => {
  jest.useRealTimers();
});

describe('BrowseScreen', () => {
  it('renders items and passages together in one flat list', async () => {
    renderBrowse();

    await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());
    expect(screen.getByTestId('browse-item-1')).toBeTruthy();
    expect(screen.getByTestId('browse-passage-9')).toBeTruthy();
  });

  it('shows a passage row with its English summary and a destination-framed lock chip', async () => {
    renderBrowse();

    await waitFor(() => expect(screen.getByTestId('browse-passage-9')).toBeTruthy());
    expect(screen.getByText('A short trip to the market.')).toBeTruthy();
    expect(screen.getByTestId('browse-passage-9-lock')).toHaveTextContent('3 to go');
  });

  it('captions an item row with its type and reading, and colours its edge by type', async () => {
    renderBrowse();

    await waitFor(() => expect(screen.getByTestId('browse-item-1')).toBeTruthy());
    expect(screen.getByText('water')).toBeTruthy();
    expect(screen.getByText('Kanji · みず')).toBeTruthy();
    expect(screen.getByTestId('browse-item-1-edge').props.className).toContain(
      'bg-content-kanji',
    );
    // The caption already names the type, so the row carries no type badge.
    expect(screen.queryByText('KANJI')).toBeNull();
  });

  it('marks a skeleton item as having no mnemonic, and says nothing on an authored one', async () => {
    // Plan v2 Phase D: 8,500 derived words and 1,778 derived kanji ship with a
    // reading and a meaning and no story. The row says so rather than letting
    // the learner find out by tapping.
    mockListBrowsePage.mockReturnValue([KANJI_ROW, { ...KANJI_ROW, id: '2', hasMnemonic: false }]);
    mockCountBrowse.mockReturnValue(2);
    renderBrowse();

    await waitFor(() => expect(screen.getByTestId('browse-item-2')).toBeTruthy());
    expect(screen.getByTestId('browse-item-2-no-mnemonic')).toHaveTextContent('No mnemonic');
    expect(screen.queryByTestId('browse-item-1-no-mnemonic')).toBeNull();
  });

  it('never renders a dependency lock or "learn first" affordance on item rows (BUG7)', async () => {
    renderBrowse();

    await waitFor(() => expect(screen.getByTestId('browse-item-1')).toBeTruthy());

    const row = screen.getByTestId('browse-item-1');
    expect(screen.queryByText(/learn first/i)).toBeNull();
    expect(screen.queryByTestId('browse-item-1-dependencies')).toBeNull();
    // The old Learn level screen dimmed prerequisite-locked rows to 50% and made
    // them inert. Browse rows are always fully legible and always tappable.
    expect(row).toBeEnabled();
    expect(row.props.className ?? '').not.toContain('opacity-50');

    fireEvent.press(row);
    expect(mockPush).toHaveBeenCalledWith('/browse/item/1');
  });

  it('opens item and passage details under the browse stack', async () => {
    renderBrowse();
    await waitFor(() => expect(screen.getByTestId('browse-item-1')).toBeTruthy());

    fireEvent.press(screen.getByTestId('browse-item-1'));
    expect(mockPush).toHaveBeenCalledWith('/browse/item/1');

    fireEvent.press(screen.getByTestId('browse-passage-9'));
    expect(mockPush).toHaveBeenCalledWith('/browse/passage/9');
  });

  it('exposes all five facets as pills', async () => {
    renderBrowse();
    await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

    for (const facet of ['levels', 'types', 'performance', 'srsStages', 'lock']) {
      expect(screen.getByTestId(`browse-filter-pill-${facet}`)).toBeTruthy();
    }
  });

  describe('filter drawer', () => {
    it('shows a live Apply count and applies the draft selection', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

      await openFilterDrawer('levels');
      fireEvent.press(screen.getByTestId('browse-filter-option-levels-1-10'));

      mockCountBrowse.mockReturnValue(12);
      await waitFor(() =>
        expect(screen.getByTestId('browse-filter-apply-levels')).toHaveTextContent('Apply (12)'),
      );

      fireEvent.press(screen.getByTestId('browse-filter-apply-levels'));

      await waitFor(() => {
        const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
        expect(queryInput?.filters.levels).toEqual(['1-10']);
      });
    });

    it('shows a loader on Apply and disables the drawer while the count runs', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

      await openFilterDrawer('levels');
      fireEvent.press(screen.getByTestId('browse-filter-option-levels-1-10'));

      expect(screen.getByTestId('browse-filter-counting-levels')).toBeTruthy();
      expect(screen.getByTestId('browse-filter-apply-levels')).toBeDisabled();
      expect(screen.getByTestId('browse-filter-option-levels-11-20')).toBeDisabled();
      expect(screen.getByTestId('browse-filter-clear-levels')).toBeDisabled();

      await runPendingTimers();
      expect(screen.queryByTestId('browse-filter-counting-levels')).toBeNull();
      expect(screen.getByTestId('browse-filter-apply-levels')).toBeEnabled();
      expect(screen.getByTestId('browse-filter-option-levels-11-20')).toBeEnabled();
    });

    it('shows the results loader and disables search and filters while an applied filter loads', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

      await openFilterDrawer('levels');
      fireEvent.press(screen.getByTestId('browse-filter-option-levels-1-10'));
      mockCountBrowse.mockReturnValue(12);
      await waitFor(() =>
        expect(screen.getByTestId('browse-filter-apply-levels')).toHaveTextContent('Apply (12)'),
      );
      fireEvent.press(screen.getByTestId('browse-filter-apply-levels'));

      expect(screen.getByLabelText('Loading results')).toBeTruthy();
      expect(screen.getByTestId('browse-search')).toHaveProp('editable', false);
      expect(screen.getByTestId('browse-filter-pill-types')).toBeDisabled();

      await act(async () => {
        jest.runOnlyPendingTimers();
      });

      expect(screen.queryByLabelText('Loading results')).toBeNull();
      expect(screen.getByTestId('browse-search')).toHaveProp('editable', true);
      expect(screen.getByTestId('browse-filter-pill-types')).toBeEnabled();
      expect(mockListBrowsePage.mock.calls.at(-1)?.[1].filters.levels).toEqual(['1-10']);
    });

    it('disables Apply when the draft selection matches nothing', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

      await openFilterDrawer('levels');
      mockCountBrowse.mockReturnValue(0);
      fireEvent.press(screen.getByTestId('browse-filter-option-levels-51-60'));

      await waitFor(() =>
        expect(screen.getByTestId('browse-filter-apply-levels')).toHaveTextContent('Apply (0)'),
      );
      expect(screen.getByTestId('browse-filter-apply-levels')).toBeDisabled();
    });
  });

  it('summarizes an applied facet on its pill and can clear just that facet', async () => {
    renderBrowse();
    await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

    await openFilterDrawer('types');
    fireEvent.press(screen.getByTestId('browse-filter-option-types-vocabulary'));
    // Each tap starts a recount, and the chips are disabled until it lands.
    await runPendingTimers();
    fireEvent.press(screen.getByTestId('browse-filter-option-types-grammar'));
    mockCountBrowse.mockReturnValue(5);

    await waitFor(() =>
      expect(screen.getByTestId('browse-filter-apply-types')).toHaveTextContent('Apply (5)'),
    );
    fireEvent.press(screen.getByTestId('browse-filter-apply-types'));

    await waitFor(() =>
      expect(screen.getByTestId('browse-filter-pill-types')).toHaveTextContent(
        'Vocab + Grammar',
      ),
    );

    await waitFor(() =>
      expect(screen.getByTestId('browse-filter-pill-types-clear')).toBeEnabled(),
    );
    fireEvent.press(screen.getByTestId('browse-filter-pill-types-clear'));
    await waitFor(() =>
      expect(screen.getByTestId('browse-filter-pill-types')).toHaveTextContent('Type'),
    );
  });

  describe('empty state', () => {
    it('offers "No matches" with a clear-filters action once something is filtering', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

      mockListBrowsePage.mockReturnValue([]);
      mockCountBrowse.mockReturnValue(0);
      fireEvent.changeText(screen.getByTestId('browse-search'), 'zzzz');
      fireEvent.press(screen.getByTestId('browse-search-submit'));

      await waitFor(() => expect(screen.getByTestId('browse-empty')).toBeTruthy());
      expect(screen.getByText('No matches')).toBeTruthy();

      mockListBrowsePage.mockReturnValue([KANJI_ROW]);
      mockCountBrowse.mockReturnValue(1);
      fireEvent.press(screen.getByTestId('browse-empty-clear'));

      await waitFor(() => expect(screen.getByTestId('browse-search')).toHaveProp('value', ''));
    });
  });

  describe('search', () => {
    it('keeps the raw typed text in the field rather than converting it to kana', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

      fireEvent.changeText(screen.getByTestId('browse-search'), 'mizu');

      expect(screen.getByTestId('browse-search')).toHaveProp('value', 'mizu');
    });

    it('does not query on every keystroke — only once Search is submitted', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());
      mockListBrowsePage.mockClear();

      fireEvent.changeText(screen.getByTestId('browse-search'), 'mizu');
      expect(mockListBrowsePage).not.toHaveBeenCalled();

      fireEvent.press(screen.getByTestId('browse-search-submit'));

      await waitFor(() => {
        const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
        expect(queryInput?.search?.raw).toBe('mizu');
        expect(queryInput?.search?.kana).toContain('みず');
      });
    });

    it('also runs the search on the keyboard submit key', async () => {
      renderBrowse();
      await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());
      mockListBrowsePage.mockClear();

      fireEvent.changeText(screen.getByTestId('browse-search'), 'mizu');
      fireEvent(screen.getByTestId('browse-search'), 'submitEditing');

      await waitFor(() => {
        const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
        expect(queryInput?.search?.raw).toBe('mizu');
      });
    });

    it('shows the results loader once a search is submitted, and clears it once results land', async () => {
      jest.useFakeTimers();
      try {
        renderBrowse();
        await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

        fireEvent.changeText(screen.getByTestId('browse-search'), 'mizu');
        fireEvent.press(screen.getByTestId('browse-search-submit'));

        // The commit is deferred a tick so this frame — right after submit,
        // before the query runs — actually paints the loader.
        expect(screen.getByLabelText('Loading results')).toBeTruthy();

        await act(async () => {
          jest.runOnlyPendingTimers();
        });

        expect(screen.queryByLabelText('Loading results')).toBeNull();
      } finally {
        jest.useRealTimers();
      }
    });
  });

  it('seeds the range of a level when arriving from a /learn/[level] redirect', async () => {
    mockUseLocalSearchParams.mockReturnValue({ level: '12' });
    renderBrowse();

    await waitFor(() => {
      const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
      expect(queryInput?.filters.levels).toEqual(['11-20']);
    });
    expect(mockSetParams).toHaveBeenCalledWith({
      level: undefined,
      type: undefined,
      stage: undefined,
    });
  });

  it('seeds type alongside level from the learn redirect query string', async () => {
    mockUseLocalSearchParams.mockReturnValue({ level: '3', type: 'vocabulary' });
    renderBrowse();

    await waitFor(() => {
      const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
      expect(queryInput?.filters.levels).toEqual(['1-10']);
      expect(queryInput?.filters.types).toEqual(['vocabulary']);
    });
  });

  it('seeds a stage from a Stats link, narrowed to items so passages do not pad it', async () => {
    mockUseLocalSearchParams.mockReturnValue({ stage: 'apprentice' });
    renderBrowse();

    await waitFor(() => {
      const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
      expect(queryInput?.filters.srsStages).toEqual(['apprentice']);
      expect(queryInput?.filters.types).toEqual(['radical', 'kanji', 'vocabulary', 'grammar']);
    });
  });

  it('ignores a stage param that is not a stage', async () => {
    mockUseLocalSearchParams.mockReturnValue({ stage: 'nope' });
    renderBrowse();

    await waitFor(() => expect(mockListBrowsePage).toHaveBeenCalled());
    const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
    expect(queryInput?.filters.srsStages).toEqual([]);
  });

  it('normalizes a repeated level param array before seeding', async () => {
    mockUseLocalSearchParams.mockReturnValue({ level: ['45', '2'] });
    renderBrowse();

    await waitFor(() => {
      const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
      expect(queryInput?.filters.levels).toEqual(['41-50']);
    });
  });

  it('seeds no level from an old JLPT link or a level outside the ladder', async () => {
    mockUseLocalSearchParams.mockReturnValue({ level: 'N4', type: 'kanji' });
    renderBrowse();

    await waitFor(() => {
      const queryInput = mockListBrowsePage.mock.calls.at(-1)?.[1];
      expect(queryInput?.filters.types).toEqual(['kanji']);
      expect(queryInput?.filters.levels).toEqual([]);
    });
  });

  it('offers the level ranges with their JLPT label as a caption', async () => {
    renderBrowse();
    await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

    await openFilterDrawer('levels');

    expect(screen.getByTestId('browse-filter-option-levels-1-10')).toHaveTextContent(
      'Levels 1–10N5 range',
    );
    expect(screen.getByTestId('browse-filter-option-levels-11-20')).toHaveTextContent(
      'Levels 11–20N4 range',
    );
    expect(screen.getByTestId('browse-filter-option-levels-21-30')).toHaveTextContent(
      'Levels 21–30Beyond N4',
    );
    expect(screen.getByTestId('browse-filter-option-levels-51-60')).toBeTruthy();
    expect(screen.getByLabelText('Levels 11–20, N4 range')).toBeTruthy();
  });

  it('offers Clear all on the filter bar when facets or search are active', async () => {
    renderBrowse();
    await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());

    await openFilterDrawer('levels');
    fireEvent.press(screen.getByTestId('browse-filter-option-levels-1-10'));
    mockCountBrowse.mockReturnValue(12);
    await waitFor(() =>
      expect(screen.getByTestId('browse-filter-apply-levels')).toHaveTextContent('Apply (12)'),
    );
    fireEvent.press(screen.getByTestId('browse-filter-apply-levels'));

    // Enabled, not just present: Clear all stays disabled until the applied
    // filter has finished loading.
    await waitFor(() => expect(screen.getByTestId('browse-clear-all')).toBeEnabled());
    fireEvent.press(screen.getByTestId('browse-clear-all'));

    await waitFor(() =>
      expect(screen.getByTestId('browse-filter-pill-levels')).toHaveTextContent('Level'),
    );
    expect(mockSetParams).toHaveBeenCalledWith({
      level: undefined,
      type: undefined,
      stage: undefined,
    });
  });

  it('shows a distinct error state when the browse query fails', async () => {
    mockListBrowsePage.mockImplementation(() => {
      throw new Error('boom');
    });
    renderBrowse();

    await waitFor(() => expect(screen.getByTestId('browse-error')).toBeTruthy());
    expect(screen.getByTestId('browse-error-retry')).toBeTruthy();
    expect(screen.queryByTestId('browse-empty')).toBeNull();
  });
});

describe('BrowseScreen — passage lock guidance (Epic 7)', () => {
  it('explains the lock the first time a locked passage is in the results', async () => {
    renderBrowse();

    await waitFor(() =>
      expect(screen.getByTestId('guidance-card-notice-passage-locks')).toBeTruthy(),
    );
    expect(screen.getByText('Locked passages are a destination')).toBeTruthy();
    expect(screen.getByText(/at least 90% of the vocabulary and grammar/)).toBeTruthy();
    expect(mockSeenGuidanceCards.has('passage-locks')).toBe(true);
  });

  it('says nothing when no locked passage is in the current result set', async () => {
    mockListBrowsePage.mockReturnValue([
      KANJI_ROW,
      { ...LOCKED_PASSAGE_ROW, locked: false, itemsRemainingToUnlock: 0 },
    ]);

    renderBrowse();

    await waitFor(() => expect(screen.getByTestId('browse-list')).toBeTruthy());
    expect(screen.queryByTestId('guidance-card-notice-passage-locks')).toBeNull();
    expect(mockSeenGuidanceCards.has('passage-locks')).toBe(false);
  });

  it('dismisses in one tap and does not come back', async () => {
    renderBrowse();

    await waitFor(() =>
      expect(screen.getByTestId('guidance-card-notice-passage-locks')).toBeTruthy(),
    );

    await act(async () => {
      fireEvent.press(screen.getByTestId('guidance-card-notice-dismiss'));
    });
    expect(screen.queryByTestId('guidance-card-notice-passage-locks')).toBeNull();
  });
});
