"""Re-pixeliza as folhas do encapuzado numa escala comum ao jogo (fundo já transparente)."""
import sys, json
sys.path.insert(0, '/home/claude/tools')
from grid import edge_profile, fit_lines
from PIL import Image
import numpy as np
D = '/home/claude/work/hood/'
PITCH = {'walk': 8.4, 'fight': 8.4 * 0.85}

def cells_of(sheet):
    a = np.array(Image.open(D + sheet + '.png')).astype(float)
    H, W = a.shape[:2]
    out = []
    for r in range(3):
        for c in range(8):
            y0, y1 = int(r * H / 3), int((r + 1) * H / 3)
            x0, x1 = int(c * W / 8), int((c + 1) * W / 8)
            out.append((a[y0:y1, x0:x1], (y0, x0)))
    return out

def extract_frame(f, pitch, dark_keep=0.42):
    al = f[..., 3] > 24
    rows = np.where(al.any(1))[0]; cols = np.where(al.any(0))[0]
    m = 6
    y0, y1 = max(0, rows[0] - m), min(f.shape[0], rows[-1] + m + 1)
    x0, x1 = max(0, cols[0] - m), min(f.shape[1], cols[-1] + m + 1)
    crop = f[y0:y1, x0:x1]
    alpha = crop[..., 3:4] / 255.
    comp = np.concatenate([crop[..., :3] * alpha, crop[..., 3:4]], axis=2)
    g0 = max(3, int(pitch) - 2); g1 = int(pitch) + 3
    xs = fit_lines(edge_profile(comp, 1), pitch=pitch, gmin=g0, gmax=g1)
    ys = fit_lines(edge_profile(comp, 0), pitch=pitch, gmin=g0, gmax=g1)
    h, w = len(ys) - 1, len(xs) - 1
    rgb = np.zeros((h, w, 3)); cov = np.zeros((h, w)); dark = np.zeros((h, w))
    for j in range(h):
        for i in range(w):
            blk = crop[ys[j]:ys[j + 1], xs[i]:xs[i + 1]].reshape(-1, 4)
            a = blk[:, 3]
            cov[j, i] = (a > 128).mean()
            op = blk[a > 128][:, :3]
            if len(op):
                lum = op @ [0.3, 0.55, 0.15]
                dark[j, i] = (lum < 38).mean()
                rgb[j, i] = np.median(op, axis=0)
                if dark[j, i] >= dark_keep:      # preserva linhas de contorno finas
                    rgb[j, i] = np.median(op[lum < 38], axis=0)
    return rgb, cov, dark

if __name__ == '__main__':
    meta = {}
    for sheet in ['walk', 'fight']:
        meta[sheet] = []
        for k, (f, origin) in enumerate(cells_of(sheet)):
            rgb, cov, dark = extract_frame(f, PITCH[sheet])
            np.save(f'{D}rgb_{sheet}_{k:02d}.npy', rgb); np.save(f'{D}cov_{sheet}_{k:02d}.npy', cov)
            meta[sheet].append(dict(k=k, shape=list(rgb.shape[:2])))
        print(sheet, [m['shape'] for m in meta[sheet]][:8])
    json.dump(meta, open(D + 'meta.json', 'w'))
