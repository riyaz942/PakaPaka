# Level detail screen — design

Size: small change (one new screen, one changed card, tests).

## Intent

On Home, the level progress bar opens the Levels screen. Today a tap on a level card only makes
that level the active level. The learner cannot see what is inside a level. They want to tap a
level, see how many radicals, kanji, vocabulary, grammar points and passages it holds, and tap
any item to open its detail page.

## Goals

- Tapping a level card on Levels opens a detail screen for that one level.
- The detail screen shows the level state, overall percent, and per-category started/total
  counts (the same numbers the card shows).
- Under each category, it lists every item in that level. Tapping an item opens its existing
  detail page. Tapping a passage opens the existing passage page.
- "Make active" moves to a button on the detail screen. Same rules as today: not offered for a
  completed level, and not offered when the level is already active.
- Completed levels can be opened and read (the card is no longer disabled).

## Non-goals / anti-goals

- No search, filters or sorting on the detail screen. Browse keeps that job.
- No change to Browse, to lock/prerequisite rules, or to how levels are picked or completed.
- Must not make level picking harder to find: the Levels caption and the button wording say
  how to pick.

## Approaches considered

1. **New `/levels/[level]` screen, "Make active" button on it** — chosen by the user.
2. Keep tap-to-pick and add a "View items" chevron — busier card, easy to miss. Rejected.
3. Send the card to `/browse?level=N` — Browse filters by level *range* (e.g. 11-20), so it
   shows ten levels at once. Rejected.

## Design

- **Route:** `mobile/src/app/levels/[level].tsx`, registered in `app/levels/_layout.tsx`.
  Param is an integer >= 1 and <= max level; anything else shows a "level not found" state with a
  back button.
- **Header:** `ScreenHeader` with title `Level N · <JLPT label>` (`jlptLabelForLevel`), back
  returns to Levels.
- **Summary block:** state badge, overall percent and the five category counts. Reuse the data
  from `useAllLevelsProgress` for that level; do not write a second progress query.
- **Item lists:** `listItemsByLevelAndType(curriculumDb, level, type)` for radical, kanji,
  vocabulary and grammar, and `listPassagesByLevel(curriculumDb, level)` for passages. Rows use
  `ContentListRow` (glyph, meaning, type caption) for items and a passage row with title and
  question count. A category with no items still shows its header with a count of 0.
- **Navigation:** item rows push `/browse/item/{id}`, passage rows push `/browse/passage/{id}`
  (the same routes Browse uses). Back from an item returns to the level screen.
- **Card change:** `LevelOverviewCard` `onPress` navigates to `/levels/{level}`. The
  `onPick`/disabled-when-completed behavior and its accessibility hint are removed from the card.
  The Levels caption changes to say that a tap opens a level.
- **"Make active" button:** calls the existing `pickActiveLevel`, then refetches, and the badge
  updates in place.

## Platforms: phone and desktop (user requirement)

One screen file serves native and the Expo web build. Desktop is the web build in a wide window;
`useWideLayout()` is how other screens (Browse, Stats, Home) switch layouts.

- **Phone / narrow window:** single column, as described above.
- **Desktop (wide):** keep the content centered at `MaxContentWidth` like the Levels screen. Show
  the summary block beside or above the lists, and lay the five category sections out so the page is
  not one very long narrow column (for example two columns of sections). Exact arrangement is the
  builder's call but must be checked at a desktop width.
- **Pointer and keyboard:** every card and row is focusable, has a hover state, and opens on
  Enter/Space (use `Pressable`, as the other rows do). Deep links to `/levels/N` must load on web
  directly and on refresh.
- **Back:** the header back button works on both; on web the browser back button also returns to
  Levels, then Home.
- **Tests and checks:** render the screen in both layouts (mock `useWideLayout`), and look at it in
  the web build (`npm run web`) at phone and desktop widths, not only in unit tests.

## Left to the builder (my calls, say if you disagree)

- Long lists: use a virtualized list (`SectionList`/`FlatList`) rather than mapping every row
  into a `ScrollView`, in case a level holds hundreds of items.
- Collapsing sections: not needed at first. Add only if the page is too long in practice.
- SRS stage dot on rows: include only if `ContentListRow` can take it without extra queries.
- Verify that pushing `/browse/item/{id}` from the root `levels` stack goes forward and back
  correctly on native and on web.

## Tests

- `LevelOverviewCard`: press calls navigation, completed level is pressable, no pick action.
- Level detail screen: counts match the data, rows route to the right item/passage paths,
  "Make active" shown/hidden by state, invalid level shows the not-found state.
- Update the existing Levels screen test that expects a card tap to pick a level.
