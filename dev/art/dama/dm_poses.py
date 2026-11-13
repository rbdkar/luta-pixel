import os
"""Poses e animações da Dama (rig ad_rig2 + dm_forms).

Ângulos do rig: 0 = para baixo, 90 = para a frente, 180 = para cima; braços e pernas são (ângulo do
segmento de cima, dobra do de baixo). 'strike' diz o que bate no quadro do golpe ('fist' = mão da
frente, 'fistB' = mão de trás, 'foot' = pé da frente, 'footB' = pé de trás), para medir a caixa do
golpe direto no desenho. As peças de xadrez na mão (peão, cavalo, dama) são desenhadas por cima.
"""
import math
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'ademoir'))
from ad_rig2 import pose, hexc, W, H

# ------------------------------------------------------------------ peças de xadrez na mão
PIECES = {
    'pawn': ["..w..", ".www.", "..w..", ".www.", "wwwww"],
    'knight': [".ww..", "wwwk.", "w.ww.", "..ww.", ".www.", "wwwww"],
    'queen': ["w.w.w", "wwwww", ".www.", "..w..", ".www.", "wwwww"],
}
PIECE_COL = {'w': ('#fff4f6', '#f2c4cf'), 'k': ('#2a1a14', '#2a1a14')}


def piece_fx(name, at='hf', dx=0.0, dy=-3.0, glow=0):
    def fx(c, s, p):
        rows = PIECES[name]
        h, w = len(rows), len(rows[0])
        hx, hy = s[at]
        f = 1  # o desenho é sempre virado para a direita
        x0 = int(round(hx + dx * f - w / 2))
        y0 = int(round(hy + dy - h + 1))
        if glow:
            # aura rosa de 1 px colada na peça (mais clara no glow 2) e uma estrelinha
            ring = '#ffc2d6' if glow == 2 else '#ff7fa8'
            solid = {(i, j) for j, row in enumerate(rows) for i, ch in enumerate(row) if ch != '.'}
            for (i, j) in solid:
                for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    if (i + di, j + dj) not in solid:
                        c.px(x0 + i + di, y0 + j + dj, ring)
            sx, sy = x0 + w + (1 if glow == 2 else 0), y0 - 2
            for ox, oy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if glow == 2 else ((0, 0),):
                c.px(sx + ox, sy + oy, '#fff4f8')
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch == '.':
                    continue
                light, shade = PIECE_COL[ch]
                col = shade if (i >= w - 2 and ch == 'w') or j == h - 1 else light
                c.px(x0 + i, y0 + j, col)
    return ('front', fx)


def P(**kw):
    fx = kw.pop('pieces', [])
    p = pose(**kw)
    p['fx'] = list(p.get('fx', [])) + fx
    return p


GUARD = dict(armF=(52, 104), armB=(34, 112))           # punhos na altura do queixo
STAND = dict(legF=(20, -14), legB=(-18, 8))


