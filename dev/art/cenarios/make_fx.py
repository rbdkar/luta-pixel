"""Folhas de faísca de impacto e de poeira (pixel art gerada por código).

  python3 dev/art/cenarios/make_fx.py            gera assets/fx/*.png
  python3 dev/art/cenarios/make_fx.py folha X    também salva em X uma folha ampliada para revisar

Cada folha é uma tira horizontal de quadros do mesmo tamanho. As medidas (quadro, número de
quadros, velocidade) estão na tabela SHEETS daqui e na tabela Game.FX de js/effects.js: mudou uma,
mude a outra. Não há rastro de golpe aqui: só o estalo no ponto do impacto e a poeira no chão.
"""
import math
import os
import sys
import numpy as np
from PIL import Image

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
OUT = os.path.join(ROOT, 'assets', 'fx')


def hexa(c):
    c = c.lstrip('#')
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)


# paletas: do miolo (mais claro) para a borda (mais escura e saturada, que segura a leitura em fundo claro)
PAL = {
    'light': ['#ffffff', '#fff6c2', '#ffd45e', '#f08a28', '#d2501c'],
    'heavy': ['#ffffff', '#fff3a8', '#ffc23c', '#f0701e', '#c23a1a'],
    'special': ['#ffffff', '#ffe1fa', '#ff92e2', '#c653e6', '#6d2bb0'],
    'super': ['#ffffff', '#fff7b8', '#ffd23c', '#ff8a1e', '#e0401a', '#8c1c24'],
    'block': ['#ffffff', '#d4f3ff', '#84d0ff', '#3f8ae6', '#274a9e'],
    'counter': ['#ffffff', '#ffe9a0', '#ff7a3c', '#e02a3a', '#8a1432'],
    'ko': ['#ffffff', '#fffbd6', '#ffe36a', '#ffa530', '#f0501e', '#9c1f22'],
}


def spikes(n, seed, lo=0.55, hi=1.0, width=0.30, jitter=0.5, phase=0.0):
    rng = np.random.RandomState(seed)
    out = []
    for i in range(n):
        a = phase + (i + (rng.rand() - 0.5) * jitter) * 2 * math.pi / n
        out.append((a, lo + (hi - lo) * rng.rand(), width * (0.75 + 0.5 * rng.rand())))
    return out


def profile(th, sp, thin):
    """Comprimento relativo (0..1) da estrela em cada ângulo."""
    s = np.zeros_like(th)
    for a, ln, w in sp:
        d = np.abs((th - a + math.pi) % (2 * math.pi) - math.pi)
        s = np.maximum(s, ln * np.clip(1 - d / (w * thin), 0, 1) ** 0.8)
    return s


def star(size, n, t, sp, pal, R, core=0.3, hollow_at=0.46, ring=False, dots=0, seed=1):
    """Um quadro da estrela de impacto: nasce pequena e branca, estoura em pontas, abre um buraco no
    meio e vira lascas que somem."""
    img = np.zeros((size, size, 4), np.uint8)
    c = size / 2 - 0.5
    yy, xx = np.mgrid[0:size, 0:size]
    dx, dy = xx - c, yy - c
    r = np.hypot(dx, dy)
    th = np.arctan2(dy, dx)
    grow = 1 - (1 - min(1, t * 1.25 + 0.22)) ** 2.4          # estoura rápido
    thin = 1 - 0.55 * t                                      # as pontas afinam
    hollow = 0 if t < hollow_at else ((t - hollow_at) / (1 - hollow_at)) ** 0.7
    s = profile(th, sp, thin)
    k = core * (1 - hollow)                                  # o miolo redondo some com o buraco
    outer = R * grow * (k + (1 - k) * s)
    inner = outer * min(0.93, hollow * 1.05)                 # sobram as pontas, que encolhem
    lit = (r <= outer) & (r >= inner) & (outer > 0.6) & (r >= R * grow * hollow * 0.62)
    # tom: perto do centro mais claro; com o tempo tudo esfria para a borda da paleta
    u = np.where(outer > 0, r / np.maximum(outer, 0.001), 1)
    nb = len(pal)
    band = np.digitize(u, [0.42, 0.66, 0.84, 0.94][: nb - 2] + [2])
    fade = int(round(t * 1.6 * (nb - 3) / 2 + (0.8 if t > 0.75 else 0)))
    idx = np.clip(band + fade, 0, nb - 1)
    # contorno de 1 px na cor mais escura: é o que destaca a faísca em parede clara
    edge = lit & ~(np.roll(lit, 1, 0) & np.roll(lit, -1, 0) & np.roll(lit, 1, 1) & np.roll(lit, -1, 1))
    idx = np.where(edge & ((u > 0.5) | (t > 0.5)), np.maximum(idx, nb - 2 if t < 0.6 else nb - 1), idx)
    cols = np.array([hexa(p) for p in pal], np.uint8)
    img[lit] = cols[idx[lit]]
    if ring and t > 0.12:
        rr = R * (0.45 + 0.6 * t)
        gap = np.cos(th * 5 + seed) > (-0.2 + 1.1 * t)       # o anel se rompe em arcos
        on = (np.abs(r - rr) < 0.75) & gap & ~lit
        img[on] = cols[min(nb - 1, 2 + int(t * 2.5))]
    if dots and t > 0.3:
        rng = np.random.RandomState(seed * 7 + 3)
        for i in range(dots):
            a = rng.rand() * 2 * math.pi
            d = R * (0.55 + 0.6 * t) * (0.7 + 0.5 * rng.rand())
            px, py = int(round(c + math.cos(a) * d)), int(round(c + math.sin(a) * d))
            if 0 <= px < size and 0 <= py < size and t < 0.75 + 0.25 * rng.rand():
                img[py, px] = cols[min(nb - 1, 1 + int(t * 3))]
    if t < 0.2:
        # primeiro quadro: cruz branca fina (o "estalo")
        arm = int(R * 0.62)
        ci = int(round(c))
        for d in range(-arm, arm + 1):
            col = cols[0] if abs(d) < arm * 0.6 else cols[1]
            img[ci, min(size - 1, max(0, ci + d))] = col
            img[min(size - 1, max(0, ci + d)), ci] = col
    return img


