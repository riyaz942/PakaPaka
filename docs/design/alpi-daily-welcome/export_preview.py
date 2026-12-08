"""Export full-size inspection frames, exact cropped still and a single-play GIF."""
from pathlib import Path
import shutil
import sys
from PIL import Image, ImageDraw, GifImagePlugin

folder = Path(__file__).resolve().parent
source = Path(sys.argv[1])
checks = folder/'check-frames'
checks.mkdir(exist_ok=True)
for t in (0,12,27,42,62,74):
    shutil.copyfile(source/f'{t}.png',checks/f'frame-{t:02}.png')
still = Image.open(source/'42.png').convert('RGBA')
still.crop(still.getchannel('A').getbbox()).save(folder/'alpi-daily-welcome.png',optimize=True)
assert Image.open(source/'74.png').convert('RGBA').getchannel('A').getbbox() is None

# Show the drawings at a common scale. Match the stage origin and the
# storyboard baseline rather than fitting each character to an arbitrary box.
ref = Image.open(folder/'storyboard.png').convert('RGB')
ref.thumbnail((1100,367),Image.Resampling.LANCZOS)
comparison = Image.new('RGB',(1200,735),'white')
labels = ImageDraw.Draw(comparison)
labels.text((12,8),'Storyboard',fill='#43291b',font_size=17)
labels.text((12,358),'Revised animation',fill='#43291b',font_size=17)
views = [
    # Frame, sheet centre, panel limits, stage centre and scale at that frame
    (12,130,(0,267),(1230,655),(2.10,2.07)),
    (27,390,(270,533),(784,706),(2.08,2.08)),
    (42,685,(534,799),(802,706),(2.08,2.08)),
    (62,965,(800,1100),(941,689),(2.08,2.08)),
]
for col,(frame,centre,(lo,hi),(cx,cy),(sx,sy)) in enumerate(views):
    left=col*300
    if frame==62:
        centre-=15
        cx-=15*sx
    comparison.paste(ref.crop((lo,19,hi,339)),(left+150+lo-centre,32))
    rendered=Image.open(source/f'{frame}.png').convert('RGBA')
    view=rendered.transform((300,320),Image.Transform.AFFINE,
        (sx,0,cx-150*sx,0,sy,cy+(19-320)*sy),Image.Resampling.BICUBIC)
    comparison.paste(view,(left,384),view)
    labels.text((left+122,710),f'Frame {frame}',fill='#513b30',font_size=14)
comparison.save(folder/'pose-comparison.jpg',quality=92,subsampling=0)

# Use one adaptive palette for the entire clip and reserve entry 255 for alpha.
thumbs = []
for t in range(75):
    with Image.open(source/f'{t}.png') as im:
        thumbs.append(im.convert('RGBA').resize((480,240),Image.Resampling.LANCZOS))
samples = Image.new('RGB',(480,240*10),'#fff8f2')
for j,t in enumerate((5,12,18,24,27,37,42,54,62,69)):
    samples.paste(thumbs[t],(0,j*240),thumbs[t].getchannel('A'))
palette = samples.quantize(48)
indexed = []
for im in thumbs:
    matte = Image.new('RGB',im.size,'#fff8f2')
    matte.paste(im,mask=im.getchannel('A'))
    p = matte.quantize(palette=palette,dither=Image.Dither.NONE)
    p.paste(255,mask=im.getchannel('A').point(lambda v: 255 if v<128 else 0))
    indexed.append(p)
durations = [(round((t+1)*100/30)-round(t*100/30))*10 for t in range(75)]
# Write every image descriptor explicitly. Pillow's multi-image optimizer
# otherwise drops the empty closing beat when using restore-to-background.
options = {'transparency':255, 'background':255, 'disposal':2, 'optimize':False}
palette_bytes = palette.getpalette()[:48*3] + [0,0,0]*(256-48)
out = folder/'alpi-daily-welcome.gif'
with out.open('wb') as stream:
    indexed[0].putpalette(palette_bytes)
    header,_ = GifImagePlugin.getheader(indexed[0], info=options)
    stream.writelines(header)
    for frame,duration in zip(indexed,durations):
        bbox = frame.point(lambda i: 0 if i==255 else 255).getbbox() or (0,0,1,1)
        stream.writelines(GifImagePlugin.getdata(frame.crop(bbox),bbox[:2],duration=duration,**options))
    stream.write(b';')
with Image.open(out) as gif:
    assert gif.n_frames == 75 and 'loop' not in gif.info
    elapsed = 0
    for t in range(gif.n_frames):
        gif.seek(t)
        elapsed += gif.info['duration']
    assert elapsed == 2500 and gif.convert('RGBA').getbbox() is None
