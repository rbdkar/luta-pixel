import sys, json
sys.path.insert(0, '/home/claude/tools')
from grid import *
from PIL import Image
import numpy as np
from scipy import ndimage as ndi

im = np.array(Image.open('sheet.png'))
a = im.astype(float); al = a[..., 3:4] / 255.
comp = np.concatenate([a[..., :3] * al, a[..., 3:4]], axis=2)
mask = im[..., 3] > 128
lab, n = ndi.label(ndi.binary_dilation(mask, iterations=6))
boxes = []
for i, s in enumerate(ndi.find_objects(lab)):
    ys, xs = s
    if (lab[s] == i + 1).sum() > 500:
        boxes.append((ys.start, ys.stop, xs.start, xs.stop))
boxes.sort(key=lambda b: (round(b[0] / 200), b[2]))
frames = []
info = []
for k, (y0, y1, x0, x1) in enumerate(boxes):
    f = comp[y0:y1, x0:x1]
    xs = fit_lines(edge_profile(f, 1)); ys = fit_lines(edge_profile(f, 0))
    cells = sample_cells(im[y0:y1, x0:x1], xs, ys)
    # recorta para o conteúdo opaco
    op = cells[..., 3] > 0
    rr = np.where(op.any(1))[0]; cc = np.where(op.any(0))[0]
    cells = cells[rr[0]:rr[-1] + 1, cc[0]:cc[-1] + 1]
    frames.append(cells)
    info.append(dict(k=k, box=(y0, y1, x0, x1), size=cells.shape[:2], gx=np.diff(xs).tolist(), gy=np.diff(ys).tolist()))
    Image.fromarray(cells).save(f'raw_frame_{k:02d}.png')
for d in info:
    print(d['k'], 'size(h,w)=', d['size'], 'gx', sorted(set(d['gx'])), 'gy', sorted(set(d['gy'])))
# folha de contato: original reduzido x? vs recuperado
cell = 36
sheet = Image.new('RGBA', (cell * 4, cell * 4), (255, 0, 255, 255))
for k, f in enumerate(frames):
    img = Image.fromarray(f)
    ox = (k % 4) * cell + (cell - img.width) // 2
    oy = (k // 4) * cell + (cell - img.height)  # alinhado pelo pé
    sheet.alpha_composite(img, (ox, oy - 2))
sheet.resize((sheet.width * 6, sheet.height * 6), Image.NEAREST).save('contact_recovered.png')
