import React from 'react';
import { Pressable, Text } from 'react-native';

import { cn } from '@/utils/cn';

type LevelPathCardProps = {
  title: string;
  description: string;
  selected?: boolean;
  badge?: string;
  onPress: () => void;
  testID?: string;
  children?: React.ReactNode;
};

/**
 * Onboarding's "pick a path" card. It looks like a `ChoiceCard` but stays a
 * button: two of the three paths navigate on press rather than sitting in a
 * radiogroup waiting for Continue.
 *
 * Highlighted chrome only means the user selected this path (`selected`).
 */
export function LevelPathCard({
  title,
  description,
  selected = false,
  badge,
  onPress,
  testID,
  children,
}: LevelPathCardProps) {
  return (
    <Pressable
      accessibilityRole="button"
      accessibilityState={{ selected }}
      onPress={onPress}
      testID={testID}
      className={cn(
        'min-h-[44px] rounded-radius-lg border p-space-md',
        selected ? 'border-brand-500 bg-brand-soft' : 'border-border bg-surface',
      )}>
      <Text className="text-body font-ui-semibold text-primary">{title}</Text>
      <Text
        className={cn(
          'mt-space-xs text-body-sm font-ui',
          selected ? 'text-secondary' : 'text-muted',
        )}>
        {description}
      </Text>

      {badge ? (
        <Text className="mt-space-xs text-caption font-ui-medium text-brand-text">{badge}</Text>
      ) : null}

      {children}
    </Pressable>
  );
}