def anims():
    A = {}
    A['idle'] = [
        (P(lean=2, legF=(8, -4), legB=(-8, 4), armF=(14, 34), armB=(-10, 26)), 0.34),
        (P(lean=2, legF=(8, -4), legB=(-8, 4), armF=(15, 36), armB=(-9, 28), head=(0, 0.4)), 0.26),
        (P(lean=3, legF=(9, -6), legB=(-8, 2), armF=(16, 38), armB=(-8, 30), head=(0, 1.0), blink=True), 0.14),
        (P(lean=2, legF=(8, -4), legB=(-8, 4), armF=(15, 36), armB=(-9, 28), head=(0, 0.4)), 0.26),
    ]
    A['stance'] = [
        (P(lean=6, head=(0.3, 0), **STAND, **GUARD), 0.22),
        (P(lean=6, legF=(20, -16), legB=(-18, 6), head=(0.3, 0.5), armF=(54, 102), armB=(36, 110), flutter=0.1), 0.2),
        (P(lean=7, legF=(21, -18), legB=(-19, 4), head=(0.3, 1.0), armF=(56, 100), armB=(38, 108), flutter=0.2), 0.22),
        (P(lean=6, legF=(20, -16), legB=(-18, 6), head=(0.3, 0.5), armF=(54, 102), armB=(36, 110), flutter=0.1), 0.2),
    ]
    walk = []
    for k in range(8):
        ph = k / 8 * 2 * math.pi
        lf = 24 * math.cos(ph)
        kf = -34 * max(0.0, math.sin(ph))
        lb = -24 * math.cos(ph)
        kb = -34 * max(0.0, -math.sin(ph))
        sw = 6 * math.cos(ph)
        walk.append((P(lean=7, legF=(lf, kf), legB=(lb, kb), head=(0, 0.6 * abs(math.sin(ph))),
                       armF=(50 - sw, 104), armB=(32 + sw, 112), flutter=0.3 + 0.2 * abs(math.sin(ph)),
                       footF=-8 * max(0.0, math.sin(ph))), 1 / 12))
    A['walk'] = walk
    A['jump'] = [
        (P(lean=4, legF=(40, -70), legB=(-6, -50), armF=(60, 90), armB=(20, 80), flutter=-0.6, ground=False, hip=(48, 45)), 0.1),
        (P(lean=2, legF=(56, -100), legB=(10, -84), armF=(70, 80), armB=(30, 80), flutter=-0.9, ground=False, hip=(48, 43)), 0.3),
    ]
    A['fall'] = [
        (P(lean=4, legF=(30, -40), legB=(-10, -30), armF=(80, 60), armB=(-30, 70), flutter=0.6, ground=False, hip=(48, 46)), 0.12),
        (P(lean=4, legF=(16, -16), legB=(-14, -8), armF=(70, 50), armB=(-30, 60), flutter=0.9, ground=False, hip=(48, 48)), 0.3),
    ]
    A['block'] = [(P(lean=-5, legF=(18, -12), legB=(-20, 8), armF=(36, 132), armB=(26, 136), head=(-0.5, 0.6)), 1.0)]
    A['crouch'] = [(P(lean=14, legF=(70, -112), legB=(-28, -78), armF=(60, 98), armB=(40, 104), head=(0.6, 0), flutter=0.3), 1.0)]
    A['hurt'] = [
        (P(lean=-14, legF=(16, -8), legB=(-20, 6), head=(-1.2, 0.4), armF=(50, 70), armB=(-40, 40), flutter=0.6, hurt=True), 0.1),
        (P(lean=-9, legF=(14, -8), legB=(-18, 6), head=(-0.6, 0.2), armF=(40, 60), armB=(-30, 40), flutter=0.4, hurt=True), 0.2),
    ]
    A['hurtHeavy'] = [(P(lean=-24, legF=(22, -10), legB=(-22, 4), head=(-1.8, 0.6), armF=(80, 60), armB=(-60, 30), flutter=0.9, hurt=True), 1.0)]
    A['knockFly'] = [(P(lean=8, legF=(30, -30), legB=(10, -40), armF=(150, 20), armB=(-150, -20), flutter=0.6, hurt=True,
                        ground=False, hip=(48, 48), spin=1, spinLift=10), 1.0)]
    A['lie'] = [(P(lean=0, legF=(4, -2), legB=(-2, 2), armF=(170, 0), armB=(-170, 0), blink=True, ground=False, hip=(48, 48), spin=1), 1.0)]
    A['getup'] = [
        (P(lean=24, legF=(80, -120), legB=(-10, -100), armF=(40, 30), armB=(10, 40), head=(1, 0.5)), 0.14),
        (P(lean=14, legF=(50, -80), legB=(-20, -50), armF=(45, 70), armB=(20, 80), head=(0.6, 0.2)), 0.12),
        (P(lean=6, head=(0.3, 0), **STAND, **GUARD), 0.1),
    ]
    A['dizzy'] = [
        (P(lean=-6, legF=(12, -6), legB=(-12, 4), head=(-1, 0.6), armF=(30, 20), armB=(-20, 20), blink=True), 0.34),
        (P(lean=6, legF=(10, -8), legB=(-10, 2), head=(1, 0.2), armF=(20, 30), armB=(-10, 30), hurt=True), 0.34),
    ]
    # vitória: ergue a dama brilhando e depois cruza os braços
    A['win'] = [
        (P(lean=1, legF=(10, -4), legB=(-10, 4), armF=(168, 8), armB=(-12, 30), head=(0, -0.4),
           pieces=[piece_fx('queen', glow=1)]), 0.3),
        (P(lean=0, legF=(10, -4), legB=(-10, 4), armF=(170, 6), armB=(-12, 30), head=(0, -0.6),
           pieces=[piece_fx('queen', glow=2)]), 0.3),
        (P(lean=1, legF=(10, -4), legB=(-10, 4), armF=(168, 8), armB=(-12, 30), head=(0, -0.4),
           pieces=[piece_fx('queen', glow=1)]), 0.3),
    ]
    # ---- golpes (sem rastro: a leitura vem da pose)
    # J: soco reto da mão da frente
    A['jab'] = [
        (P(lean=4, legF=(22, -16), legB=(-20, 10), armF=(58, 70), armB=(34, 112)), 0.05),
        (P(lean=11, legF=(28, -14), legB=(-24, 10), armF=(86, 2), armB=(30, 116), flutter=0.3, strike='fist', shout=True), 0.05),
        (P(lean=11, legF=(28, -14), legB=(-24, 10), armF=(86, 4), armB=(30, 116), flutter=0.4, strike='fist', shout=True), 0.05),
        (P(lean=7, legF=(22, -16), legB=(-20, 10), armF=(60, 80), armB=(34, 112), flutter=0.2), 0.08),
    ]
    A['jab_hit'] = (1, 2)
    # J J: direto de trás (gira o quadril, a mão de trás atravessa)
    A['cross'] = [
        (P(lean=2, legF=(20, -14), legB=(-22, 8), armF=(60, 96), armB=(10, 120), head=(-0.3, 0)), 0.05),
        (P(lean=14, legF=(30, -16), legB=(-28, 6), armF=(30, 120), armB=(86, 4), flutter=0.4, strike='fistB', shout=True, swapArms=True), 0.05),
        (P(lean=16, legF=(32, -16), legB=(-30, 4), armF=(26, 124), armB=(88, 2), flutter=0.6, strike='fistB', shout=True, swapArms=True), 0.05),
        (P(lean=8, legF=(24, -16), legB=(-22, 8), armF=(54, 102), armB=(40, 100), flutter=0.3), 0.1),
    ]
    A['cross_hit'] = (1, 2)
    # J J J: chute alto giratório com a perna da frente
    A['kick'] = [
        (P(lean=-4, legF=(40, -70), legB=(-14, 6), armF=(60, 100), armB=(20, 110), head=(-0.4, 0)), 0.03),
        (P(lean=-14, legF=(80, -60), legB=(-10, 4), armF=(30, 90), armB=(-40, 60), flutter=0.4), 0.03),
        (P(lean=-22, legF=(108, -4), legB=(-6, 2), armF=(20, 70), armB=(-60, 40), flutter=0.8, strike='foot', shout=True, footF=20), 0.06),
        (P(lean=-22, legF=(106, -6), legB=(-6, 2), armF=(20, 70), armB=(-60, 40), flutter=0.7, strike='foot', shout=True, footF=20), 0.06),
        (P(lean=-8, legF=(60, -70), legB=(-12, 4), armF=(50, 100), armB=(10, 100), flutter=0.4), 0.08),
        (P(lean=6, legF=(22, -16), legB=(-20, 8), armF=(54, 102), armB=(36, 110), flutter=0.2), 0.08),
    ]
    A['kick_hit'] = (2, 3)
    # J no ar: voadora
    A['airKick'] = [
        (P(lean=-10, legF=(84, -4), legB=(-10, -100), armF=(30, 90), armB=(-50, 70), ground=False, hip=(48, 45), flutter=-0.8,
           strike='foot', shout=True, footF=10), 0.14),
        (P(lean=-10, legF=(82, -6), legB=(-10, -100), armF=(30, 90), armB=(-50, 70), ground=False, hip=(48, 45), flutter=-0.7,
           strike='foot', shout=True, footF=10), 0.12),
        (P(lean=2, legF=(60, -100), legB=(10, -90), armF=(70, 80), armB=(30, 80), ground=False, hip=(48, 45), flutter=-0.6), 0.08),
    ]
    A['airKick_hit'] = (0, 1)
    A['grab'] = [
        (P(lean=12, legF=(30, -16), legB=(-24, 10), armF=(88, 0), armB=(80, 14), flutter=0.3, handF='open'), 0.08),
        (P(lean=-6, legF=(20, -16), legB=(-26, 10), armF=(150, 30), armB=(140, 30), flutter=0.5, shout=True), 0.12),
        (P(lean=4, legF=(22, -16), legB=(-20, 10), armF=(54, 102), armB=(36, 110), flutter=0.2), 0.18),
    ]
    # ↓ + J: rasteira, a perna da frente rente ao chão
    A['sweep'] = [
        (P(lean=14, legF=(70, -112), legB=(-28, -78), armF=(60, 98), armB=(40, 104), flutter=0.3), 0.04),
        (P(lean=22, legF=(82, -40), legB=(-40, -100), armF=(30, 30), armB=(10, 40), flutter=0.5), 0.03),
        (P(lean=24, legF=(88, -2), legB=(-44, -100), armF=(20, 20), armB=(0, 30), flutter=0.7, strike='foot', footF=4), 0.07),
        (P(lean=24, legF=(88, -2), legB=(-44, -100), armF=(20, 20), armB=(0, 30), flutter=0.6, strike='foot', footF=4), 0.07),
        (P(lean=14, legF=(70, -112), legB=(-28, -78), armF=(60, 98), armB=(40, 104), flutter=0.3), 0.14),
    ]
    A['sweep_hit'] = (2, 3)
    # K: Peão em Marcha (ergue o peão e crava no chão à frente; ele cresce e marcha)
    A['pawnCast'] = [
        (P(lean=-4, legF=(18, -12), legB=(-18, 8), armF=(160, 20), armB=(30, 100), head=(0, -0.4),
           pieces=[piece_fx('pawn')]), 0.05),
        (P(lean=18, legF=(40, -60), legB=(-24, -20), armF=(110, 10), armB=(20, 90), flutter=0.4,
           pieces=[piece_fx('pawn', dx=1, dy=-2)]), 0.04),
        (P(lean=28, legF=(56, -96), legB=(-30, -50), armF=(66, 6), armB=(10, 80), flutter=0.6, handF='open', shout=True), 0.08),
        (P(lean=26, legF=(56, -96), legB=(-30, -50), armF=(64, 8), armB=(10, 80), flutter=0.4, handF='open'), 0.07),
        (P(lean=8, legF=(24, -18), legB=(-20, 8), **GUARD), 0.06),
    ]
    A['pawnCast_release'] = 2
    # ↓ + K: Salto do Cavalo (agacha, salta em L encolhida e desce pisando)
    A['knightJump'] = [
        (P(lean=16, legF=(60, -100), legB=(-24, -70), armF=(30, 80), armB=(-20, 70), flutter=0.3), 0.07),
        (P(lean=0, legF=(10, -6), legB=(-10, -10), armF=(170, 10), armB=(150, 20), ground=False, hip=(48, 44), flutter=-0.9,
           pieces=[piece_fx('knight', glow=1)]), 0.1),
        (P(lean=6, legF=(70, -120), legB=(40, -120), armF=(120, 60), armB=(100, 70), ground=False, hip=(48, 44), flutter=-0.6,
           pieces=[piece_fx('knight', glow=2)]), 1.0),
    ]
    A['knightDrop'] = [
        (P(lean=-4, legF=(14, -10), legB=(60, -110), armF=(150, 20), armB=(130, 30), ground=False, hip=(48, 44), flutter=-1.0,
           shout=True), 1.0),
    ]
    A['knightLand'] = [
        (P(lean=20, legF=(40, -80), legB=(-30, -60), armF=(100, 20), armB=(-60, 30), flutter=1.0, shout=True), 0.12),
        (P(lean=16, legF=(40, -76), legB=(-30, -56), armF=(96, 24), armB=(-56, 34), flutter=0.7), 0.1),
        (P(lean=8, legF=(24, -18), legB=(-20, 8), **GUARD), 0.08),
    ]
    # super: aponta a dama brilhando ("xeque")
    A['superPose'] = [
        (P(lean=4, legF=(22, -14), legB=(-20, 8), armF=(92, 2), armB=(30, 110), handF='open', head=(0.4, 0),
           pieces=[piece_fx('queen', dx=1, dy=-3, glow=1)]), 0.2),
        (P(lean=4, legF=(22, -14), legB=(-20, 8), armF=(92, 2), armB=(30, 110), handF='open', head=(0.4, 0),
           pieces=[piece_fx('queen', dx=1, dy=-3, glow=2)]), 0.2),
    ]
    # final: mão para cima chamando a dama gigante
    A['mateCall'] = [
        (P(lean=-2, legF=(16, -8), legB=(-16, 6), armF=(172, 4), armB=(-20, 30), handF='open', head=(0, -0.6),
           pieces=[piece_fx('queen', dy=-4, glow=2)], shout=True), 0.2),
        (P(lean=-2, legF=(16, -8), legB=(-16, 6), armF=(172, 4), armB=(-20, 30), handF='open', head=(0, -0.6),
           pieces=[piece_fx('queen', dy=-4, glow=1)], shout=True), 0.2),
    ]
    # domínio: sinal de mão (mão aberta para cima, a outra no peito)
    A['domain'] = [
        (P(lean=0, legF=(14, -8), legB=(-14, 6), armF=(160, 14), armB=(40, 120), handF='open', head=(0, -0.4),
           pieces=[piece_fx('knight', dy=-4, glow=1)]), 0.2),
        (P(lean=0, legF=(14, -8), legB=(-14, 6), armF=(160, 14), armB=(40, 120), handF='open', head=(0, -0.4),
           pieces=[piece_fx('knight', dy=-4, glow=2)]), 0.2),
    ]
    # entrada: joga o cavalo para cima, pega e entra na guarda
    A['intro'] = [
        (P(lean=2, legF=(8, -4), legB=(-8, 4), armF=(100, 40), armB=(-10, 26), pieces=[piece_fx('knight')]), 0.12),
        (P(lean=1, legF=(8, -4), legB=(-8, 4), armF=(150, 20), armB=(-10, 26), head=(0, -0.4), handF='open',
           pieces=[piece_fx('knight', dy=-9)]), 0.1),
        (P(lean=0, legF=(8, -4), legB=(-8, 4), armF=(150, 20), armB=(-10, 26), head=(0, -0.6), handF='open',
           pieces=[piece_fx('knight', dy=-14)]), 0.12),
        (P(lean=1, legF=(8, -4), legB=(-8, 4), armF=(150, 20), armB=(-10, 26), head=(0, -0.4), handF='open',
           pieces=[piece_fx('knight', dy=-7)]), 0.1),
        (P(lean=2, legF=(8, -4), legB=(-8, 4), armF=(110, 40), armB=(-10, 26), pieces=[piece_fx('knight', glow=2)]), 0.34),
        (P(lean=6, head=(0.3, 0), **STAND, **GUARD), 0.2),
    ]
    return A
