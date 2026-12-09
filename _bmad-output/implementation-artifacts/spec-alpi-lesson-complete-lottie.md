---
title: 'Create Alpi Lesson Complete Lottie'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'one-shot'
---

# Create Alpi Lesson Complete Lottie

## Intent

**Problem:** Lesson Complete has a four-panel storyboard and needs a playable Lottie animation.

**Approach:** Animate the existing Alpi artwork through the run, crouch, hop, landing and confident raised-hoof finish, following the Alpi animation guide. Supply transparent vector JSON, a single-play GIF, an actual-render reduced-motion still, pose comparison, timing notes and reproducible build/render scripts. Keep app integration outside this asset task.

Validation: lottie-web played to frame 119; all 120 frames compared against the installed dotLottie player (maximum alpha 0.44%, dark ink 5.65%). GIF has 120 frames, four-second duration and no loop extension. JSON is shape-only, 282,005 bytes. Python/JavaScript syntax checks and whitespace checks passed. Native device verification remains for app integration.

Independent review found two defects, both patched: rotation wrap between limb samples and duplicate determined eyebrows. Rechecked JSON has no rotation jump over 180 degrees. No outstanding review findings or deferred defects.

## Suggested Review Order

- Watch the four-second single-play celebration and inspect the ending.
  [alpi-lesson-complete.gif](../../docs/design/alpi-lesson-complete/alpi-lesson-complete.gif)
- Compare the four poses at one scale and ground line.
  [pose-comparison.jpg](../../docs/design/alpi-lesson-complete/pose-comparison.jpg)
- Read the motion, contact and face timing decisions.
  [README.md:9](../../docs/design/alpi-lesson-complete/README.md#L9)
- Inspect the articulated limbs and shared face timing.
  [build_lesson.py:217](../../docs/design/alpi-lesson-complete/build_lesson.py#L217)
- Review completion, player parity, preview and still export checks.
  [render_lesson.cjs:1](../../docs/design/alpi-lesson-complete/render_lesson.cjs#L1)
  [export_lesson.py:1](../../docs/design/alpi-lesson-complete/export_lesson.py#L1)
