import React from 'react';
import { Pressable, Text, View } from 'react-native';

import { cn } from '@/utils/cn';

type LevelPickerProps = {
  /** The level numbers offered, in display order (single levels or range starts). */
  levels: readonly number[];
  selectedLevel: number | null;
  onSelect: (level: number) => void;
  /** Text and accessibility label of one option. */
  labelForLevel?: (level: number) => string;
  /** Distinguishes the group when a screen shows more than one picker. */
  accessibilityLabel?: string;
  /** Levels shown but not selectable. */
  disabledLevels?: readonly number[];
  testID?: string;
};

function defaultLabel(level: number): string {
  return `Level ${level}`;
}

/** Replaces the two JLPT level pickers: options are ladder levels (spec §7.8). */
export function LevelPicker({
  levels,
  selectedLevel,
  onSelect,
  labelForLevel = defaultLabel,
  accessibilityLabel = 'Level',
  disabledLevels = [],
  testID,
}: LevelPickerProps) {
  return (
    <View
      accessibilityRole="radiogroup"
      accessibilityLabel={accessibilityLabel}
      testID={testID}
      className="mt-space-sm flex-row flex-wrap gap-space-sm">
      {levels.map((level) => {
        const isSelected = selectedLevel === level;
        const isDisabled = disabledLevels.includes(level);
        const label = labelForLevel(level);
        return (
          <Pressable
            key={level}
            accessibilityRole="radio"
            accessibilityState={{
              selected: isSelected,
              checked: isSelected,
              disabled: isDisabled,
            }}
            accessibilityLabel={label}
            disabled={isDisabled}
            onPress={() => onSelect(level)}
            testID={`level-option-${level}`}
            className={cn(
              'min-h-[44px] min-w-[56px] items-center justify-center rounded-radius-sm px-space-md py-space-sm',
              isSelected
                ? 'border-2 border-brand-500 bg-brand-soft'
                : 'border border-border bg-surface',
            )}>
            <Text
              className={cn(
                'text-label font-ui-bold',
                isDisabled ? 'text-faint' : isSelected ? 'text-brand-text' : 'text-primary',
              )}>
              {label}
            </Text>
          </Pressable>
        );
      })}
    </View>
  );
}
