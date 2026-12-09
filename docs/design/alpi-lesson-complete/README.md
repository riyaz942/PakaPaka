# Alpi · Lesson Complete

[Storyboard](storyboard.png) → [Lottie JSON](alpi-lesson-complete.json) · [GIF preview](alpi-lesson-complete.gif) · [Reduced-motion still](alpi-lesson-complete.png)

Transparent, shape-only Lottie 5.7.4; 800 × 600; 30 fps; 120 frames; four seconds.
Frames are 0–119, with exclusive out-point 120. Play once (`loop=false`), then hold
frame 119. The final confident raised-hoof pose is also the reduced-motion PNG.
The PNG is cropped to its visible bounds; the animation retains its full stage.

## Motion and contacts

| Frames | Action | Face and contact |
| --- | --- | --- |
| 0–21 | Run in from screen-left and brake toward centre. | Both eyes open with determined brows; closed smile. Alternate forehoof and hindhoof contacts. Ears trail the head. |
| 22–33 | Drop into the surprised crouch, forehooves raised. | Both wide eyes and O mouth switch together at 22. Hind legs support the crouch. Skid dust clears by 37. |
| 34–39 | Gather for the hop. | Hold the surprised expression through 39; hind hooves push away from the ground. |
| 40–58 | Jump, with apex at 48. | Both happy eyes and laughing mouth switch at 40. All hooves clear the floor. The ground shadow narrows and fades. |
| 59–65 | Land on four hooves and compress. | Hooves contact at 59. Happy face remains through contact; open eyes and closed smile return at 60. Supporting soles stay fixed while the torso recovers. |
| 66–88 | Rise and lift the screen-right forehoof. | Three hooves support the pose. Confident half-lidded eyes and smirk switch together at 78. Ears and scarf settle by 88. |
| 89–119 | Hold the final storyboard pose. | Character, scarf lettering, raised hoof and ground shadow remain visible. |

The rig uses the existing transparent atlas cuts and traced Alpi palette, following
[the animation guide](../alpi-animation-guide.md). Limbs have separate shoulder,
wrist and rigid-hoof transforms. Head features share one coordinate system and
one timing sheet; no bitmap, external font, expression or external asset is required.

## Rebuild

Use the same tools environment as the other Alpi clips; project dependencies do not change.

```sh
python3 -m pip install Pillow fonttools 'vtracer==1.0.0'
python3 docs/design/alpi-lesson-complete/build_lesson.py
```

Install `lottie-web` and `playwright-core` in a tools directory, then expose its
`node_modules` through `NODE_PATH` if they are not installed in the project.

```sh
CHROME_PATH='/path/to/chromium' node docs/design/alpi-lesson-complete/render_lesson.cjs
```

The renderer plays to completion in lottie-web, renders all 120 frames, and, when
installed, compares every frame against the checkout's dotLottie web player.
It checks alpha and dark ink separately, then exports the actual final frame and
a four-second, single-play GIF. Selected renders in `check-frames/` cover the four
poses, landing and both sides of the face switches.

The asset has not been wired into a mobile screen or checked in lottie-react-native
on an iOS/Android device; those integration checks remain for app integration.

[Same-scale pose comparison](pose-comparison.jpg) shows the reference drawings
above their corresponding rendered frames. Final JSON size: 282,005 bytes,
below the guide's 500 KB budget. All 120 frames passed the dotLottie comparison:
maximum alpha difference 0.44%; maximum dark-ink difference 5.65%.
