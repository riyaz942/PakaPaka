import { render, screen } from '@testing-library/react-native';

import { DailyWelcome } from './DailyWelcome';

let mockReducedMotion = false;
jest.mock('@/data/hooks/useReducedMotion', () => ({
  useReducedMotion: () => ({ reducedMotion: mockReducedMotion }),
}));

jest.mock('expo-router', () => ({
  useFocusEffect: (cb: () => void) => {
    const { useEffect } = jest.requireActual<typeof import('react')>('react');
    useEffect(cb, [cb]);
  },
}));

const mockDatabaseContext = { curriculumDb: {}, userDb: {} };
jest.mock('@/data/hooks/useDatabase', () => ({
  useDatabase: () => mockDatabaseContext,
}));

const mockPreferences = new Map<string, string>();
jest.mock('@/data/user/preferencesRepository', () => ({
  PREFERENCE_KEYS: jest.requireActual('@/data/user/preferencesRepository').PREFERENCE_KEYS,
  getPreference: (_db: unknown, key: string) => mockPreferences.get(key) ?? null,
  setPreference: (_db: unknown, key: string, value: string) => mockPreferences.set(key, value),
}));

const KEY = 'daily_welcome_shown_on';

describe('DailyWelcome', () => {
  beforeEach(() => {
    mockPreferences.clear();
    mockReducedMotion = false;
    jest.useFakeTimers({ now: new Date(2026, 11, 8, 9, 0) });
  });

  afterEach(() => jest.useRealTimers());

  it('plays on the first open of the day and records the day', () => {
    mockPreferences.set(KEY, '2026-12-07');
    render(<DailyWelcome />);

    expect(screen.getByTestId('mock-lottie-view', { includeHiddenElements: true })).toBeTruthy();
    expect(mockPreferences.get(KEY)).toBe('2026-12-08');
  });

  it('does not play again on the same day', () => {
    mockPreferences.set(KEY, '2026-12-08');
    render(<DailyWelcome />);

    expect(screen.queryByTestId('daily-welcome', { includeHiddenElements: true })).toBeNull();
  });

  it('is skipped under reduced motion without using up the day', () => {
    mockReducedMotion = true;
    render(<DailyWelcome />);

    expect(screen.queryByTestId('daily-welcome', { includeHiddenElements: true })).toBeNull();
    expect(mockPreferences.has(KEY)).toBe(false);
  });
});
