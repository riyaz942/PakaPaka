import { router, useLocalSearchParams, type Href } from 'expo-router';

// Only level screens set `returnTo` today. Anything else is ignored, so a crafted link
// cannot send Back to an arbitrary route.
const LEVEL_SCREEN = /^\/levels\/\d+$/;

/**
 * Back handler for a detail screen that lives in the Browse tab but can be opened from a
 * screen above the tabs (the level detail screen). `router.back()` follows the Browse tab's
 * own history and lands on the previously used tab. This returns the learner to the screen
 * they came from instead.
 *
 * Returns `undefined` when the screen was not opened with a valid `returnTo`, so
 * `ScreenHeader` keeps its normal `router.back()`.
 */
export function useReturnBack(): (() => void) | undefined {
  const { returnTo } = useLocalSearchParams<{ returnTo?: string | string[] }>();
  const target = Array.isArray(returnTo) ? returnTo[0] : returnTo;

  if (!target || !LEVEL_SCREEN.test(target)) return undefined;
  return () => router.dismissTo(target as Href);
}