def guard(size, t, pal, R, seed=5):
    """Defesa: escudo de arcos concêntricos com uma estrela curta de quatro pontas, em tons frios."""
    sp = [(0, 1, 0.2), (math.pi / 2, 0.8, 0.2), (math.pi, 1, 0.2), (-math.pi / 2, 0.8, 0.2),
          (math.pi / 4, 0.45, 0.16), (-math.pi / 4, 0.45, 0.16), (3 * math.pi / 4, 0.45, 0.16), (-3 * math.pi / 4, 0.45, 0.16)]
    img = star(size, 0, t, sp, pal, R * 0.92, core=0.5, hollow_at=0.4, seed=seed)
    c = size / 2 - 0.5
    yy, xx = np.mgrid[0:size, 0:size]
    r = np.hypot(xx - c, yy - c)
    th = np.arctan2(yy - c, xx - c)
    cols = np.array([hexa(p) for p in pal], np.uint8)
    for k, (r0, speed) in enumerate(((0.5, 0.55), (0.25, 0.5))):
        if t < 0.15 * (k + 1):
            continue
        rr = R * (r0 + speed * t)
        gap = np.cos(th * 3 + k * 1.3) > (-0.75 + 1.5 * t)
        on = (np.abs(r - rr) < 0.8) & gap & (img[..., 3] == 0)
        img[on] = cols[min(len(pal) - 1, 2 + k + int(t * 2))]
    return img


def puff(w, h, t, blobs, flip=False, seed=3):
    """Poeira: bolotas que nascem no chão, crescem, sobem um pouco e se desfazem em pontilhado."""
    img = np.zeros((h, w, 4), np.uint8)
    yy, xx = np.mgrid[0:h, 0:w]
    light, mid, dark = hexa('#f2ecdc'), hexa('#cfc5ae'), hexa('#9c917c')
    body = np.zeros((h, w), bool)
    for (x0, vx, r0, rise, delay) in blobs:
        tt = (t - delay) / (1 - delay)
        if tt <= 0:
            continue
        rad = r0 * (0.5 + 0.85 * math.sin(min(1, tt * 1.15) * math.pi * 0.62))
        if tt > 0.72:
            rad *= 1 - (tt - 0.72) / 0.28 * 0.55
        x = x0 + vx * (1 - (1 - tt) ** 2)
        y = h - 1 - rad * 0.8 - rise * tt
        body |= (xx - x) ** 2 + ((yy - y) * 1.05) ** 2 <= rad * rad
    if not body.any():
        return img
    up = np.roll(body, 1, 0); up[0] = False
    down = np.roll(body, -1, 0); down[-1] = True
    img[body] = mid
    top = body & ~up
    img[body & (np.roll(up, 1, 0) == False) & up] = light  # segunda linha do topo
    img[top] = light
    shade = body & ~np.roll(body, -1, 0)
    shade[-1] = body[-1]
    img[shade] = dark
    rng = np.random.RandomState(seed)
    if t > 0.55:
        # desfaz: tira pixels num xadrez cada vez mais aberto
        hole = ((xx + yy) % 2 == 0) if t < 0.8 else (((xx + yy) % 2 == 0) | ((xx % 2 == 0) & (yy % 3 == 0)) | (rng.rand(h, w) < 0.3))
        img[hole & body] = 0
    if flip:
        img = img[:, ::-1]
    return img


def strip(frames):
    return Image.fromarray(np.concatenate(frames, axis=1), 'RGBA')


def ts(n):
    return [i / (n - 1) for i in range(n)]


