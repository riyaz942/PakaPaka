import React from 'react';

import { PassageDetailScreen } from '@/components/read/PassageDetailScreen';

/** Passage opened from outside the Browse tab; see `item/[id]` for why it is a root route. */
export default function PassageRoute() {
  return <PassageDetailScreen />;
}
