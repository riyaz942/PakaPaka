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
thumbs = [im.resize((400, 362), Image.Resampling.LANCZOS) for im in frames]
samples = Image.new('RGB', (400, 362 * 8), '#fff8f2')
for j, t in enumerate((0, 12, 30, 41, 51, 63, 88, 119)):
    samples.paste(thumbs[t], (0, j * 362), thumbs[t].getchannel('A'))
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

# Compare native-size poses on the original camera and ground line.
from PIL import ImageDraw
board = Image.open(folder / 'storyboard.png').convert('RGB')
comparison = Image.new('RGB', (2172, 1500), '#f8f3ed')
draw = ImageDraw.Draw(comparison)
# Offsets are travel(frame) in build_lesson.py: the actor's x position on the stage.
for j, (frame, offset, name) in enumerate(((12, -111, 'Run'), (30, 120, 'Crouch'),
                                          (51, 120, 'Hop'), (119, 120, 'Final'))):
    comparison.paste(board.crop((543*j, 0, 543*(j+1), 724)), (j*543, 0))
    tile = Image.new('RGBA', (543, 724), '#fffdf9')
    tile.alpha_composite(frames[frame].crop((offset, 0, offset+543, 724)))
    comparison.paste(tile.convert('RGB'), (j*543, 776))
    draw.text((j*543+14, 742), f'{name} / actual render frame {frame} / native scale', fill='#281509')
comparison.save(folder / 'pose-comparison.jpg', quality=92)
