import React from 'react';
import { Pressable, Text, View } from 'react-native';

import { cn } from '@/utils/cn';

type ChoiceCardProps = {
  title: string;
  /** Supporting line — "~15 min/day", "Import from WaniKani". */
  description?: string;
  selected: boolean;
  onPress: () => void;
  /** Adds the jade "Recommended" / "Most popular" pill. */
  badgeLabel?: string;
  /** Extra content inside the card (e.g. the import card's source pills). */
  children?: React.ReactNode;
  className?: string;
  testID?: string;
};

/**
 * Onboarding and Settings choice row: title left, supporting value right, on one
 * line. Selected is a jade border on a brand-50 wash; unselected is a plain
 * outlined surface. Selection is announced through `accessibilityState`, never
 * by colour alone.
 */
export function ChoiceCard({
  title,
  description,
  selected,
  onPress,
  badgeLabel,
  children,
  className,
  testID,
}: ChoiceCardProps) {
  return (
    <Pressable
      accessibilityRole="radio"
      accessibilityState={{ selected, checked: selected }}
      accessibilityLabel={description ? `${title}. ${description}` : title}
      onPress={onPress}
      testID={testID}
      className={cn(
        'min-h-[48px] flex-row items-center gap-space-md rounded-radius-md border px-space-md py-space-sm',
        selected ? 'border-brand-500 bg-brand-soft' : 'border-border bg-surface',
        className,
      )}>
      <View className="flex-1">
        <Text className="text-body font-ui-semibold text-primary">{title}</Text>
        {badgeLabel ? (
          <Text className="text-caption font-ui-medium text-brand-text">{badgeLabel}</Text>
        ) : null}
        {children}
      </View>

      {description ? (
        <Text className="text-body-sm font-ui-medium tabular-nums text-secondary">
          {description}
        </Text>
      ) : null}
    </Pressable>
  );
}
