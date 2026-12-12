# Alpi · Lesson Complete

[Storyboard comparison](pose-comparison.jpg) · [GIF](alpi-lesson-complete.gif) · [Lottie](alpi-lesson-complete.json) · [Reduced-motion still](alpi-lesson-complete.png)

A jointed puppet, built the same way as [Daily Welcome](../alpi-daily-welcome/).
Body, four legs, ears, tail, scarf and skull are the Daily Welcome parts
([parts sheet](../alpi-rig/parts.png)). Each part turns on its own joint. The
four expressions are cut from the storyboard itself, because the parts sheet
has no determined brows (panel 1) or half-closed smug eyes (panel 4).

The storyboard Alpi has a bigger head than the parts sheet, so every part but
the skull is drawn at 55–90%. Before tracing, each of those cuts gets an outer
ink ring that lands at 8.5 px on stage, the skull's outline width. The legs are
also widened toward the hoof and the hoof is stretched down, to match the
storyboard's thick legs and big hooves. A shaded neck sits behind the
scarf's neckline, so no gap opens under the chin.

Every pose is measured on [the storyboard](storyboard.png) in panel pixels,
on one floor line (y = 650). The comparison shows the board above the actual
render at native scale: frames 12, 30, 51 and 119.

## Motion

Transparent, shape-only Lottie 5.7.4; 800 × 724; 30 fps; four seconds. Frames
0–119 have an exclusive out-point of 120. Play once (`loop=false`) and hold
frame 119. The PNG is that rendered last frame, cropped to visible bounds.

| Frames | Action | Face |
| --- | --- | --- |
| 0–16 | Gallops in from off screen (frame 0 is empty). Hooves stay planted while the body travels; body bobs and pitches; the near forehoof folds in the swing. | Determined brows, smile. |
| 16–22 | Skids to a dead stop at x = 120: forehooves brace, rump drops, head carries on forward. Skid dust and lines. This is the only time a hoof slides on the floor; the build fails if a planted hoof moves at any other frame. | Determined. |
| 22–35 | Turns to camera and flings both forehooves up past the drawing, then settles with a small wiggle. The far forehoof passes behind the chest. | Wide eyes, O mouth, surprise marks. |
| 35–40 | Squashes low, swings the forehooves down, pushes off stretched. | Closed happy eyes, laugh. |
| 40–63 | Hop: apex at 51 (all hooves off the floor), forehooves reach for the floor from 55. The shadow narrows and fades. | Laughing. |
| 63–78 | Lands on all four, squashes, rebounds. The near forehoof sweeps out with the wrist curled and punches up into the flex. Landing dust. | Smug half-closed eyes, smile. |
| 78–119 | Holds the flex: two pumps with motion marks and a brow lift, a nod, a slow weight shift, a breath, an ear flick and a blink at 103. Everything is back in the board pose by 117. | Smug. |

Ears, tail and scarf follow the body a few frames late throughout. The last
frame is the storyboard's final pose and the reduced-motion still.

## Rebuild

Use a separate tools environment; app dependencies do not change.

```sh
python3 -m pip install --target /tmp/alpi-lesson-tools Pillow fonttools 'vtracer==1.0.0' numpy scipy
PYTHONPATH=/tmp/alpi-lesson-tools python3 docs/design/alpi-lesson-complete/build_lesson.py
```

`build_lesson.py` imports the Daily Welcome tracer, which rewrites the same
cut PNGs in `../alpi-daily-welcome/parts/`. `trace_faces.py` cuts the
expressions; run it on its own to write a contact sheet of the cuts.

Install `lottie-web` and `playwright-core` in a tools directory and expose its
`node_modules` through `NODE_PATH`.

```sh
CHROME_PATH='/path/to/chromium' node docs/design/alpi-lesson-complete/render_lesson.cjs
```

The renderer plays to completion, renders all 120 frames and compares alpha and
dark ink with the checkout's installed dotLottie player. It then exports the
GIF, the still and the comparison. Selected frames are kept in `check-frames/`.

The JSON is 492,460 bytes, under the 500 KB budget. Bent forelegs are animated
paths, so they are keyed sparingly and their outlines are smoothed; the hind
legs stay straight. It is not
integrated into a mobile screen, and native iOS/Android playback is not checked.
