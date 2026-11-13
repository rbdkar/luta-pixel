"""Remove o fundo preto (flood fill a partir da borda), separa corpo x marcas soltas e gera prévias."""
import json
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
D = '/home/claude/work/npc/'
T_BG = 16
meta = json.load(open(D + 'frames_meta.json'))

def clean(cells):
    br = cells.max(2)
    dark = br <= T_BG
    lab, n = ndi.label(dark)  # 4-conectado
    border = set(lab[0, :]) | set(lab[-1, :]) | set(lab[:, 0]) | set(lab[:, -1])
    bg = np.isin(lab, [l for l in border if l != 0])
    opaque = ~bg
    # componentes do que sobrou (8-conectado)
    lab2, n2 = ndi.label(opaque, structure=np.ones((3, 3)))
    sizes = ndi.sum(opaque, lab2, range(1, n2 + 1))
    body = int(np.argmax(sizes)) + 1
    comps = []
    body_mask = lab2 == body
    dist = ndi.distance_transform_edt(~body_mask)
    for i in range(1, n2 + 1):
        if i == body:
            continue
        m = lab2 == i
        col = cells[m].mean(0)
        comps.append(dict(id=i, size=int(m.sum()), dist=float(dist[m].min()), color=col.round().tolist()))
    return opaque, lab2, body, comps

def render(cells, opaque, lab2, body, scale=6, mark_extra=True):
    h, w = opaque.shape
    img = np.zeros((h, w, 3), np.uint8); img[:] = (110, 180, 235)
    img[opaque] = cells[opaque].clip(0, 255).astype(np.uint8)
    im = Image.fromarray(img).resize((w * scale, h * scale), Image.NEAREST)
    if mark_extra:
        d = ImageDraw.Draw(im)
        for i in np.unique(lab2):
            if i in (0, body):
                continue
            ys, xs = np.where(lab2 == i)
            d.rectangle([xs.min() * scale - 1, ys.min() * scale - 1, (xs.max() + 1) * scale, (ys.max() + 1) * scale], outline=(255, 0, 255))
    return im

if __name__ == '__main__':
    report = {}
    for sheet in ['walk', 'hurt', 'down']:
        tiles = []
        for m in meta[sheet]:
            cells = np.load(f"{D}cells_{sheet}_{m['k']:02d}.npy")
            opaque, lab2, body, comps = clean(cells)
            np.save(f"{D}opaque_{sheet}_{m['k']:02d}.npy", opaque)
            np.save(f"{D}lab_{sheet}_{m['k']:02d}.npy", lab2)
            report[f"{sheet}{m['k']:02d}"] = dict(body=body, comps=comps)
            tiles.append(render(cells, opaque, lab2, body))
        W = max(t.width for t in tiles); H = max(t.height for t in tiles)
        sheet_img = Image.new('RGB', ((W + 12) * 5, (H + 20) * 4), (40, 40, 40))
        d = ImageDraw.Draw(sheet_img)
        for i, t in enumerate(tiles):
            x = (i % 5) * (W + 12); y = (i // 5) * (H + 20)
            sheet_img.paste(t, (x, y + 16 + H - t.height))
            d.text((x + 2, y + 2), f'{sheet} {i}', fill=(255, 255, 0))
        sheet_img.save(f'{D}review_{sheet}.png')
        print(sheet, sheet_img.size)
    json.dump(report, open(D + 'comps.json', 'w'), indent=0)
    for k, v in report.items():
        if v['comps']:
            print(k, [(c['size'], round(c['dist'], 1), [int(x) for x in c['color']]) for c in v['comps']])
