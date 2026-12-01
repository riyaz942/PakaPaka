import React from 'react';
import { Text, View } from 'react-native';

import { cn } from '@/utils/cn';

type SectionStepperProps = {
  /** Section names in order, e.g. Intro · Mnemonic · Examples. */
  sections: readonly string[];
  /** 0-based index of the section on screen. */
  activeIndex: number;
  testID?: string;
};

/**
 * The lesson's three paced sections, as equal-width segments. The active one is
 * a neutral surface step with primary text; the rest stay muted. The content
 * colour belongs to the glyph card below, so the stepper stays out of its way.
 * Read-only — the lesson advances sections, this only reports where you are.
 */
export function SectionStepper({
  sections,
  activeIndex,
  testID,
}: SectionStepperProps) {
  return (
    <View
      accessible
      accessibilityLabel={`Section ${activeIndex + 1} of ${sections.length}: ${sections[activeIndex] ?? ''}`}
      className="flex-row gap-space-sm"
      testID={testID}>
      {sections.map((section, index) => {
        const isActive = index === activeIndex;
        return (
          <View
            key={section}
            testID={testID ? `${testID}-${index}` : undefined}
            className={cn(
              'flex-1 items-center rounded-radius-sm border px-space-xs py-space-sm',
              isActive ? 'border-border bg-surface-elevated' : 'border-transparent',
            )}>
            <Text
              className={cn(
                'text-caption',
                isActive ? 'font-ui-semibold text-primary' : 'font-ui-medium text-muted',
              )}>
              {section}
            </Text>
          </View>
        );
      })}
    </View>
  );
}
