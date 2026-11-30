import { renderHook } from '@testing-library/react-native';

import { useReturnBack } from './useReturnBack';

const mockDismissTo = jest.fn();
const mockUseLocalSearchParams = jest.fn();

jest.mock('expo-router', () => ({
  router: { dismissTo: (href: string) => mockDismissTo(href) },
  useLocalSearchParams: () => mockUseLocalSearchParams(),
}));

describe('useReturnBack', () => {
  beforeEach(() => {
    mockDismissTo.mockClear();
    mockUseLocalSearchParams.mockReset();
  });

  it('returns undefined when the screen has no returnTo', () => {
    mockUseLocalSearchParams.mockReturnValue({ id: '5' });
    const { result } = renderHook(() => useReturnBack());
    expect(result.current).toBeUndefined();
  });

  it.each(['https://example.com', '/levels/abc', '/levels/', '/browse', '//levels/3', '/levels/3/x'])(
    'ignores a returnTo that is not a level screen: %s',
    (returnTo) => {
      mockUseLocalSearchParams.mockReturnValue({ id: '5', returnTo });
      const { result } = renderHook(() => useReturnBack());
      expect(result.current).toBeUndefined();
    },
  );

  it('goes to the level screen the learner came from', () => {
    mockUseLocalSearchParams.mockReturnValue({ id: '5', returnTo: '/levels/3' });
    const { result } = renderHook(() => useReturnBack());

    result.current?.();

    expect(mockDismissTo).toHaveBeenCalledWith('/levels/3');
  });

  it('uses the first value of an array param', () => {
    mockUseLocalSearchParams.mockReturnValue({ id: '5', returnTo: ['/levels/4', '/levels/9'] });
    const { result } = renderHook(() => useReturnBack());

    result.current?.();

    expect(mockDismissTo).toHaveBeenCalledWith('/levels/4');
  });
});
