import { router } from 'expo-router';
import React from 'react';
import { View } from 'react-native';

import { Button } from '@/components/common/Button';
import { useComparePathname, useItemLinkBase } from '@/components/learn/ItemLinkContext';
import type { ItemType } from '@/data/curriculum/itemRepository';

/**
 * "Compare with…" entry from item details (FR80, AC #4).
 *
 * Only rendered on the Browse and root item surfaces: inside a review or lesson
 * the same body is mounted under `/review/item` or `/lesson/item`, and pushing
 * a compare route from there would leave that Stack and its session. The review surface
 * already reaches Compare through the answer-collision link in `AnswerReveal`.
 *
 * Not offered for grammar — grammar has no comparable siblings, so it neither
 * shows this entry nor is searchable as a candidate on the other end.
 */
export function CompareEntryPoint({
  itemId,
  itemType,
}: {
  itemId: string;
  itemType: ItemType;
}) {
  const base = useItemLinkBase();
  const comparePathname = useComparePathname();

  if ((base !== '/browse/item' && base !== '/item') || itemType === 'grammar') {
    return null;
  }

  return (
    <View className="mt-space-lg">
      <Button
        label="Compare with…"
        variant="secondary"
        accessibilityLabel="Compare this item with another"
        onPress={() =>
          router.push({ pathname: comparePathname, params: { left: itemId, leftType: itemType } })
        }
        testID="compare-entry-point"
      />
    </View>
  );
}
