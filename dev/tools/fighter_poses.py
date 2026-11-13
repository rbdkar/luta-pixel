"""Poses e animações dos lutadores novos. Gera o sprite sheet e a lista de quadros.

  python3 fighter_poses.py          gera gelida.png, trovao.png e imprime os índices das animações
  python3 fighter_poses.py review   gera só as prévias
"""
import math
import json
import sys
import numpy as np
from PIL import Image
from rig import W, H, render, pose, skeleton, capsule, ellipse, poly, add, d, hexc
from make_fighters import gelida_design, trovao_design, grounded, preview, OUT, REVIEW


# ------------------------------------------------------------------ efeitos desenhados no quadro
def fx_crystal(where, color_a='#ffffff', color_b='#8fe6ff', size=2):
    """Cristal de gelo (losango) na mão da frente ou de trás."""
    def f(c, s):
        x, y = s[where]
        for dy in range(-size, size + 1):
            half = size - abs(dy)
            for dx in range(-half, half + 1):
                c.px(x + dx, y + dy, color_a if abs(dx) + abs(dy) <= max(0, size - 2) else color_b, occupy=False)
    return ('front', f)


def fx_spark(where, n=3, color='#fff27a', core='#ffffff'):
    """Faíscas elétricas em volta de uma mão."""
    def f(c, s):
        x, y = s[where]
        pts = [(-3, -2), (3, -3), (-2, 3), (4, 1), (0, -4)][:n]
        for (dx, dy) in pts:
            c.px(x + dx, y + dy, color, occupy=False)
            c.px(x + dx + (1 if dx > 0 else -1), y + dy + (1 if dy > 0 else -1), core, occupy=False)
        c.px(x, y - 1, core, occupy=False)
    return ('front', f)


def fx_aura(color, color2):
    """Contorno brilhante em volta do lutador (pose de poder)."""
    def f(img, s):
        from rig import dilate
        a = img[:, :, 3] > 0
        ring = dilate(a) & ~a
        ys, xs = np.nonzero(ring)
        for y, x in zip(ys, xs):
            img[y, x] = hexc(color if (x + y) % 3 else color2)
    return ('glow', f)


def walk_cycle(D, n=8, stride=26, bob=0.7):
    out = []
    for i in range(n):
        t = i / n * 2 * math.pi
        a = stride * math.sin(t)
        b = stride * math.sin(t + math.pi)
        kf = -6 - 22 * max(0.0, math.cos(t))
        kb = -6 - 22 * max(0.0, math.cos(t + math.pi))
        p = pose(lean=7, legF=(a + 4, kf), legB=(b + 4, kb),
                 armF=(-22 * math.sin(t) + 18, 55), armB=(22 * math.sin(t) - 6, 55),
                 flutter=math.sin(t) * 1.0)
        p = grounded(p, D)
        p['hip'] = (p['hip'][0], p['hip'][1] - bob * abs(math.sin(t)))
        out.append(p)
    return out


