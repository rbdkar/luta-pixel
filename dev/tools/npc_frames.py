"""Gera os quadros finais (RGBA) do NPC com política de marcas e cortes manuais por quadro."""
import sys, json
sys.path.insert(0, '/home/claude/tools')
from npc_pipeline import *
pal = np.load(D + 'palette.npy')
meta = json.load(open(D + 'frames_meta.json'))

# Cortes manuais: (linha0, linha1, col0, col1) em células do quadro limpo (antes do contorno), inclusivos
CUTS = {}
POLICY = {('down', 1): 'all'}   # quadro do susto: mantém o "!"
def policy_for(sheet, k):
    if (sheet, k) in POLICY:
        return POLICY[(sheet, k)]
    return 'red' if sheet == 'hurt' else 'body'

def frame(sheet, k):
    cells = load_cells(sheet, k)
    op = base_mask(cells)
    keep = keep_mask(cells, op, policy_for(sheet, k))
    for (r0, r1, c0, c1) in CUTS.get((sheet, k), []):
        keep[r0:r1 + 1, c0:c1 + 1] = False
    # depois do corte, remove sobras soltas pequenas
    lab, n = ndi.label(keep, structure=np.ones((3, 3)))
    if n > 1 and policy_for(sheet, k) == 'body':
        sizes = ndi.sum(keep, lab, range(1, n + 1))
        body = int(np.argmax(sizes)) + 1
        dist = ndi.distance_transform_edt(lab != body)
        for i in range(1, n + 1):
            m = lab == i
            if i != body and dist[m].min() > 1.5:
                keep &= ~m
    return crop_alpha(finalize(cells, keep, pal)), cells, keep

def big(f, s=8, bg=(110, 180, 235)):
    img = Image.new('RGBA', (f.shape[1], f.shape[0]), bg + (255,))
    img.alpha_composite(Image.fromarray(f))
    return img.resize((f.shape[1] * s, f.shape[0] * s), Image.NEAREST)

def grid_view(sheet, k, path, s=10):
    cells = load_cells(sheet, k)
    op = base_mask(cells)
    keep = keep_mask(cells, op, policy_for(sheet, k))
    f = finalize(cells, keep, pal)  # sem recorte, para manter coordenadas (+1 de borda)
    img = big(f, s)
    d = ImageDraw.Draw(img)
    for r in range(0, f.shape[0], 5):
        d.line([(0, r * s), (img.width, r * s)], fill=(255, 255, 0, 120))
        d.text((1, r * s + 1), str(r - 1), fill=(255, 255, 0, 255))
    for c in range(0, f.shape[1], 5):
        d.line([(c * s, 0), (c * s, img.height)], fill=(255, 255, 0, 120))
        d.text((c * s + 1, 1), str(c - 1), fill=(255, 255, 0, 255))
    img.save(path)
