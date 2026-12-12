# Alpi · Lesson Complete (v2)

[Storyboard](storyboard.png)

A second Lesson Complete clip, made to be easier to rig in Lottie than
[v1](../alpi-lesson-complete/). v1 is still in progress separately; this
folder does not replace it.

Alpi hops in place and a red hanamaru (花丸, a Japanese teacher's "excellent"
mark) draws itself behind Alpi. Compared with v1:

- Alpi stays on one spot, so no hoof slides on the floor.
- Alpi keeps one view, so no turn from profile to front.
- The legs stay straight and only tilt at the hip, so there are no animated leg-bend paths.
- The faces are the parts-sheet eyes and mouths. The wink is one open eye and one happy closed eye.
- The stars, dust, sparkles and hanamaru are native Lottie shapes. The hanamaru uses a trim path.

## Storyboard

| Panel | Pose | Face | Effects |
| --- | --- | --- | --- |
| 1 Ready | Crouch on four hooves, squashed, ears back | Open eyes, closed smile | — |
| 2 Hop | In the air above the same spot, stretched, legs straight | Happy closed eyes, laughing mouth | Five stars, action marks, smaller shadow |
| 3 Land | Four hooves down, squashed low and wide, one ear flops | Happy closed eyes, laughing mouth | Two dust puffs |
| 4 Hanamaru | Stands tall | Wink, closed smile | Red hanamaru behind the head, three sparkles |

Panel 4 is the reduced-motion still.

## Motion note (4 s, 30 fps, 120 frames)

| Frames | Action |
| --- | --- |
| 0–10 | Alpi scales up from 0 with a small overshoot. |
| 10–20 | Crouch (panel 1). |
| 20–38 | Hop (panel 2); the stars burst out. |
| 38–50 | Land and rebound (panel 3); the dust puffs fade. |
| 50–75 | The hanamaru draws itself; the sparkles pop in one by one. |
| 75–119 | Head tilt, wink, blink, breath. Hold frame 119. |

The ears, tail and scarf follow the body 2–3 frames late.

## Prompt

Made with Gemini. Attach `../alpi-rig/character-sheet.png` and
`../alpi-rig/parts.png`.

```
Make a 4-panel storyboard of Alpi, the alpaca in the attached character sheet and parts sheet. One row of 4 equal panels, white background, thin grey panel borders. Same art style as the attached sheets: flat colours, thick even dark-brown outlines, cream curly wool, pink inner ears, brown hooves, purple 学ぶ scarf.

Strict rules for every panel:
- Alpi is built only from the parts on the parts sheet: one head, two ears, one body, four legs, one tail, one scarf. Do not add new body parts or new face shapes.
- Same camera, same size, same three-quarter view as the parts sheet (body to screen-left, head at screen-right, facing the viewer). Alpi never turns.
- Alpi stays on the same spot in all panels. One floor line at the same height in all panels, with a soft grey oval shadow.
- Legs are straight, thick columns with big hooves. No bent knees, no raised hoof, no hoof holding anything. A leg can only tilt a little from its top.
- Faces: use only the eyes and mouths drawn on the parts sheet.
- The scarf and the 学ぶ text are the same in every panel.
- No speed lines on the body, no motion blur, no text except 学ぶ.

Panel 1 – Ready: Alpi stands on all four hooves and crouches a little. The body is a bit lower and wider (squash). Ears tilt back. Open eyes with lashes, small closed smile.

Panel 2 – Hop: Alpi is in the air directly above the same spot, about half a body-height up. The body is a bit taller and narrower (stretch). All four legs hang straight and tilt a little outward. Ears and tail point up. Happy closed eyes, big open laughing mouth. The floor shadow is smaller and lighter. Five small yellow stars burst out around Alpi.

Panel 3 – Land: Alpi is back on the floor at the same spot, all four hooves down. The body is squashed low and wide. Ears flop forward. Happy closed eyes, laughing mouth. Two small round dust puffs at the front and back hooves.

Panel 4 – Hanamaru: Alpi stands tall in the normal pose, head tilted a little toward the viewer. Wink: one open eye with lashes, one happy closed eye. Closed smile. Behind Alpi's upper body there is a large red hanamaru (花丸): a spiral circle drawn with one thick brush stroke, with five round petal loops around the outside, like a Japanese teacher's "excellent" mark. Three small sparkles around it.
```

## Differences from the prompt

- Alpi faces the viewer more than in the parts sheet. The body is behind the
  head and the tail is at screen-right. This is the same in all four panels,
  so the rig is posed from this board, not from the parts-sheet view.
- Panel 1 has the head tilted to screen-left; panel 4 has it upright.
- The hanamaru is a five-petal outline around a spiral, at the top right.
