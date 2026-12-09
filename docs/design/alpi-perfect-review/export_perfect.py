"""Export the reduced-motion still (last frame) and a single-play GIF."""
from pathlib import Path
import sys
from PIL import Image, GifImagePlugin

FRAMES = 132
folder = Path(__file__).resolve().parent
source = Path(sys.argv[1])
frames = [Image.open(source / f'{t}.png').convert('RGBA') for t in range(FRAMES)]
# The final star-raised pose is the still, so the clip must end on Alpi.
still = frames[-1]
assert still.getchannel('A').getbbox(), 'last frame is empty'
still.crop(still.getchannel('A').getbbox()).save(folder / 'alpi-perfect-review.png', optimize=True)

# One adaptive palette for the clip; entry 255 is reserved for transparency.
thumbs = [im.resize((230, 250), Image.Resampling.LANCZOS) for im in frames]
samples = Image.new('RGB', (230, 250 * 8), '#fff8f2')
for j, t in enumerate((0, 12, 46, 70, 77, 90, 104, 131)):
    samples.paste(thumbs[t], (0, j * 250), thumbs[t].getchannel('A'))
palette = samples.quantize(64)
indexed = []
for im in thumbs:
    matte = Image.new('RGB', im.size, '#fff8f2')
    matte.paste(im, mask=im.getchannel('A'))
    p = matte.quantize(palette=palette, dither=Image.Dither.NONE)
    p.paste(255, mask=im.getchannel('A').point(lambda v: 255 if v < 128 else 0))
    indexed.append(p)
durations = [(round((t + 1) * 100 / 30) - round(t * 100 / 30)) * 10 for t in range(FRAMES)]
# Write each frame descriptor explicitly, as for Daily Welcome; no loop extension = single play.
options = {'transparency': 255, 'background': 255, 'disposal': 2, 'optimize': False}
palette_bytes = palette.getpalette()[:64 * 3] + [0, 0, 0] * (256 - 64)
out = folder / 'alpi-perfect-review.gif'
with out.open('wb') as stream:
    indexed[0].putpalette(palette_bytes)
    header, _ = GifImagePlugin.getheader(indexed[0], info=options)
    stream.writelines(header)
    for frame, duration in zip(indexed, durations):
        bbox = frame.point(lambda i: 0 if i == 255 else 255).getbbox() or (0, 0, 1, 1)
        stream.writelines(GifImagePlugin.getdata(frame.crop(bbox), bbox[:2], duration=duration, **options))
    stream.write(b';')
with Image.open(out) as gif:
    assert gif.n_frames == FRAMES and 'loop' not in gif.info
    elapsed = 0
    for t in range(gif.n_frames):
        gif.seek(t)
        elapsed += gif.info['duration']
    assert elapsed == 4400, elapsed
print('Exported still and', FRAMES, 'frame GIF')
