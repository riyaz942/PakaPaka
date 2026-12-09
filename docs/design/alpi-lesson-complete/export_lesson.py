"""Export the reduced-motion still (last frame) and a single-play GIF."""
from pathlib import Path
import sys
from PIL import Image, GifImagePlugin

FRAMES = 120
folder = Path(__file__).resolve().parent
source = Path(sys.argv[1])
frames = [Image.open(source / f'{t}.png').convert('RGBA') for t in range(FRAMES)]
# The final confident raised-hoof pose is the still, so the clip must end on Alpi.
still = frames[-1]
assert still.getchannel('A').getbbox(), 'last frame is empty'
still.crop(still.getchannel('A').getbbox()).save(folder / 'alpi-lesson-complete.png', optimize=True)

# One adaptive palette for the clip; entry 255 is reserved for transparency.
thumbs = [im.resize((400, 300), Image.Resampling.LANCZOS) for im in frames]
samples = Image.new('RGB', (400, 300 * 8), '#fff8f2')
for j, t in enumerate((0, 9, 30, 48, 59, 78, 88, 119)):
    samples.paste(thumbs[t], (0, j * 300), thumbs[t].getchannel('A'))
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
out = folder / 'alpi-lesson-complete.gif'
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
    assert elapsed == 4000, elapsed
print('Exported still and', FRAMES, 'frame GIF')

# Compare poses at one scale (board × .75), on a shared ground line.
from PIL import ImageDraw
board = Image.open(folder / 'storyboard.png').convert('RGB')
comparison = Image.new('RGB', (1720, 1120), '#f5eee8')
draw = ImageDraw.Draw(comparison)
for j, (frame, cx, name) in enumerate(((9, 254.267, 'Run'), (30, 449.918, 'Crouch'),
                                      (48, 450, 'Hop'), (119, 450, 'Final'))):
    panel = board.crop((543*j, 0, 543*(j+1), 724)).resize((407, 543), Image.Resampling.LANCZOS)
    comparison.paste(panel, (j*430+11, 17))
    tile = Image.new('RGBA', (430, 543), '#fff8f2')
    tile.alpha_composite(frames[frame], (round(215-cx), -62))
    comparison.paste(tile.convert('RGB'), (j*430, 577))
    draw.text((j*430+14, 560), f'{name} / rendered frame {frame}', fill='#281509')
    draw.line((j*430, 1065, (j+1)*430, 1065), fill='#ddc8b9', width=1)
comparison.save(folder / 'pose-comparison.jpg', quality=90)
