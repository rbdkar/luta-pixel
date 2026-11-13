"""Caixa de madeira 16x16 (inteira e rachada) para quebrar com socos."""
import numpy as np
from PIL import Image
P = {
    'o': (46, 26, 18),     # contorno
    'd': (107, 63, 34),    # madeira escura
    'm': (148, 89, 47),    # madeira média
    'l': (184, 118, 61),   # madeira clara
    'h': (215, 153, 90),   # brilho
    'n': (233, 211, 176),  # prego
    'x': (74, 42, 24),     # rachadura/sombra interna
}
CRATE = """
oooooooooooooooo
ohhhhhhhhhhhhhmo
ohnmmmmmmmmmmnmo
ohmxxxxxxxxxxmdo
ohmxllllllhhmmdo
ohmxlllllhhmxmdo
ohmxddddhhmxdmdo
ohmxlllhhmxllmdo
ohmxllhhmxlllmdo
ohmxdhhmxddddmdo
ohmxhhmxlllllmdo
ohmxhmxllllllmdo
ohmxmxlllllllmdo
ohnmmmmmmmmmmnmo
ommddddddddddddo
oooooooooooooooo
"""
CRACK = [  # (linha, coluna, cor) — rachaduras sobre a caixa inteira
    (4, 6, 'o'), (5, 6, 'o'), (6, 7, 'o'), (7, 7, 'o'), (8, 6, 'o'), (9, 6, 'x'),
    (5, 5, 'x'), (7, 8, 'x'),
    (8, 10, 'o'), (9, 11, 'o'), (10, 11, 'o'), (11, 10, 'o'), (12, 10, 'x'), (10, 12, 'x'),
    (2, 9, 'o'), (3, 9, 'o'), (1, 9, 'd'),
]
def grid(s):
    return [list(r) for r in s.strip().splitlines()]
def to_img(g):
    a = np.zeros((16, 16, 3), np.uint8)
    for r, row in enumerate(g):
        for c, ch in enumerate(row):
            a[r, c] = P[ch]
    return Image.fromarray(a)
g = grid(CRATE)
assert len(g) == 16 and all(len(r) == 16 for r in g)
cr = [r[:] for r in g]
for r, c, ch in CRACK:
    cr[r][c] = ch
import os
os.makedirs('/home/claude/work/punch', exist_ok=True)
to_img(g).save('/home/claude/work/punch/crate.png')
to_img(cr).save('/home/claude/work/punch/crate_cracked.png')
# prévia: caixas sobre a grama, com o tile de chão ao lado
ga = Image.open(os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/tiles/grass_a.png').convert('RGB')
gb = Image.open(os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/tiles/grass_b.png').convert('RGB')
da = Image.open(os.environ.get('LUTA_ROOT', '/home/claude/game') + '/assets/tiles/dirt_a.png').convert('RGB')
prev = Image.new('RGB', (16 * 6, 16 * 4), (110, 180, 235))
for i in range(6):
    prev.paste(ga if i % 2 else gb, (i * 16, 32)); prev.paste(da, (i * 16, 48))
prev.paste(to_img(g), (16, 16)); prev.paste(to_img(g), (16, 0)); prev.paste(to_img(cr), (48, 16)); prev.paste(to_img(g), (64, 16))
prev.resize((prev.width * 8, prev.height * 8), Image.NEAREST).save('/home/claude/work/punch/crate_preview.png')
print('ok')