def build():
    sheets = {}
    sp = spikes(7, 11, 0.55, 1.0, 0.34)
    sheets['spark_light'] = (28, 28, [star(28, 7, t, sp, PAL['light'], 12.5, core=0.34, dots=3, seed=2) for t in ts(5)])
    sp = spikes(9, 23, 0.5, 1.0, 0.30)
    sheets['spark_heavy'] = (40, 40, [star(40, 9, t, sp, PAL['heavy'], 18.5, core=0.32, ring=True, dots=6, seed=4) for t in ts(6)])
    sp = spikes(6, 31, 0.7, 1.0, 0.26, jitter=0.15) + spikes(6, 32, 0.35, 0.5, 0.2, jitter=0.2, phase=math.pi / 6)
    sheets['spark_special'] = (48, 48, [star(48, 12, t, sp, PAL['special'], 22.5, core=0.3, ring=True, dots=8, seed=6) for t in ts(6)])
    sp = spikes(8, 41, 0.75, 1.0, 0.24, jitter=0.2) + spikes(8, 42, 0.4, 0.6, 0.2, jitter=0.3, phase=math.pi / 8)
    sheets['spark_super'] = (64, 64, [star(64, 16, t, sp, PAL['super'], 30.5, core=0.34, ring=True, dots=12, seed=8) for t in ts(7)])
    sheets['spark_block'] = (32, 32, [guard(32, t, PAL['block'], 14.5) for t in ts(5)])
    d = math.pi / 4
    sp = [(d, 1, 0.24), (-d, 0.92, 0.24), (3 * d, 0.95, 0.24), (-3 * d, 1, 0.24), (0, 0.5, 0.2), (math.pi, 0.5, 0.2), (2 * d, 0.42, 0.2), (-2 * d, 0.42, 0.2)]
    sheets['spark_counter'] = (48, 48, [star(48, 8, t, sp, PAL['counter'], 22.5, core=0.3, ring=True, dots=8, seed=9) for t in ts(6)])
    sp = spikes(10, 51, 0.7, 1.0, 0.2, jitter=0.25) + spikes(10, 52, 0.35, 0.55, 0.2, jitter=0.3, phase=math.pi / 10)
    sheets['spark_ko'] = (96, 96, [star(96, 20, t, sp, PAL['ko'], 46.5, core=0.36, ring=True, dots=18, seed=12) for t in ts(7)])

    # poeira (âncora: meio da base; a de parede é a de aterrissar em pé, girada)
    land = [(16, -9, 4.2, 2, 0), (16, 9, 4.2, 2, 0), (16, -5, 3.2, 4, 0.1), (16, 5, 3.2, 4, 0.1)]
    sheets['dust_land'] = (32, 14, [puff(32, 14, t, land) for t in ts(5)])
    dash = [(19, -8, 4.4, 2, 0), (17, -13, 3.4, 4, 0.12), (20, -3, 3.0, 1, 0.05)]
    sheets['dust_dash'] = (24, 14, [puff(24, 14, t, dash) for t in ts(5)])
    fall = [(28, -17, 6, 3, 0), (28, 17, 6, 3, 0), (28, -9, 5, 6, 0.08), (28, 9, 5, 6, 0.08), (28, -24, 3.6, 1, 0.18), (28, 24, 3.6, 1, 0.18), (28, 0, 4, 5, 0.12)]
    sheets['dust_fall'] = (56, 20, [puff(56, 20, t, fall) for t in ts(6)])
    wall = [(16, -10, 4.4, 5, 0), (16, 10, 4.4, 5, 0), (16, 0, 3.6, 8, 0.1)]
    sheets['dust_wall'] = (14, 32, [np.rot90(puff(32, 14, t, wall), 1) for t in ts(5)])  # parede à esquerda
    return sheets


def main():
    os.makedirs(OUT, exist_ok=True)
    sheets = build()
    for name, (fw, fh, frames) in sheets.items():
        for f in frames:
            assert f.shape[0] == fh and f.shape[1] == fw, (name, f.shape)
        strip(frames).save(os.path.join(OUT, name + '.png'))
        print('%-14s %dx%d  %d quadros' % (name, fw, fh, len(frames)))
    if len(sys.argv) > 2 and sys.argv[1] == 'folha':
        # folha de revisão: fundo claro e fundo escuro lado a lado, ampliada 4x
        z = 4
        W = max(fw * len(fr) for fw, fh, fr in sheets.values())
        H = sum(fh + 2 for fw, fh, fr in sheets.values())
        sheet = Image.new('RGBA', (W * 2 + 4, H), (236, 226, 200, 255))
        sheet.paste((30, 26, 52, 255), (W + 4, 0, W * 2 + 4, H))
        y = 0
        for name, (fw, fh, frames) in sheets.items():
            s = strip(frames)
            sheet.alpha_composite(s, (0, y))
            sheet.alpha_composite(s, (W + 4, y))
            y += fh + 2
        sheet.resize((sheet.width * z, sheet.height * z), Image.NEAREST).save(sys.argv[2])


if __name__ == '__main__':
    main()
