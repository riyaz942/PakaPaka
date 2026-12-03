import React from 'react';

import { ItemLinkProvider } from '@/components/learn/ItemLinkContext';
import { ItemDetailScreen } from '@/components/learn/ItemDetailScreen';

export default function BrowseItemDetailRoute() {
  return (
    // Links from a Browse detail stay inside the Browse tab.
    <ItemLinkProvider base="/browse/item">
      <ItemDetailScreen />
    </ItemLinkProvider>
  );
}
