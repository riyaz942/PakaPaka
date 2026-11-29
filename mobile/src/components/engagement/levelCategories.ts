import type { LevelState } from '@/core/level/levelState';
import { ITEM_TYPE_LABELS } from '@/data/curriculum/itemRepository';
import type { LevelProgressCategory } from '@/data/hooks/useAllLevelsProgress';

export const LEVEL_CATEGORY_ORDER: LevelProgressCategory[] = [
  'radical',
  'kanji',
  'vocabulary',
  'grammar',
  'passage',
];

export const LEVEL_CATEGORY_LABELS: Record<LevelProgressCategory, string> = {
  ...ITEM_TYPE_LABELS,
  passage: 'Passages',
};

export const LEVEL_CATEGORY_DOTS: Record<LevelProgressCategory, string> = {
  radical: 'bg-content-radical',
  kanji: 'bg-content-kanji',
  vocabulary: 'bg-content-vocabulary',
  grammar: 'bg-content-grammar',
  passage: 'bg-content-passage',
};

export const LEVEL_STATE_LABELS: Record<LevelState, string> = {
  active: 'Active',
  completed: 'Completed',
  skipped: 'Skipped',
  not_started: 'Not started',
};

export const LEVEL_STATE_BADGES: Record<LevelState, { container: string; text: string }> = {
  active: { container: 'bg-brand-500', text: 'text-on-primary' },
  completed: { container: 'bg-feedback-correct-soft', text: 'text-feedback-correct-deep' },
  skipped: { container: 'bg-surface-elevated', text: 'text-secondary' },
  not_started: { container: 'bg-surface-elevated', text: 'text-faint' },
};