# ------------------------------------------------------------------ GÉLIDA
def gelida_poses(D):
    G = lambda **k: grounded(pose(**k), D)
    A = {}
    A['idle'] = [G(lean=3, armF=(12, 40), armB=(-10, 40), legF=(8, -4), legB=(-8, 2)),
                 G(lean=5, armF=(14, 44), armB=(-8, 44), legF=(8, -5), legB=(-8, 2), head=(0.5, 0.6), flutter=0.8)]
    A['stance'] = [G(lean=9, armF=(58, 72), armB=(38, 96), legF=(24, -10), legB=(-22, 6)),
                   G(lean=10, armF=(56, 76), armB=(36, 100), legF=(24, -11), legB=(-22, 6), head=(0.3, 0.6), flutter=1)]
    A['walk'] = walk_cycle(D)
    A['jump'] = [pose(hip=(19, 21), lean=6, legF=(70, -120), legB=(25, -95), armF=(70, 40), armB=(-40, 60), flutter=-1.5)]
    A['fall'] = [pose(hip=(19, 22), lean=2, legF=(22, -25), legB=(-12, -12), armF=(100, 20), armB=(-70, 30), flutter=1.5)]
    A['block'] = [G(lean=-6, armF=(118, 78), armB=(100, 92), legF=(20, -12), legB=(-24, 8), head=(-0.4, 0.6))]
    A['crouch'] = [G(lean=18, armF=(62, 80), armB=(40, 100), legF=(78, -128), legB=(28, -112), head=(0.4, 0.5))]
    A['hurt'] = [G(lean=-16, tilt=-14, armF=(-30, 30), armB=(-50, 40), legF=(18, -10), legB=(-26, 4), head=(-0.6, 0.4))]
    A['hurtHeavy'] = [G(lean=-28, tilt=-22, armF=(-55, 20), armB=(-70, 20), legF=(28, -16), legB=(-20, 2), head=(-1, 0.6))]
    A['knockFly'] = [pose(hip=(21, 24), lean=-58, tilt=-16, armF=(-150, 30), armB=(-170, 20), legF=(64, -30), legB=(40, -20), flutter=2)]
    A['lie'] = [pose(hip=(20.5, 32.4), lean=-90, tilt=-4, armF=(-176, 6), armB=(-160, 16), legF=(90, -2), legB=(84, -6))]
    A['getup'] = [G(lean=34, armF=(20, 10), armB=(10, 20), legF=(80, -140), legB=(10, -120)), A['stance'][0]]
    A['dizzy'] = [G(lean=-6, tilt=-14, armF=(-10, 20), armB=(-20, 20), legF=(10, -6), legB=(-12, 4)),
                  G(lean=8, tilt=12, armF=(10, 30), armB=(-10, 20), legF=(14, -8), legB=(-8, 2))]
    A['win'] = [G(lean=2, armF=(165, 10), armB=(-20, 50), legF=(10, -4), legB=(-10, 2), fx=[fx_crystal('hf', size=3)]),
                G(lean=2, armF=(170, 6), armB=(-22, 52), legF=(10, -4), legB=(-10, 2), flutter=1.2, fx=[fx_crystal('hf', size=2)])]
    # golpes: palma, palma forte, chute giratório
    A['jab'] = [G(lean=8, armF=(40, 95), armB=(30, 100), legF=(24, -10), legB=(-22, 6)),
                G(lean=14, armF=(86, 6), armB=(20, 90), legF=(26, -10), legB=(-24, 6), handF='open'),
                G(lean=10, armF=(64, 50), armB=(30, 96), legF=(24, -10), legB=(-22, 6))]
    A['cross'] = [G(lean=4, armF=(30, 100), armB=(48, 90), legF=(20, -8), legB=(-24, 6)),
                  G(lean=22, armF=(88, 2), armB=(10, 60), legF=(40, -14), legB=(-30, 8), handF='open', fx=[fx_crystal('hf', size=2)]),
                  G(lean=16, armF=(72, 30), armB=(20, 70), legF=(36, -14), legB=(-28, 8))]
    A['kick'] = [G(lean=-4, armF=(70, 60), armB=(-40, 60), legF=(30, -60), legB=(-6, 2)),
                 G(lean=-16, armF=(40, 50), armB=(-70, 40), legF=(96, -4), legB=(-4, 0), fx=[fx_crystal('ff', size=2)]),
                 G(lean=-12, armF=(50, 50), armB=(-60, 40), legF=(86, -10), legB=(-4, 0)),
                 G(lean=4, armF=(56, 70), armB=(30, 96), legF=(26, -10), legB=(-22, 6))]
    # mergulho aéreo: corpo inclinado para baixo, perna esticada em diagonal
    A['dive'] = [pose(hip=(18, 20), lean=34, armF=(-40, 30), armB=(-70, 20), legF=(40, 0), legB=(10, -60), fx=[fx_crystal('ff', size=2)]),
                 pose(hip=(18, 20), lean=38, armF=(-50, 30), armB=(-80, 20), legF=(44, 0), legB=(14, -66), fx=[fx_crystal('ff', size=3)])]
    # lança de gelo: palma no chão
    A['spikeCast'] = [G(lean=26, armF=(60, 30), armB=(30, 60), legF=(50, -70), legB=(-20, -10), fx=[fx_crystal('hf', size=2)]),
                      G(lean=42, armF=(40, -10), armB=(20, 40), legF=(64, -96), legB=(-16, -20), handF='open', fx=[fx_crystal('hf', size=3)])]
    A['blizzard'] = [G(lean=6, armF=(76, 20), armB=(70, 30), legF=(26, -10), legB=(-24, 6), handF='open', flutter=1.5,
                       fx=[fx_crystal('hf', size=2), fx_crystal('hb', size=2)]),
                     G(lean=10, armF=(84, 10), armB=(80, 20), legF=(28, -10), legB=(-26, 6), handF='open', flutter=-1,
                       fx=[fx_crystal('hf', size=3), fx_crystal('hb', size=2)])]
    A['grab'] = [G(lean=12, armF=(80, 20), armB=(70, 30), legF=(30, -12), legB=(-22, 6), handF='open'),
                 G(lean=6, armF=(60, 70), armB=(50, 80), legF=(26, -10), legB=(-22, 6))]
    A['superPose'] = [G(lean=-4, armF=(150, 20), armB=(-150, -20), legF=(20, -8), legB=(-22, 6), flutter=2,
                        fx=[fx_crystal('hf', size=3), fx_crystal('hb', size=2), fx_aura('#a8f2ff', '#ffffff')]),
                      G(lean=-6, armF=(155, 16), armB=(-155, -16), legF=(20, -8), legB=(-22, 6), flutter=-1,
                        fx=[fx_crystal('hf', size=2), fx_crystal('hb', size=3), fx_aura('#7cc4ff', '#ffffff')])]
    # sinal de mão da expansão de domínio: mãos juntas na frente do peito
    A['domain'] = [G(lean=0, armF=(118, 108), armB=(104, 118), legF=(16, -6), legB=(-16, 4), flutter=1,
                     fx=[fx_aura('#a8f2ff', '#ffffff')])]
    # rasteira (↓ + soco): joelho de trás no chão, perna da frente varrendo
    A['sweep'] = [pose(hip=(16.5, 30.6), lean=30, armF=(66, 34), armB=(-6, 10), legF=(75, 0), legB=(-60, 138), flutter=1.5,
                       fx=[fx_crystal('ff', size=2)])]
    return A


