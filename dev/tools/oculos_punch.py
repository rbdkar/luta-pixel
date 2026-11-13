"""Soco esticado do Óculos: parte do quadro hurt5 (punho à frente do peito) e estica o braço."""
import numpy as np
from PIL import Image
C = {'j': (161, 93, 68), 'i': (143, 80, 58), 'e': (126, 70, 51), 'd': (109, 59, 42), 'k': (16, 12, 14), '.': None}
def cross_extend(base):
    h, w = base.shape[:2]
    f = np.zeros((h, w + 9, 4), np.uint8)
    f[:, :w] = base
    rows = {
        18: "kkkkkkkkkkkkk.",
        19: "jjjjjjjjjjjjek",
        20: "iiiiiiiiijjjdk",
        21: "kkkkkkkkkddddk",
        22: ".........kkkk.",
    }
    for r, s in rows.items():
        for i, ch in enumerate(s):
            c = 15 + i
            if ch == '.':
                if r == 22 and c <= 23:
                    f[r, c] = 0
                continue
            f[r, c, :3] = C[ch]
            f[r, c, 3] = 255
    return f
if __name__ == '__main__':
    base = np.load('/home/claude/work/npc/hurt5_final.npy')
    f = cross_extend(base)
    np.save('/home/claude/work/npc/cross_extend.npy', f)
    img = Image.new('RGBA', (f.shape[1] * 2 + 6, f.shape[0]), (110, 180, 235, 255))
    img.alpha_composite(Image.fromarray(base), (0, 0))
    img.alpha_composite(Image.fromarray(f), (base.shape[1] + 6, 0))
    img.resize((img.width * 10, img.height * 10), Image.NEAREST).save('/home/claude/work/npc/cross_extend_preview.png')
    print(f.shape)
