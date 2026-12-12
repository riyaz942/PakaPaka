---
title: 'Rebuild Alpi Lesson Complete as a jointed puppet'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'one-shot'
---

# Rebuild Alpi Lesson Complete as a jointed puppet

## Intent

**Problem:** The storyboard-trace version matched Alpi's look and proportions, but it moved four whole drawings: it slid one, then swapped it for the next at frames 24, 41 and 63. Nothing bent or followed through, so it looked like paper cut-outs, not alive like Daily Welcome.

**Approach (approved 2026-12-09):** Build it the Daily Welcome way. Pose the Daily Welcome parts (body, four legs, ears, tail, scarf, skull) against landmarks measured on the four storyboard panels, at native scale on one floor line, so proportions stay. Cut the expressions from the storyboard, because the parts sheet has no determined brows or smug half-closed eyes. Keep the story beats: run in, crouch with raised hooves, hop, land, flex.

**Approaches considered:** (1) puppet from the parts sheet with storyboard faces — chosen; (2) keep the whole traced drawings and only cut ears and tail free — still stiff legs and visible drawing swaps; (3) puppet with parts-sheet faces only — loses the storyboard's determined and smug expressions.

**Refinement (2026-12-09, operator review):** four defects fixed. (1) The neck showed a gap: the sheet's scarf neckline sags, so the cloth is pinned lower on the cut and a shaded neck sits behind it. (2) Hooves skated from 0.7–1.3 s: the body drifted back 18 px after the skid and planted hind hooves slid. Now the skid stops dead at 22, the hind hooves hop off the skid marks in the turn and kick off the crouch marks at the jump; the build asserts no planted hoof slides outside the skid. (3, 4) Legs, hooves and ears were small and their outlines thin, because those parts are drawn at 55–90% to fit the storyboard's bigger head. Each such cut now gets an outer ink ring that lands at the skull's 8.5 px, and the legs are widened toward a stretched, bigger hoof.

Validation: all 120 frames play to completion in lottie-web and match the checkout's dotLottie player (max alpha difference 4.35%, dark ink 3.72%). Filled-silhouette overlap with the storyboard: crouch 0.89, hop 0.89, final 0.91. GIF has 120 frames, four seconds, single play. JSON is shape-only, 492,460 bytes. Native-device playback remains unchecked; not integrated into a screen.

## Suggested Review Order

- Compare the storyboard against actual renders at native scale.
  [pose-comparison.jpg](../../docs/design/alpi-lesson-complete/pose-comparison.jpg)
- Watch the motion.
  [alpi-lesson-complete.gif](../../docs/design/alpi-lesson-complete/alpi-lesson-complete.gif)
- Read the beat sheet, limits and rebuild steps.
  [README.md:1](../../docs/design/alpi-lesson-complete/README.md#L1)
- Poses, gallop, keys and secondary motion.
  [build_lesson.py:1](../../docs/design/alpi-lesson-complete/build_lesson.py#L1)
- Expression cuts from the storyboard.
  [trace_faces.py:1](../../docs/design/alpi-lesson-complete/trace_faces.py#L1)
- Player comparison and exports.
  [render_lesson.cjs:1](../../docs/design/alpi-lesson-complete/render_lesson.cjs#L1)
  [export_lesson.py:1](../../docs/design/alpi-lesson-complete/export_lesson.py#L1)
