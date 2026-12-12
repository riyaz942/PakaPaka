"""pose-comparison.jpg: each storyboard panel above its render, native scale.

python3 compare_poses_v2.py <dir with 15.png 29.png 44.png 119.png> [--overlay out.png]
Panels are cut on the same stage window as the build (stage x = board x - OFF).
--overlay also writes the render over a faded board, to tune poses.
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from cut_parts_v2 import OFF  # noqa: E402

W, H = 640, 724
POSES = [(15, 'Ready (crouch)'), (29, 'Hop'), (44, 'Land'), (119, 'Hanamaru (final)')]


def panel(board, k):
    tile = Image.new('RGB', (W, H), 'white')
    x0 = OFF[k]
    # Only this panel's own drawing: blank the neighbouring panels' columns.
    lo, hi = [(0, 470), (490, 990), (990, 1530), (1540, 2172)][k]
    crop = board.crop((max(x0, lo), 0, min(x0 + W, hi), H))
    tile.paste(crop, (max(x0, lo) - x0, 0))
    return tile


def main():
    frames = Path(sys.argv[1])
    board = Image.open(HERE / 'storyboard.png').convert('RGB')
    sheet = Image.new('RGB', (W * 4, H * 2 + 40), '#f8f3ed')
    draw = ImageDraw.Draw(sheet)
    overlay = Image.new('RGB', (W * 4, H), 'white')
    for k, (frame, name) in enumerate(POSES):
        board_tile = panel(board, k)
        sheet.paste(board_tile, (k * W, 0))
        render = Image.open(frames / f'{frame}.png').convert('RGBA')
        tile = Image.new('RGBA', (W, H), '#fffdf9')
        tile.alpha_composite(render)
        sheet.paste(tile.convert('RGB'), (k * W, H + 40))
        draw.text((k * W + 14, H + 14), f'Panel {k + 1} {name} / render frame {frame} / native scale', fill='#281509')
        faded = Image.blend(board_tile, Image.new('RGB', (W, H), 'white'), .55).convert('RGBA')
        ghost = render.copy()
        ghost.putalpha(render.getchannel('A').point(lambda v: v * 6 // 10))
        faded.alpha_composite(ghost)
        overlay.paste(faded.convert('RGB'), (k * W, 0))
    for x in range(1, 4):
        draw.line((x * W, 0, x * W, sheet.height), fill='#d9cfc5', width=2)
    sheet.save(HERE / 'pose-comparison.jpg', quality=90)
    if '--overlay' in sys.argv:
        overlay.save(sys.argv[sys.argv.index('--overlay') + 1])
    print('wrote pose-comparison.jpg')


if __name__ == '__main__':
    main()
