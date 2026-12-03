import React from 'react';

import { ItemDetailScreen } from '@/components/learn/ItemDetailScreen';

/**
 * Item detail opened from outside the Browse tab (level list, Talk, passages).
 * It sits on the root Stack above the screen that opened it, so Back returns
 * there instead of following the Browse tab's history.
 */
export default function ItemDetailRoute() {
  return <ItemDetailScreen />;
}
