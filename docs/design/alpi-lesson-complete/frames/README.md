# Alpi · Lesson Complete, frame by frame

An experiment against the [puppet Lottie](../README.md): drawings made by
Gemini in 4 × 2 sprite sheets. [Sheet 1](sheets/sheet-1.png) and
[sheet 2](sheets/sheet-2.png) hold 16 drawings made from
[the storyboard](../storyboard.png). [Sheet 3](sheets/sheet-3.png) and
[sheet 4](sheets/sheet-4.png) hold the in-betweens (1.5 is halfway from 1 to 2).
`SHEETS` in the script says which drawing is in which cell.

[Sheet 5](sheets/sheet-5.png) redraws 1.5, 2.5 and 3.5 (sheet 3 drew them
frowning, so the mouth flickered between smiles) and adds 8.5.

[Sheet 6](sheets/sheet-6.png) fills the biggest jumps. Gemini got
[pairs-6.png](sheets/pairs-6.png): 8 pairs of drawings (A, empty cell, B), and
drew the middle of each pair. It redraws 2.5 and 10.5 (the old ones were copies of
2 and 10) and adds 8.75, 11.25 and 11.75. These play on ones (1 frame each).
Three cells are not used: 12.75 is a copy of 13, 8.25 is a copy of 8, and 5.75
is not on the path from 5.5 to 6 (sheet 7 draws a better 5.75).

[Sheets 7, 8 and 9](sheets/sheet-7.png) are a second round, made the same way from
[pairs-7](sheets/pairs-7.png), [pairs-8](sheets/pairs-8.png) and
[pairs-9](sheets/pairs-9.png): 24 more gaps, one halfway drawing each. Only 8 of the 24
are used: 2.25, 5.75, 8.625, 9.75, 10.75, 11.375, 11.875 and 12.25. Each drawing was
checked against its pair: A to middle to B must not move much more than A to B, and
the middle must not be a copy of A or B. The other 16 are copies or overshoot (for
example 11.125 is 63-82 px from both neighbours when A to B is 18 px).
Sheets 8 and 9 draw the floor shadow darker; the script sets every shadow to the same
strength (`even_shadow`) so it does not flicker.

Sheet 4's last cell is left out: it is an extra drawing that does not fit the story.

[Preview GIF](preview.gif) · [Animated WebP](alpi-lesson-complete.webp) ·
[Last frame](alpi-lesson-complete.png) · [Contact sheet](contact.png)

- The script cuts each cell and puts it on a 624 × 832 canvas (sheets 6-9 are
  2720 × 1530 and are scaled by 1.03-1.07 to match the other sheets). Outside the black outline, white becomes
  transparent (the floor shadow stays as a soft, part-transparent grey).
  Inside the outline, everything stays solid.
- Every frame is moved so its floor shadow lands on the same point.
- 393 × 480 px (2x the 240 pt display height), 24 fps, 42 drawings in 92 frames: one frame where
  the step to the next drawing is 12 px or more, else two, with holds on the key poses (`TIMELINE` in the script). The WebP plays once and
  stops on the last frame (`loop=1`). The GIF is a preview on white that loops.
- The build fails if a frame keeps its background. The 500 KB Lottie budget does not apply to this clip.

Not checked: playback in `expo-image` on iOS and Android, including whether
`loop=1` stops on the last frame. Not integrated into the app.

## Rebuild

```sh
python3 -m pip install --target /tmp/alpi-lesson-tools Pillow numpy scipy
PYTHONPATH=/tmp/alpi-lesson-tools python3 docs/design/alpi-lesson-complete/frames/build_frames.py
```

To add or replace drawings, add the sheet and update `SHEETS` and `TIMELINE`.
