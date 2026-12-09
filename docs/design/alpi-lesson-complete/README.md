# Alpi · Lesson Complete

[Storyboard comparison](pose-comparison.jpg) · [GIF](alpi-lesson-complete.gif) · [Lottie](alpi-lesson-complete.json) · [Reduced-motion still](alpi-lesson-complete.png)

This replacement traces the **four storyboard drawings themselves**. It replaces
the earlier atlas-based head and generic limb shapes. Head, ears, pupils, brows,
body, bent legs, hooves and scarf contours come from the source PNG. The original
学ぶ lettering is traced rather than re-typeset. Paper texture and soft shading
are flattened into a small palette for vector playback.

The comparison shows the original panels above actual rendered frames at native
scale, using the same camera and floor line. The run, crouch, hop and final
comparison frames are 12, 30, 51 and 119.

## Motion

Transparent, shape-only Lottie 5.7.4; 800 × 724; 30 fps; four seconds. Frames 0–119
have an exclusive out-point of 120. Play once (`loop=false`) and hold frame 119.
The PNG comes from that actual rendered last frame and is cropped to visible bounds.

This is limited animation using the four source drawings: travel, small run-leg
motion, drawing substitutions at the actions, a jump arc, landing compression and
a final hold. It does not introduce newly illustrated transition drawings or morph
incompatible silhouettes. Head and body substitutions are synchronized to keep the
original neckline joined. White eye glints, scarf print and pink tongues remain
visible; enclosed paper pockets between the legs are transparent.

| Frames | Drawing and action | Contact / expression |
| --- | --- | --- |
| 0–23 | First drawing runs in from screen-left and brakes. | Determined brows and smile; small limb motion around the drawn stance. Hoof outlines translate rigidly within their local regions. |
| 24–40 | Second drawing crouches, anticipates and begins takeoff. | Raised forehooves, open eyes and O mouth with pink tongue. |
| 41–62 | Third drawing travels through the jump. | Happy closed eyes and laughing mouth. Apex at 51; all hooves off the floor. Shadow stays on the floor and narrows. |
| 63–75 | Fourth drawing lands and settles. | Three planted hooves, screen-right forehoof raised, confident eyes and smile. Compression uses the floor as pivot. |
| 76–119 | Hold the original final drawing. | Character and readable scarf stay on screen. This is also the reduced-motion pose. |

## Rebuild

Use a separate tools environment; app dependencies do not change.

```sh
python3 -m pip install Pillow fonttools 'vtracer==1.0.0' numpy scipy
python3 docs/design/alpi-lesson-complete/build_lesson.py
```

Install `lottie-web` and `playwright-core` in a tools directory and expose its
`node_modules` through `NODE_PATH` if they are not installed in the project.

```sh
CHROME_PATH='/path/to/chromium' node docs/design/alpi-lesson-complete/render_lesson.cjs
```

The renderer plays to completion, renders all 120 frames and compares alpha and
dark ink with the checkout's installed dotLottie player. It then exports a
four-second, single-play GIF, reduced-motion PNG and native-size comparison.
Set `LOTTIE_FRAMES_DIR` to retain every rendered frame for motion inspection.
Selected pose and transition frames are kept in `check-frames/`.

See [the animation guide](../alpi-animation-guide.md) for the source workflow.
This fidelity pass is approximately 1 MB rather than the guide's conditional
500 KB target. It is not integrated into a mobile screen, and native iOS/Android
playback has not been checked.
