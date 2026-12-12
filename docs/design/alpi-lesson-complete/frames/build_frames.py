"""Build the frame-by-frame Lesson Complete clip from the Gemini sheets.

Cuts the cells, makes the outside background transparent, lines every frame
up on its floor shadow, and writes a play-once animated WebP, a looping
preview GIF on white, the last frame as a still, and a contact sheet on a
dark background for checking edges.
"""

from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = Path(__file__).parent
COLS, ROWS, CELL_W, CELL_H = 4, 2, 624, 832
FPS = 24
OUT_H = 480

# Drawing in each cell, left to right, top to bottom. x.5 is the in-between
# after drawing x. None: empty or unused cell.
SHEETS = {
    1: [1, 2, 3, 4, 5, 6, 7, 8],
    2: [9, 10, 11, 12, 13, 14, 15, 16],
    3: [None, None, None, 4.5, 5.5, 6.5, 7.5, None],  # 1.5-3.5 frowned: redrawn in sheet 5
    4: [9.5, None, 11.5, 12.5, 13.5, 14.5, 15.5, None],  # 10.5 copied 10: redrawn in sheet 6; cell 8 off-story
    5: [1.5, None, 3.5, 8.5, None, None, None, None],  # 2.5 copied 2: redrawn in sheet 6
    6: [8.75, 11.25, 11.75, None, 10.5, None, None, 2.5],  # unused: 12.75 copies 13, 8.25 copies 8, 5.75 off the path
    # Sheets 7-9 (pairs-7/8/9.png): halfway drawings. Only the ones kept passed a check against their pair:
    # a copy of A or B, or a detour (A->mid->B moving much more than A->B), is None.
    7: [None, 2.25, None, None, None, None, 5.75, None],
    8: [None, 8.625, None, None, 9.75, None, 10.75, None],
    9: [11.375, None, 11.875, 12.25, None, None, None, None],
}
# Sheets 6-9 came out at 2720x1530 and draw Alpi 5-7% smaller.
SCALE = {6: 1.05, 7: 1.07, 8: 1.07, 9: 1.03}

# (drawing, frames at 24 fps). One frame where the step to the next drawing is 12 px or more, else two.
# Holds: 7 (surprise), 8 and 13 (squash, land) and 16 (final pose).
TIMELINE = [
    (1, 2), (1.5, 1), (2, 2), (2.25, 2), (2.5, 2), (3, 1), (3.5, 2), (4, 2), (4.5, 1), (5, 1),
    (5.5, 1), (5.75, 1), (6, 2), (6.5, 2), (7, 8), (7.5, 1), (8, 3), (8.5, 1), (8.625, 1),
    (8.75, 1), (9, 2), (9.5, 1), (9.75, 2), (10, 2), (10.5, 1), (10.75, 1), (11, 1), (11.25, 1),
    (11.375, 2), (11.5, 1), (11.75, 1), (11.875, 2), (12, 1), (12.25, 1), (12.5, 1), (13, 3),
    (13.5, 1), (14, 2), (14.5, 1), (15, 2), (15.5, 2), (16, 24),
]


def cells():
    for n, drawings in SHEETS.items():
        sheet = Image.open(HERE / "sheets" / f"sheet-{n}.png").convert("RGB")
        w, h = sheet.width // COLS, sheet.height // ROWS
        s = SCALE.get(n, 1)
        for i, d in enumerate(drawings):
            if d is not None:
                r, c = divmod(i, COLS)
                cell = sheet.crop((c * w, r * h, (c + 1) * w, (r + 1) * h)).resize((round(w * s), round(h * s)), Image.LANCZOS)
                canvas = Image.new("RGB", (CELL_W, CELL_H), "white")
                canvas.paste(cell, ((CELL_W - cell.width) // 2, (CELL_H - cell.height) // 2))
                cell = np.asarray(canvas)
                assert min(cell[[0, -1]].min(), cell[:, [0, -1]].min()) > 200, f"drawing {d} touches the cell edge"
                yield d, cell


def cut_out(rgb):
    """RGBA: white-to-alpha outside the outline, solid inside it."""
    f = rgb.astype(float)
    lab, _ = nd.label(f.min(axis=2) > 100)
    edge = np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])
    outside = np.isin(lab, edge[edge > 0])
    alpha = (255 - f.min(axis=2)) / 255
    alpha[alpha < 0.04] = 0  # paper noise in the white background
    a = np.where(outside, alpha, 1.0)
    safe = np.maximum(a, 1e-6)[..., None]
    color = np.where(outside[..., None], 255 - (255 - f) / safe, f)
    out = np.dstack([np.clip(color, 0, 255), a * 255]).round().astype(np.uint8)
    return out, outside, alpha


