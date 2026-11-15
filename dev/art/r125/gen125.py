"""Repaginada (25% a mais de resolução) dos lutadores feitos com o rig genérico de dev/tools/rig.py:
Gélida e Trovão (make_fighters), Ampulheta e Órbita (make_newfighters), Marionete e Pavio
(make_newfighters2).

O desenho é o mesmo: os mesmos designs (cores, proporções, cabelo, acessórios) e as mesmas poses dos
scripts originais, chamados sem mudança. Só o pincel muda: as formas são calculadas na grade 1,25×
mais densa e pintadas com o acabamento do rig125 (5 tons pelo volume, sombra projetada, contorno
colorido por material).

Quadros: os antigos tinham 38×36 do jogo (47,5 px de arte, que não fecha), então o quadro novo tem
40×36 (50×45 de arte) e o desenho anda 1 px para a direita (âncora e retrato acompanham).
A numeração dos quadros é a da folha original: as poses são renderizadas também no rig antigo, e os
quadros que lá saíam idênticos (e por isso dividiam o mesmo índice) continuam dividindo.
"""
import importlib
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
TOOLS = os.path.abspath(os.path.join(HERE, '..', '..', 'tools'))
sys.path.insert(0, TOOLS)
sys.path.insert(0, HERE)
import rig  # noqa: E402
import rig125  # noqa: E402
from rig125 import Canvas, Mat, mix  # noqa: E402

SC = DENSITY = 1.25
GW, GH = 40, 36
W, H = int(GW * SC), int(GH * SC)
OX = 1.0  # o desenho anda 1 px do jogo para a direita (quadro de 38 → 40)

# lutador: (módulo, design, poses)
FIGHTERS = {
    'gelida': ('make_fighters', 'gelida_design', 'fighter_poses:gelida_poses'),
    'trovao': ('make_fighters', 'trovao_design', 'fighter_poses:trovao_poses'),
    'ampulheta': ('make_newfighters', 'ampulheta_design', 'make_newfighters:ampulheta_poses'),
    'orbita': ('make_newfighters', 'orbita_design', 'make_newfighters:orbita_poses'),
    'marionete': ('make_newfighters2', 'marionete_design', 'make_newfighters2:marionete_poses'),
    'pavio': ('make_newfighters2', 'pavio_design', 'make_newfighters2:pavio_poses'),
}


def use_old():
    rig.set_size(38, 36, 1.0)


def use_new():
    rig.set_size(W, H, SC)
    rig.PX = rig.PX - OX


_mats = {}


def to_mat(tones):
    if isinstance(tones, Mat):
        return tones
    key = tuple(tones)
    if key not in _mats:
        t = list(tones)
        if len(t) == 3:
            t = t + [mix(t[2], '#000000', 0.32)]
        five = [mix(t[0], '#ffffff', 0.22)] + t[:4]
        _mats[key] = Mat(five, mix(t[3], '#000000', 0.5))
    return _mats[key]


class Compat(Canvas):
    """Canvas do rig125 com a interface do Canvas do rig antigo (tons em tupla de 3, inner como cor,
    px em unidades do jogo): os designs originais desenham nele sem mudança."""

    def part(self, mask, tones, inner=None, band=False, light_rim=True, cast=0, bias=0.0, **kw):
        return super().part(mask, to_mat(tones), inner=bool(inner), hl=light_rim, cast=cast, bias=bias, **kw)

    def flat(self, mask, color, occupy=True, line=None):
        return super().flat(mask, color, occupy=occupy, line=line)

    def px(self, x, y, color, occupy=True):
        X, Y = int(math.floor((x + OX) * SC)), int(math.floor(y * SC))
        if occupy:
            self.dot(X, Y, color)
        else:
            self.put(X, Y, color)


