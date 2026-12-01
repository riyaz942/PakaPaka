import React from 'react';
import { Text } from 'react-native';

import { cn } from '@/utils/cn';

type ScreenTitleProps = {
  children: string;
  className?: string;
  testID?: string;
};

/**
 * The title at the top of a tab screen — 28px semibold ink; size, not weight,
 * makes it the largest type outside a hero glyph. Stack detail screens use `ScreenHeader`
 * instead, which sizes its title to sit in a 56px bar.
 */
export function ScreenTitle({ children, className, testID }: ScreenTitleProps) {
  return (
    <Text
      accessibilityRole="header"
      testID={testID}
      className={cn('text-title-lg font-ui-semibold text-primary', className)}>
      {children}
    </Text>
  );
}
