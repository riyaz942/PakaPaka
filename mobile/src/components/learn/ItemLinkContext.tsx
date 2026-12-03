import React, { createContext, useContext, type ReactNode } from 'react';

/**
 * Which route detail cross-references navigate into.
 *
 * The default is the root `/item` route: it opens above whatever screen is
 * showing, so Back returns there. The Browse tab's own screens use
 * `/browse/item` to stay inside the tab. Nested detail screens override it
 * (`/review/item`, `/lesson/item`) to keep their session mounted.
 */
export type ItemLinkBase = '/item' | '/browse/item' | '/review/item' | '/lesson/item';

const ItemLinkContext = createContext<ItemLinkBase>('/item');

export function ItemLinkProvider({
  base,
  children,
}: {
  base: ItemLinkBase;
  children: ReactNode;
}) {
  return <ItemLinkContext.Provider value={base}>{children}</ItemLinkContext.Provider>;
}

export function useItemLinkBase(): ItemLinkBase {
  return useContext(ItemLinkContext);
}

/** The compare route that stays on the same surface as the item links. */
export function useComparePathname(): '/compare' | '/browse/compare' | '/review/compare' {
  const base = useItemLinkBase();
  if (base === '/review/item') return '/review/compare';
  return base === '/browse/item' ? '/browse/compare' : '/compare';
}

export function useItemHref(): (itemId: string) => string {
  const base = useItemLinkBase();
  return (itemId: string) => `${base}/${itemId}`;
}