def render(p, D):
    """O mesmo roteiro do rig.render, no Canvas novo (com sombra projetada dos membros da frente)."""
    s = rig.skeleton(p, D)
    C = D['colors']
    c = Compat(C['outline'])
    T = D['thick']
    cap, ell, add, d = rig.capsule, rig.ellipse, rig.add, rig.d

    def leg(hipj, knee, foot, tones, boot, back, foot_angle):
        k = 0.82 if back else 1.0
        c.part(cap(hipj, knee, T['thigh'] * k) | cap(knee, foot, T['shin'] * k), tones,
               inner=None if back else C['inner'], cast=0 if back else 1)
        tip = add(foot, d(90 + foot_angle), D['len']['foot'])
        c.part(cap((foot[0] - 0.6, foot[1]), tip, 1.15), boot, inner=None if back else C['inner'], light_rim=False)

    def arm(sh, el, hand, tones, skin, back, style):
        k = 0.85 if back else 1.0
        if D.get('sleeve', 'long') == 'long':
            c.part(cap(sh, el, T['upper'] * k) | cap(el, hand, T['fore'] * k), tones,
                   inner=None if back else C['inner'], cast=0 if back else 1, bias=0 if back else 0.08)
        else:
            c.part(cap(sh, el, T['upper'] * k), tones, inner=None if back else C['inner'], cast=0 if back else 1)
            c.part(cap(el, hand, T['fore'] * k), skin, inner=None if back else C['inner'])
        if 'wrap' in C and not back:
            w = add(el, (hand[0] - el[0], hand[1] - el[1]), 0.62)
            c.part(cap(w, add(w, (hand[0] - el[0], hand[1] - el[1]), 0.18), T['fore'] * k + 0.1), C['wrap'], light_rim=False)
        r = 1.55 if style == 'fist' else 1.3
        c.part(ell(hand, r, r), C['hand'], inner=None if back else C['inner'], light_rim=False)

    for fx in p['fx']:
        if fx[0] == 'behind':
            fx[1](c, s)
    D['back'](c, s, p)
    arm(s['sb'], s['eb'], s['hb'], C['sleeveB'], C['skinB'], True, p['handB'])
    leg(s['hpb'], s['kb'], s['fb'], C['legsB'], C['bootB'], True, p['footB'])
    hl, hr = add(s['hip'], d(-90 - p['lean']), D['hipw']), add(s['hip'], d(90 - p['lean']), D['hipw'])
    cl, cr = add(s['chest'], d(-90 - p['lean']), D['chestw']), add(s['chest'], d(90 - p['lean']), D['chestw'])
    torso = rig.poly([cl, cr, hr, hl]) | cap(s['chest'], s['hip'], D['chestw'] - 0.4)
    c.part(torso, C['torso'], cast=1, bias=-0.04)
    D['torso'](c, s, p)
    leg(s['hpf'], s['kf'], s['ff'], C['legs'], C['boot'], False, p['footF'])
    D['waist'](c, s, p)
    D['head'](c, s, p)
    arm(s['sf'], s['ef'], s['hf'], C['sleeve'], C['skin'], False, p['handF'])
    for fx in p['fx']:
        if fx[0] == 'front':
            fx[1](c, s)
    img = c.finish()
    for fx in p['fx']:
        if fx[0] == 'glow':
            fx[1](img, s)
    return img


def _fn(spec):
    mod, name = spec.split(':')
    return getattr(importlib.import_module(mod), name)


def frames(key):
    """Poses únicas na ordem da folha original + o índice de cada animação (como o build original)."""
    mod, design, poses = FIGHTERS[key]
    D = getattr(importlib.import_module(mod), design)()
    A = _fn(poses)(D)
    use_old()
    old, poses_u, index = [], [], {}
    for name, plist in A.items():
        index[name] = []
        for p in plist:
            img = rig.render(p, D)
            for i, f in enumerate(old):
                if np.array_equal(f, img):
                    index[name].append(i)
                    break
            else:
                index[name].append(len(old))
                old.append(img)
                poses_u.append(p)
    return D, poses_u, index, old


def render_all(key):
    D, poses_u, index, old = frames(key)
    use_new()
    cells = [render(p, D) for p in poses_u]
    use_old()
    return cells, index, old
