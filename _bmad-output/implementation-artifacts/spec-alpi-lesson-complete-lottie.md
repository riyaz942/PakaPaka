---
title: 'Rebuild Alpi Lesson Complete from the storyboard artwork'
type: 'feature'
created: '2026-12-09'
status: 'done'
route: 'one-shot'
---

# Rebuild Alpi Lesson Complete from the storyboard artwork

## Intent

**Problem:** The first animation used an atlas-based head and generic limb shapes that failed to match the supplied storyboard's character, proportions and poses.

**Approach:** Replace the artwork with vector traces of the four original drawings. Preserve the original head and ear silhouettes, face placements, scarf print, bent legs and hooves. Use synchronized drawing substitutions, travel, a small run cycle, a jump arc, landing compression and a final hold. Supply a native-scale reference/render comparison, GIF and actual-render still. This is limited animation from four source drawings; no newly illustrated transition drawings are included.

Validation: all 120 frames rendered and compared with the checkout's dotLottie player (maximum alpha difference 0.34%, dark ink 3.15%). GIF has 120 frames, four-second duration and no loop extension. JSON is shape-only, 1,001,773 bytes. The source fidelity pass exceeds the guide's conditional 500 KB budget. Python/JavaScript syntax and whitespace checks passed. Native-device playback remains unchecked.

Independent visual review found three defects, all patched and rechecked in the final renders: retained paper cavities between legs, tongue colours lost during muzzle cleanup, and exposed neck seams during mixed-drawing substitutions. All three are resolved. Renderer parity is a compatibility check and does not establish artistic quality; the native-scale comparison and motion preview are the review artifacts.

## Suggested Review Order

- Compare the supplied drawings against actual renders at native scale and one ground line.
  [pose-comparison.jpg](../../docs/design/alpi-lesson-complete/pose-comparison.jpg)
- Watch the revised celebration and inspect drawing changes during motion.
  [alpi-lesson-complete.gif](../../docs/design/alpi-lesson-complete/alpi-lesson-complete.gif)
- Read the motion choices, limits, playback and rebuild instructions.
  [README.md:1](../../docs/design/alpi-lesson-complete/README.md#L1)
- Inspect the source tracing, white preservation and palette cleanup.
  [trace_storyboard.py:1](../../docs/design/alpi-lesson-complete/trace_storyboard.py#L1)
- Inspect motion and synchronized head/body drawings.
  [build_lesson.py:1](../../docs/design/alpi-lesson-complete/build_lesson.py#L1)
- Review player comparison and actual-frame exports.
  [render_lesson.cjs:1](../../docs/design/alpi-lesson-complete/render_lesson.cjs#L1)
  [export_lesson.py:1](../../docs/design/alpi-lesson-complete/export_lesson.py#L1)
