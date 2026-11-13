"""Extrai os quadros das 3 folhas do NPC (fundo preto, JPG) para a grade de pixels real."""
import sys, json
sys.path.insert(0, '/home/claude/tools')
from grid import edge_profile, fit_lines
from PIL import Image
import numpy as np
from scipy import ndimage as ndi

D = '/home/claude/work/npc/'

def frame_boxes(a):
    mx = a.max(2)
    mask = mx > 28
    lab, n = ndi.label(ndi.binary_dilation(mask, iterations=8))
    H, W = mx.shape
    cells = {}
    for i, s in enumerate(ndi.find_objects(lab)):
        ys, xs = s
        area = (lab[s] == i + 1).sum()
        if area < 150:
            continue
        cy = (ys.start + ys.stop) / 2; cx = (xs.start + xs.stop) / 2
        key = (int(cy // (H / 4)), int(cx // (W / 5)))
        b = cells.get(key)
        box = [ys.start, ys.stop, xs.start, xs.stop]
        cells[key] = box if b is None else [min(b[0], box[0]), max(b[1], box[1]), min(b[2], box[2]), max(b[3], box[3])]
    return [cells[k] for k in sorted(cells)]

def sample(a, xs, ys, inset=1):
    out = np.zeros((len(ys) - 1, len(xs) - 1, 3))
    for j in range(len(ys) - 1):
        y0, y1 = ys[j], ys[j + 1]
        if y1 - y0 > 2 * inset + 1: y0, y1 = y0 + inset, y1 - inset
        for i in range(len(xs) - 1):
            x0, x1 = xs[i], xs[i + 1]
            if x1 - x0 > 2 * inset + 1: x0, x1 = x0 + inset, x1 - inset
            out[j, i] = np.median(a[y0:y1, x0:x1].reshape(-1, 3), axis=0)
    return out

def extract(sheet, pitch):
    a = np.array(Image.open(D + sheet + '.jpg').convert('RGB')).astype(float)
    frames = []
    for k, (y0, y1, x0, x1) in enumerate(frame_boxes(a)):
        m = 10
        y0, x0 = max(0, y0 - m), max(0, x0 - m)
        y1, x1 = min(a.shape[0], y1 + m), min(a.shape[1], x1 + m)
        crop = a[y0:y1, x0:x1]
        xs = fit_lines(edge_profile(crop, 1), pitch=pitch, gmin=4, gmax=8)
        ys = fit_lines(edge_profile(crop, 0), pitch=pitch, gmin=4, gmax=8)
        cells = sample(crop, xs, ys)
        frames.append(dict(k=k, box=[int(y0), int(y1), int(x0), int(x1)], cells=cells,
                           gx=np.bincount(np.diff(xs)).tolist(), gy=np.bincount(np.diff(ys)).tolist()))
    return frames

if __name__ == '__main__':
    allf = {}
    for sheet, pitch in [('walk', 5.9), ('hurt', 5.85), ('down', 5.45)]:
        fr = extract(sheet, pitch)
        print(sheet, len(fr), 'quadros; tamanhos (h,w):', [f['cells'].shape[:2] for f in fr][:6], '...')
        for f in fr:
            np.save(f"{D}cells_{sheet}_{f['k']:02d}.npy", f['cells'])
        allf[sheet] = [dict(k=f['k'], box=f['box'], gx=f['gx'], gy=f['gy']) for f in fr]
    json.dump(allf, open(D + 'frames_meta.json', 'w'))
    # distribuição de brilho das células (para escolher o limiar do fundo)
    br = np.concatenate([np.load(f"{D}cells_{s}_{m['k']:02d}.npy").max(2).ravel() for s in allf for m in allf[s]])
    h = np.histogram(br, bins=[0, 3, 6, 9, 12, 15, 18, 21, 24, 27, 30, 35, 40, 50, 256])
    print('brilho das células:', list(zip(h[1][:-1].astype(int).tolist(), h[0].tolist())))
