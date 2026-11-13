import sys
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, '/home/claude/tools')
from make_tiles import render
def preview(A, B, C, D, name, s=4, sky=(110, 180, 235)):
    top = 'ABAABABBAABAB'
    rows = [top, 'CDCCDCDDCDCCD', 'DCDDCCDCDCDCC']
    lut = dict(A=A, B=B, C=C, D=D)
    H = 16 * (len(rows) + 1); W = 16 * len(top)
    img = np.zeros((H, W, 3), np.uint8); img[:] = sky
    for r, row in enumerate(rows):
        for c, ch in enumerate(row):
            img[16 * (r + 1):16 * (r + 2), 16 * c:16 * (c + 1)] = render(lut[ch])
    im = Image.fromarray(img).resize((W * s, H * s), Image.NEAREST)
    d = ImageDraw.Draw(im)
    for c, ch in enumerate(top):
        d.text((16 * c * s + 3, 3), ch, fill=(0, 0, 0))
    im.save(name)
if __name__ == '__main__':
    A = np.load('tA.npy'); C = np.load('tC.npy'); D = np.load('tD.npy')
    for k in sys.argv[1:]:
        preview(A, np.load(f'{k}.npy'), C, D, f'prev_{k}.png')
