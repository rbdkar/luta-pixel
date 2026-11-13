import sys, json
sys.path.insert(0, '/home/claude/tools')
from npc_pipeline import *
meta = json.load(open(D + 'frames_meta.json'))
# paleta comum a todos os quadros
samples = []
masks = {}
for sheet in ['walk', 'hurt', 'down']:
    for m in meta[sheet]:
        cells = load_cells(sheet, m['k'])
        op = base_mask(cells)
        masks[(sheet, m['k'])] = op
        samples.append(cells[op])
pal = fit_palette(np.concatenate(samples), K=24)
np.save(D + 'palette.npy', pal)
def sheet_review(sheet, policy, path, mark_removed=True, scale=5):
    tiles = []
    for m in meta[sheet]:
        cells = load_cells(sheet, m['k'])
        op = masks[(sheet, m['k'])]
        keep = keep_mask(cells, op, policy)
        f = finalize(cells, keep, pal)
        img = Image.new('RGBA', (f.shape[1], f.shape[0]), (110, 180, 235, 255))
        img.alpha_composite(Image.fromarray(f))
        img = img.resize((f.shape[1] * scale, f.shape[0] * scale), Image.NEAREST)
        if mark_removed:
            dr = ImageDraw.Draw(img)
            rem = op & ~keep
            lab, n = ndi.label(rem, structure=np.ones((3, 3)))
            for s in ndi.find_objects(lab):
                ys, xs = s
                dr.rectangle([(xs.start + 1) * scale, (ys.start + 1) * scale, (xs.stop + 1) * scale, (ys.stop + 1) * scale], outline=(255, 0, 255, 255))
        tiles.append(img)
    W = max(t.width for t in tiles); H = max(t.height for t in tiles)
    out = Image.new('RGB', ((W + 8) * 5, (H + 16) * 4), (40, 40, 40))
    dr = ImageDraw.Draw(out)
    for i, t in enumerate(tiles):
        x = (i % 5) * (W + 8); y = (i // 5) * (H + 16)
        out.paste(t, (x, y + 14 + H - t.height)); dr.text((x + 2, y + 1), f'{sheet} {i}', fill=(255, 255, 0))
    out.save(path)
    return out.size
print(sheet_review('walk', 'body', D + 'rev2_walk.png'))
print(sheet_review('hurt', 'red', D + 'rev2_hurt.png'))
print(sheet_review('down', 'body', D + 'rev2_down.png'))
