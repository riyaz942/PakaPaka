import { computeTurnBudget } from '@/core/ai/turnBudget';

const FRESH = { studiedItems: 0, totalItems: 100 };

describe('computeTurnBudget (OA4 placeholder constants)', () => {
  it('gives a fresh level 1 beginner the smallest budget', () => {
    expect(computeTurnBudget(1, FRESH)).toBe(8);
  });

  // The budget the JLPT version gave N5 / N4 / N3 / N2 / N1 at zero completion: 8, 10, 12, 14, 16.
  it.each([
    [1, 8],
    [10, 8],
    [11, 10],
    [12, 10],
    [20, 10],
    [21, 12],
    [35, 12],
    [36, 14],
    [45, 14],
    [46, 16],
    [60, 16],
  ])('gives level %i the budget of its band (%i turns)', (level, turns) => {
    expect(computeTurnBudget(level, FRESH)).toBe(turns);
  });

  it('gives level 12 the budget the N4 learner got', () => {
    expect(computeTurnBudget(12, { studiedItems: 30, totalItems: 100 })).toBe(
      Math.round(8 + 2 + 0.3 * 6),
    );
  });

  it('grows the budget with completion at the same level', () => {
    const early = computeTurnBudget(15, { studiedItems: 10, totalItems: 100 });
    const late = computeTurnBudget(15, { studiedItems: 90, totalItems: 100 });

    expect(late).toBeGreaterThan(early);
  });

  it('treats an empty level as zero completion rather than dividing by zero', () => {
    const budget = computeTurnBudget(1, { studiedItems: 0, totalItems: 0 });

    expect(Number.isFinite(budget)).toBe(true);
    expect(budget).toBe(8);
  });

  it('gives a level outside 1-60 the nearest band', () => {
    expect(computeTurnBudget(0, FRESH)).toBe(8);
    expect(computeTurnBudget(61, FRESH)).toBe(16);
  });

  it('clamps nonsensical stats into the documented bounds', () => {
    expect(computeTurnBudget(1, { studiedItems: -50, totalItems: 100 })).toBeGreaterThanOrEqual(4);
    expect(computeTurnBudget(60, { studiedItems: 9999, totalItems: 100 })).toBeLessThanOrEqual(30);
  });

  it('is pure — same inputs, same answer', () => {
    const stats = { studiedItems: 42, totalItems: 100 };

    expect(computeTurnBudget(40, stats)).toBe(computeTurnBudget(40, stats));
  });
});