def shadow_blob(outside, alpha):
    """Mask of the widest faint blob in the lower half: the floor shadow."""
    faint = outside & (alpha > 0.04) & (alpha < 0.6)  # Gemini shadows range from 0.13 to 0.37
    faint[: CELL_H // 2] = False
    lab, k = nd.label(faint)
    assert k, "no floor shadow found"
    boxes = nd.find_objects(lab)
    i = max(range(k), key=lambda j: boxes[j][1].stop - boxes[j][1].start)
    return lab == i + 1


def shadow_centre(outside, alpha):
    ys, xs = np.nonzero(shadow_blob(outside, alpha))
    return ys.mean(), xs.mean()


SHADOW_ALPHA = 0.135  # typical shadow strength of sheets 1-2; sheets 8-9 draw it darker


def even_shadow(rgba, outside, alpha):
    """Scale the shadow's opacity to SHADOW_ALPHA so it does not flicker between drawings."""
    blob = shadow_blob(outside, alpha)
    rgba[..., 3][blob] = np.round(rgba[..., 3][blob] * SHADOW_ALPHA / np.median(alpha[blob])).astype(np.uint8)


def main():
    frames = {}
    for d, rgb in cells():
        rgba, outside, alpha = cut_out(rgb)
        centre = shadow_centre(outside, alpha)
        even_shadow(rgba, outside, alpha)
        frames[d] = (rgba, centre)

    # Shift every frame so its shadow centre lands on the average one.
    cy = np.mean([s[0] for _, s in frames.values()])
    cx = np.mean([s[1] for _, s in frames.values()])
    pad = 80
    canvases = {}
    for d, (rgba, (sy, sx)) in sorted(frames.items()):
        canvas = Image.new("RGBA", (CELL_W + 2 * pad, CELL_H + 2 * pad))
        canvas.paste(Image.fromarray(rgba), (pad + round(cx - sx), pad + round(cy - sy)))
        canvases[d] = canvas

    # Crop all frames to the union of their visible pixels.
    boxes = [c.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox() for c in canvases.values()]
    box = (min(b[0] for b in boxes) - 4, min(b[1] for b in boxes) - 4,
           max(b[2] for b in boxes) + 4, max(b[3] for b in boxes) + 4)
    # 2x the 240 pt display height in MascotCelebration.
    size = (round((box[2] - box[0]) * OUT_H / (box[3] - box[1])), OUT_H)
    canvases = {d: c.crop(box).resize(size, Image.LANCZOS) for d, c in canvases.items()}
    for i, c in canvases.items():
        a = c.getchannel("A")
        corners = [a.getpixel(p) for p in ((0, 0), (c.width - 1, 0), (0, c.height - 1), (c.width - 1, c.height - 1))]
        assert max(corners) == 0, f"frame {i}: background not removed"

    seq = [canvases[d] for d, _ in TIMELINE]
    ends = np.cumsum([n for _, n in TIMELINE]) * 1000 / FPS
    durations = np.diff(np.r_[0, ends.round()]).astype(int).tolist()

    seq[0].save(HERE / "alpi-lesson-complete.webp", save_all=True, append_images=seq[1:],
                duration=durations, loop=1, quality=80, method=6)
    seq[-1].save(HERE / "alpi-lesson-complete.png", optimize=True)

    def on(bg, im):
        base = Image.new("RGBA", im.size, bg)
        return Image.alpha_composite(base, im).convert("RGB")

    gif = [on("white", im) for im in seq]
    gif_durations = durations[:-1] + [1500]  # pause before the preview loops
    gif[0].save(HERE / "preview.gif", save_all=True, append_images=gif[1:],
                duration=gif_durations, loop=0, optimize=True)

    w, h = size
    rows = -(-len(canvases) // 8)
    sheet = Image.new("RGB", (w * 8, h * rows), "#1c1b22")
    for i, (d, im) in enumerate(canvases.items()):
        sheet.paste(on("#1c1b22", im), ((i % 8) * w, (i // 8) * h))
        ImageDraw.Draw(sheet).text(((i % 8) * w + 8, (i // 8) * h + 8), f"{d:g}", fill="white", font_size=28)
    sheet.save(HERE / "contact.png", optimize=True)

    size = (HERE / "alpi-lesson-complete.webp").stat().st_size
    print(f"frame {w}x{h}, {sum(n for _, n in TIMELINE) / FPS:.2f} s, webp {size:,} bytes")


if __name__ == "__main__":
    main()
