import React from 'react';

import { ItemLinkProvider } from '@/components/learn/ItemLinkContext';
import { PassageDetailScreen } from '@/components/read/PassageDetailScreen';

export default function BrowsePassageRoute() {
  return (
    // Links from a Browse detail stay inside the Browse tab.
    <ItemLinkProvider base="/browse/item">
      <PassageDetailScreen />
    </ItemLinkProvider>
  );
}
