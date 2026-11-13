import os
from PIL import Image
D = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/domains/'
VW, VH = 300, 168
FLOOR_Y = 160
CAM_Y = FLOOR_Y - VH * 0.86
MAPW = 512
def compose(name, camx):
    view = Image.new('RGBA', (VW, VH), (0, 0, 0, 255))
    far = Image.open(D + name + '_far.png').convert('RGBA')
    mid = Image.open(D + name + '_mid.png').convert('RGBA')
    flo = Image.open(D + name + '_floor.png').convert('RGBA')
    for img, f in ((far, 0.2), (mid, 0.55)):
        midx = (MAPW - VW) / 2
        shift = (camx - midx) * (1 - f)
        x = round((MAPW - img.width) / 2 + shift)
        y = round(FLOOR_Y - img.height)
        view.alpha_composite(img, (int(x - camx), int(y - CAM_Y)))
    x = round((MAPW - flo.width) / 2)
    view.alpha_composite(flo, (int(x - camx), int(FLOOR_Y - CAM_Y)))
    return view
names = ['hood', 'kid', 'glasses', 'brasa', 'gelida', 'trovao']
sheet = Image.new('RGBA', (VW * 2 + 6, (VH + 4) * 3), (40, 40, 40, 255))
for i, n in enumerate(names):
    v = compose(n, (MAPW - VW) / 2)
    sheet.alpha_composite(v, ((i % 2) * (VW + 6), (i // 2) * (VH + 4)))
sheet = sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST)
sheet.save(os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/domains.png')
# extremos da câmera para checar cobertura
ext = Image.new('RGBA', (VW * 2 + 6, (VH + 4) * 6), (255, 0, 255, 255))
for i, n in enumerate(names):
    for j, camx in enumerate((0, MAPW - VW)):
        v = compose(n, camx)
        ext.alpha_composite(v, (j * (VW + 6), i * (VH + 4)))
ext.save(os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/domains_edges.png')