# ------------------------------------------------------------------ TROVÃO
def trovao_poses(D):
    G = lambda **k: grounded(pose(**k), D)
    A = {}
    A['idle'] = [G(lean=4, armF=(16, 50), armB=(-8, 50), legF=(12, -5), legB=(-12, 3)),
                 G(lean=6, armF=(18, 54), armB=(-6, 54), legF=(12, -6), legB=(-12, 3), head=(0.4, 0.6), flutter=0.8)]
    A['stance'] = [G(lean=10, armF=(52, 96), armB=(36, 112), legF=(28, -12), legB=(-26, 6)),
                   G(lean=11, armF=(50, 100), armB=(34, 116), legF=(28, -13), legB=(-26, 6), head=(0.3, 0.6), flutter=1)]
    A['walk'] = walk_cycle(D, stride=24)
    A['jump'] = [pose(hip=(19, 21), lean=8, legF=(80, -130), legB=(30, -100), armF=(60, 90), armB=(20, 100), flutter=-1.5)]
    A['fall'] = [pose(hip=(19, 22), lean=4, legF=(24, -30), legB=(-14, -16), armF=(80, 60), armB=(-50, 60), flutter=1.5)]
    A['block'] = [G(lean=-6, armF=(122, 84), armB=(104, 96), legF=(22, -12), legB=(-26, 8), head=(-0.4, 0.6))]
    A['crouch'] = [G(lean=18, armF=(60, 96), armB=(40, 110), legF=(80, -130), legB=(30, -112), head=(0.4, 0.5))]
    A['hurt'] = [G(lean=-16, tilt=-14, armF=(-30, 40), armB=(-50, 40), legF=(18, -10), legB=(-26, 4), head=(-0.6, 0.4))]
    A['hurtHeavy'] = [G(lean=-28, tilt=-22, armF=(-60, 20), armB=(-74, 20), legF=(28, -16), legB=(-20, 2), head=(-1, 0.6))]
    A['knockFly'] = [pose(hip=(21, 24), lean=-58, tilt=-16, armF=(-150, 30), armB=(-170, 20), legF=(64, -30), legB=(40, -20), flutter=2)]
    A['lie'] = [pose(hip=(20.5, 32.4), lean=-90, tilt=-4, armF=(-176, 6), armB=(-160, 16), legF=(90, -2), legB=(84, -6))]
    A['getup'] = [G(lean=34, armF=(20, 10), armB=(10, 20), legF=(80, -140), legB=(10, -120)), A['stance'][0]]
    A['dizzy'] = [G(lean=-6, tilt=-14, armF=(-10, 30), armB=(-20, 30), legF=(10, -6), legB=(-12, 4)),
                  G(lean=8, tilt=12, armF=(10, 40), armB=(-10, 30), legF=(14, -8), legB=(-8, 2))]
    A['win'] = [G(lean=0, armF=(172, 4), armB=(10, 90), legF=(18, -6), legB=(-18, 4), fx=[fx_spark('hf', 4)]),
                G(lean=2, armF=(176, 2), armB=(12, 94), legF=(18, -6), legB=(-18, 4), flutter=1.2, fx=[fx_spark('hf', 5)])]
    A['jab'] = [G(lean=9, armF=(42, 110), armB=(34, 112), legF=(28, -12), legB=(-26, 6)),
                G(lean=16, armF=(88, 4), armB=(24, 106), legF=(30, -12), legB=(-28, 6), fx=[fx_spark('hf', 2)]),
                G(lean=11, armF=(64, 60), armB=(34, 112), legF=(28, -12), legB=(-26, 6))]
    # cotovelada elétrica e chute giratório
    A['cross'] = [G(lean=6, armF=(40, 120), armB=(40, 110), legF=(24, -10), legB=(-26, 6)),
                  G(lean=24, armF=(96, 120), armB=(10, 80), legF=(44, -16), legB=(-30, 8), fx=[fx_spark('ef', 3)]),
                  G(lean=18, armF=(80, 100), armB=(20, 90), legF=(38, -14), legB=(-28, 8))]
    A['kick'] = [G(lean=-8, armF=(60, 90), armB=(-30, 70), legF=(40, -90), legB=(-4, 2)),
                 G(lean=-24, armF=(30, 60), armB=(-80, 40), legF=(108, 8), legB=(-2, 0), fx=[fx_spark('ff', 3)]),
                 G(lean=-18, armF=(40, 60), armB=(-70, 40), legF=(100, -4), legB=(-2, 0), fx=[fx_spark('ff', 2)]),
                 G(lean=6, armF=(52, 96), armB=(36, 112), legF=(28, -12), legB=(-26, 6))]
    A['airPunch'] = [pose(hip=(19, 20), lean=18, armF=(70, 60), armB=(-50, 50), legF=(70, -120), legB=(30, -100)),
                     pose(hip=(19, 20), lean=24, armF=(48, 0), armB=(-60, 40), legF=(66, -116), legB=(28, -96), fx=[fx_spark('hf', 3)])]
    # teletransporte: agacha e some (quadro "falhado")
    A['teleport'] = [G(lean=22, armF=(30, 60), armB=(10, 60), legF=(60, -100), legB=(10, -60), fx=[fx_spark('hf', 3), fx_spark('hb', 2)]),
                     G(lean=10, armF=(40, 60), armB=(20, 60), legF=(30, -20), legB=(-20, 0), fx=[fx_aura('#fff27a', '#8fe8ff')])]
    A['boltCast'] = [G(lean=-4, armF=(174, 4), armB=(30, 100), legF=(26, -10), legB=(-26, 6), fx=[fx_spark('hf', 5)]),
                     G(lean=12, armF=(96, 0), armB=(30, 100), legF=(30, -12), legB=(-28, 6), fx=[fx_spark('hf', 3)])]
    A['grab'] = [G(lean=14, armF=(84, 16), armB=(74, 26), legF=(32, -12), legB=(-24, 6), handF='open'),
                 G(lean=6, armF=(60, 80), armB=(50, 90), legF=(28, -10), legB=(-24, 6))]
    A['superPose'] = [G(lean=-6, armF=(160, 20), armB=(-160, -20), legF=(28, -10), legB=(-28, 6), flutter=2,
                        fx=[fx_spark('hf', 5), fx_spark('hb', 4), fx_aura('#fff27a', '#ffffff')]),
                      G(lean=-8, armF=(165, 14), armB=(-165, -14), legF=(28, -10), legB=(-28, 6), flutter=-1,
                        fx=[fx_spark('hf', 4), fx_spark('hb', 5), fx_aura('#8fe8ff', '#ffffff')])]
    A['domain'] = [G(lean=0, armF=(118, 108), armB=(104, 118), legF=(22, -8), legB=(-22, 4), flutter=1,
                     fx=[fx_aura('#fff27a', '#ffffff')])]
    A['sweep'] = [pose(hip=(16.5, 30.6), lean=30, armF=(66, 34), armB=(-6, 10), legF=(75, 0), legB=(-60, 138), flutter=1.5,
                       fx=[fx_spark('ff', 3)])]
    return A


def build(key, design, poses_fn):
    D = design()
    A = poses_fn(D)
    frames, index = [], {}
    for name, plist in A.items():
        index[name] = []
        for p in plist:
            img = render(p, D)
            # reaproveita quadros idênticos
            for i, f in enumerate(frames):
                if np.array_equal(f, img):
                    index[name].append(i)
                    break
            else:
                index[name].append(len(frames))
                frames.append(img)
    sheet = np.concatenate(frames, axis=1)
    return sheet, index, frames


if __name__ == '__main__':
    review = len(sys.argv) > 1 and sys.argv[1] == 'review'
    out = {}
    for key, design, fn in (('gelida', gelida_design, gelida_poses), ('trovao', trovao_design, trovao_poses)):
        sheet, index, frames = build(key, design, fn)
        preview(frames, key + '_frames.png', scale=5)
        if not review:
            Image.fromarray(sheet).save(OUT + key + '.png')
        out[key] = index
        print(key, len(frames), 'quadros')
    print(json.dumps(out))
