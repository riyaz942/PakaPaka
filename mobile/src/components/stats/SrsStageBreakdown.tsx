import { Text, View } from 'react-native';

import { Icon } from '@/components/common/Icon';
import { PressableScale } from '@/components/common/PressableScale';
import { ProgressFill } from '@/components/common/ProgressFill';
import { STAGGER_MS } from '@/constants/motion';
import type { SRSStageLabel } from '@/core/srs/srs.types';
import { cn } from '@/utils/cn';

type Props = {
  counts: Record<SRSStageLabel, number>;
  /** Opens the items in a stage. A stage with no items is not pressable. */
  onSelectStage: (stage: SRSStageLabel) => void;
};

const STAGE_ORDER: SRSStageLabel[] = [
  'apprentice',
  'guru',
  'master',
  'enlightened',
  'burned',
];

const STAGE_LABEL: Record<SRSStageLabel, string> = {
  apprentice: 'Apprentice',
  guru: 'Guru',
  master: 'Master',
  enlightened: 'Enlightened',
  burned: 'Burned',
};

const STAGE_FILL_CLASS: Record<SRSStageLabel, string> = {
  apprentice: 'bg-srs-apprentice',
  guru: 'bg-srs-guru',
  master: 'bg-srs-master',
  enlightened: 'bg-srs-enlightened',
  burned: 'bg-srs-burned',
};

/**
 * The stage distribution as one panel, one row per stage: dot, stage name, a
 * bar and the count. The stage hue lives only in the dot and the bar. Every
 * stage renders even at zero — an empty stage is part of the picture, not an
 * omission.
 */
export function SrsStageBreakdown({ counts, onSelectStage }: Props) {
  // Bars are shares of the busiest stage, so the shape survives any total.
  const peak = Math.max(...STAGE_ORDER.map((stage) => counts[stage]), 1);

  return (
    <View className="overflow-hidden rounded-radius-lg border border-border bg-surface shadow-e1">
      {STAGE_ORDER.map((stage, index) => {
        const count = counts[stage];
        const label = STAGE_LABEL[stage];

        return (
          <PressableScale
            key={stage}
            focusable
            accessibilityRole="button"
            accessibilityLabel={`${label}: ${count} ${count === 1 ? 'item' : 'items'}`}
            accessibilityHint={count > 0 ? `Shows the ${label} items` : undefined}
            accessibilityState={{ disabled: count === 0 }}
            disabled={count === 0}
            onPress={() => onSelectStage(stage)}
            testID={`srs-stage-${stage}`}
            className={cn(
              'min-h-[48px] flex-row items-center gap-space-sm px-space-md py-space-sm',
              index > 0 && 'border-t border-border',
            )}>
            <View className={cn('h-2 w-2 rounded-radius-full', STAGE_FILL_CLASS[stage])} />
            {/* Fixed name column, so every bar starts on the same line. */}
            <Text className="w-[96px] text-body-sm font-ui-medium text-primary">{label}</Text>
            <View className="h-2 flex-1 overflow-hidden rounded-radius-full bg-surface-elevated">
              {/* Bars fill top to bottom, one after the other. */}
              <ProgressFill
                percent={Math.round((count / peak) * 100)}
                delayMs={index * STAGGER_MS}
                className={cn('h-full rounded-radius-full', STAGE_FILL_CLASS[stage])}
              />
            </View>
            <Text
              className={cn(
                'w-8 text-right text-body-sm font-ui-semibold tabular-nums',
                count === 0 ? 'text-faint' : 'text-primary',
              )}>
              {count}
            </Text>
            <Icon
              name="chevron"
              size={16}
              strokeWidth={2}
              className={count === 0 ? 'text-faint' : 'text-muted'}
            />
          </PressableScale>
        );
      })}
    </View>
  );
}
