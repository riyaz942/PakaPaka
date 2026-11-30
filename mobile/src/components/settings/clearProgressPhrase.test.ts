import { matchesClearPhrase } from './clearProgressPhrase';

describe('matchesClearPhrase', () => {
  it.each([['clear my progress'], ['  CLEAR My Progress  '], ['clear my progress']])(
    'accepts %j',
    (input) => {
      expect(matchesClearPhrase(input)).toBe(true);
    },
  );

  it.each([[''], ['clear my progres'], ['clear my progress now'], ['clear  my progress']])(
    'rejects %j',
    (input) => {
      expect(matchesClearPhrase(input)).toBe(false);
    },
  );
});
