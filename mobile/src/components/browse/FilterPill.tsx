import React from 'react';
import { Pressable, Text, View } from 'react-native';

import { Icon } from '@/components/common/Icon';
import { cn } from '@/utils/cn';

type FilterPillProps = {
  label: string;
  /** True once the facet has a selection — the pill then summarizes itself. */
  active?: boolean;
  onPress: () => void;
  /** When present, renders an inline clear affordance for this facet. */
  onClear?: () => void;
  /** True while a search or filter change is loading: the pill does not respond. */
  disabled?: boolean;
  testID?: string;
};

/**
 * Facet entry point and applied-filter pill in one (FR64, UX-DR30). An inactive
 * pill reads as the facet name ("Level"); an active one summarizes what it is
 * doing ("Vocab + Grammar") so the filter bar never needs a separate legend.
 */
export function FilterPill({
  label,
  active,
  onPress,
  onClear,
  disabled = false,
  testID,
}: FilterPillProps) {
  return (
    <View
      className={cn(
        'flex-row items-center rounded-radius-sm border',
        // Active is a solid jade fill with a white label; inactive is a plain
        // outlined pill (spec, Search & filter chips).
        active ? 'border-brand-600 bg-brand-600' : 'border-border bg-surface',
      )}>
      <Pressable
        accessibilityRole="button"
        accessibilityLabel={active ? `Filter: ${label}. Edit` : `Filter by ${label}`}
        accessibilityState={{ selected: Boolean(active), disabled }}
        disabled={disabled}
        onPress={onPress}
        testID={testID}
        className="min-h-[44px] justify-center px-space-md">
        <Text
          className={cn(
            'text-body-sm font-ui-semibold',
            active ? 'text-on-primary' : 'text-secondary',
          )}>
          {label}
        </Text>
      </Pressable>

      {active && onClear ? (
        <Pressable
          accessibilityRole="button"
          accessibilityLabel={`Clear ${label} filter`}
          accessibilityState={{ disabled }}
          disabled={disabled}
          onPress={onClear}
          testID={testID ? `${testID}-clear` : undefined}
          className="min-h-[44px] min-w-[44px] items-center justify-center pr-space-sm">
          <Icon name="close" size={16} strokeWidth={2} className="text-on-primary" />
        </Pressable>
      ) : null}
    </View>
  );
}
