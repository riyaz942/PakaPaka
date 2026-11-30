export const CLEAR_PROGRESS_PHRASE = 'clear my progress';

/** Trim, ignore case, and treat a non-breaking space as a normal space (mobile keyboards add them). */
export function matchesClearPhrase(input: string): boolean {
  return input.replace(/ /g, ' ').trim().toLowerCase() === CLEAR_PROGRESS_PHRASE;
}
