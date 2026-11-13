"""Poses e animações do Ademoir nas duas formas (rig ad_rig2/ad_forms).

Cada animação é uma lista de (pose, duração em s). As poses usam os ângulos do rig: 0 = para baixo,
90 = para a frente, 180 = para cima; braços e pernas são (ângulo do segmento de cima, dobra do de baixo).
'strike' diz o que bate no quadro do golpe ('staff' = ponta do cajado, 'fist' = manopla), para o
gerador medir a caixa do golpe direto no desenho."""
import math

from ad_rig2 import pose


def P(**kw):
    return pose(**kw)


# ================================================================ BASE: andarilho com o cajado
HOLD = dict(armF=(28, 42), armB=(-8, 30), staff=dict(angle=180, t=0.37))          # cajado em pé ao lado
GUARD2 = dict(armF=(58, 76), armB=(30, 92), staff=dict(two=True, ext=12, back=19))  # cajado nas duas mãos, inclinado


def base_anims():
    A = {}
    A['idle'] = [
        (P(lean=3, legF=(8, -4), legB=(-8, 4), **HOLD), 0.32),
        (P(lean=3, legF=(8, -4), legB=(-8, 4), head=(0, 0.4), armF=(28, 44), armB=(-6, 34), staff=dict(angle=179, t=0.37)), 0.26),
        (P(lean=4, legF=(9, -6), legB=(-8, 2), head=(0, 1.0), armF=(30, 44), armB=(-4, 36), staff=dict(angle=178, t=0.36)), 0.32),
        (P(lean=3, legF=(8, -4), legB=(-8, 4), head=(0, 0.4), armF=(28, 44), armB=(-6, 34), staff=dict(angle=179, t=0.37)), 0.26),
    ]
    A['stance'] = [
        (P(lean=8, legF=(22, -16), legB=(-20, 10), head=(0.4, 0), flutter=0.1, **GUARD2), 0.22),
        (P(lean=8, legF=(22, -18), legB=(-20, 8), head=(0.4, 0.5), flutter=0.15, armF=(62, 60), armB=(34, 88), staff=dict(two=True, ext=12, back=19)), 0.2),
        (P(lean=9, legF=(23, -20), legB=(-21, 6), head=(0.4, 1.0), flutter=0.2, armF=(64, 60), armB=(36, 88), staff=dict(two=True, ext=12, back=19)), 0.22),
        (P(lean=8, legF=(22, -18), legB=(-20, 8), head=(0.4, 0.5), flutter=0.15, armF=(62, 60), armB=(34, 88), staff=dict(two=True, ext=12, back=19)), 0.2),
    ]
    walk = []
    for k in range(8):
        ph = k / 8 * 2 * math.pi
        lf = 24 * math.cos(ph)
        kf = -34 * max(0.0, math.sin(ph))
        lb = -24 * math.cos(ph)
        kb = -34 * max(0.0, -math.sin(ph))
        sw = 10 * math.cos(ph)
        walk.append((P(lean=6, legF=(lf, kf), legB=(lb, kb), head=(0, 0.6 * abs(math.sin(ph))),
                       armF=(30 - sw * 0.3, 40), armB=(-6 - sw, 30), flutter=0.35 + 0.15 * abs(math.sin(ph)),
                       staff=dict(angle=176 + sw * 0.4, t=0.36), footF=-8 * max(0.0, math.sin(ph))), 1 / 12))
    A['walk'] = walk
    A['jump'] = [
        (P(lean=6, legF=(30, -60), legB=(-6, -50), armF=(50, 80), armB=(10, 60), staff=dict(angle=150, t=0.42), flutter=0.6, ground=False, hip=(48, 46)), 0.1),
        (P(lean=4, legF=(40, -80), legB=(4, -70), armF=(60, 70), armB=(20, 60), staff=dict(angle=140, t=0.42), flutter=0.8, ground=False, hip=(48, 44)), 0.3),
    ]
    A['fall'] = [
        (P(lean=4, legF=(24, -30), legB=(-12, -24), armF=(50, 60), armB=(-30, 70), staff=dict(angle=160, t=0.42), flutter=-0.2, ground=False, hip=(48, 47)), 0.12),
        (P(lean=4, legF=(14, -14), legB=(-14, -6), armF=(40, 50), armB=(-30, 60), staff=dict(angle=170, t=0.4), flutter=-0.3, ground=False, hip=(48, 49)), 0.3),
    ]
    A['block'] = [(P(lean=-4, legF=(18, -12), legB=(-18, 8), armF=(40, 128), armB=(16, 132), head=(-0.4, 0.4),
                     staff=dict(two=True, ext=14, back=20)), 1.0)]
    A['crouch'] = [(P(lean=14, legF=(70, -112), legB=(-28, -78), armF=(55, 50), armB=(30, 70), head=(0.6, 0),
                      staff=dict(two=True, ext=14, back=16), flutter=0.3), 1.0)]
    A['hurt'] = [
        (P(lean=-14, legF=(16, -8), legB=(-20, 6), head=(-1.2, 0.4), armF=(50, 70), armB=(-40, 40), staff=dict(angle=200, t=0.4), flutter=0.6), 0.1),
        (P(lean=-9, legF=(14, -8), legB=(-18, 6), head=(-0.6, 0.2), armF=(40, 60), armB=(-30, 40), staff=dict(angle=192, t=0.4), flutter=0.4), 0.2),
    ]
    A['hurtHeavy'] = [(P(lean=-24, legF=(22, -10), legB=(-22, 4), head=(-1.8, 0.6), armF=(80, 60), armB=(-60, 30),
                         staff=dict(angle=215, t=0.42), flutter=0.9), 1.0)]
    A['knockFly'] = [(P(lean=8, legF=(30, -30), legB=(10, -40), armF=(150, 20), armB=(-150, -20), staff=dict(angle=120, t=0.4),
                        flutter=0.6, ground=False, hip=(48, 48), spin=1, spinLift=10), 1.0)]
    A['lie'] = [(P(lean=0, legF=(4, -2), legB=(-2, 2), armF=(170, 0), armB=(-170, 0), staff=dict(angle=150, t=0.5, layer='back'),
                   ground=False, hip=(48, 48), spin=1), 1.0)]
    A['getup'] = [
        (P(lean=24, legF=(80, -120), legB=(-10, -100), armF=(40, 30), armB=(10, 40), head=(1, 0.5), staff=dict(angle=170, t=0.25)), 0.14),
        (P(lean=14, legF=(50, -80), legB=(-20, -50), armF=(35, 40), armB=(0, 40), head=(0.6, 0.2), staff=dict(angle=175, t=0.3)), 0.12),
        (P(lean=8, legF=(22, -16), legB=(-20, 10), **GUARD2), 0.1),
    ]
    A['dizzy'] = [
        (P(lean=-6, legF=(12, -6), legB=(-12, 4), head=(-1, 0.6), armF=(40, 20), armB=(-20, 20), staff=dict(angle=196, t=0.38)), 0.34),
        (P(lean=6, legF=(10, -8), legB=(-10, 2), head=(1, 0.2), armF=(30, 30), armB=(-10, 30), staff=dict(angle=166, t=0.38)), 0.34),
    ]
    A['win'] = [
        (P(lean=2, legF=(10, -4), legB=(-10, 4), armF=(170, 6), armB=(-14, 30), staff=dict(angle=180, t=0.36, layer='back'), head=(0, -0.4)), 0.5),
        (P(lean=0, legF=(10, -4), legB=(-10, 4), armF=(165, 10), armB=(-14, 30), staff=dict(angle=140, t=0.5), head=(0, -0.4)), 0.25),
        (P(lean=3, legF=(10, -4), legB=(-10, 4), armF=(30, 40), armB=(-30, 120), staff=dict(angle=180, t=0.37)), 0.5),
    ]
    # ---- golpes (sem rastro: a leitura vem da pose)
    # J: estocada com o cajado (recolhe, estoca, segura, volta)
    A['jab'] = [
        (P(lean=2, legF=(22, -16), legB=(-20, 10), armF=(40, 100), armB=(20, 100), staff=dict(two=True, ext=10, back=22), flutter=0.1), 0.06),
        (P(lean=12, legF=(30, -14), legB=(-26, 10), armF=(84, 4), armB=(66, 30), staff=dict(two=True, ext=8, back=22), flutter=0.4, strike='staff'), 0.06),
        (P(lean=12, legF=(30, -14), legB=(-26, 10), armF=(84, 6), armB=(64, 34), staff=dict(two=True, ext=8, back=22), flutter=0.5, strike='staff'), 0.05),
        (P(lean=8, legF=(24, -16), legB=(-22, 10), armF=(66, 50), armB=(38, 80), staff=dict(two=True, ext=12, back=19), flutter=0.3), 0.09),
    ]
    A['jab_hit'] = (1, 2)
    # J J: golpe de lado (arma atrás do ombro, gira, acerta na altura do peito, passa e volta)
    A['cross'] = [
        (P(lean=-2, legF=(18, -12), legB=(-22, 8), armF=(-30, 120), armB=(-50, 100), staff=dict(two=True, ext=12, back=19), head=(-0.4, 0), flutter=0.1), 0.04),
        (P(lean=6, legF=(26, -16), legB=(-24, 10), armF=(150, 30), armB=(120, 50), staff=dict(two=True, ext=12, back=19, layer='back'), flutter=0.3), 0.03),
        (P(lean=14, legF=(34, -16), legB=(-28, 10), armF=(92, 0), armB=(80, 20), staff=dict(two=True, ext=8, back=22), flutter=0.6, strike='staff'), 0.06),
        (P(lean=16, legF=(34, -16), legB=(-28, 10), armF=(62, 10), armB=(56, 30), staff=dict(two=True, ext=8, back=22), flutter=0.7, strike='staff'), 0.05),
        (P(lean=9, legF=(26, -16), legB=(-22, 10), armF=(62, 58), armB=(36, 86), staff=dict(two=True, ext=12, back=19), flutter=0.4), 0.1),
    ]
    A['cross_hit'] = (2, 3)
    # J J J: pancada de cima (ergue, arqueia, desce, crava no chão à frente, segura, volta)
    A['kick'] = [
        (P(lean=0, legF=(16, -10), legB=(-18, 8), armF=(150, 30), armB=(130, 40), staff=dict(two=True, ext=9, back=21, layer='back'), head=(0, -0.4), flutter=0.1), 0.04),
        (P(lean=-8, legF=(16, -10), legB=(-20, 8), armF=(175, -10), armB=(165, 0), staff=dict(two=True, ext=8, back=22, layer='back'), head=(-0.6, -0.6), flutter=0.2), 0.03),
        (P(lean=14, legF=(34, -24), legB=(-26, 12), armF=(110, -10), armB=(100, 10), staff=dict(two=True, ext=8, back=22), flutter=0.5, strike='staff'), 0.05),
        (P(lean=22, legF=(44, -40), legB=(-30, 10), armF=(60, 10), armB=(56, 20), staff=dict(two=True, ext=9, back=21), head=(1.2, 0.6), flutter=0.8, strike='staff'), 0.07),
        (P(lean=22, legF=(44, -40), legB=(-30, 10), armF=(58, 12), armB=(54, 22), staff=dict(two=True, ext=9, back=21), head=(1.2, 0.6), flutter=0.6), 0.1),
        (P(lean=10, legF=(26, -18), legB=(-22, 10), armF=(62, 58), armB=(36, 86), staff=dict(two=True, ext=9, back=21), flutter=0.3), 0.1),
    ]
    A['kick_hit'] = (2, 3)
    # J no ar: cajado de cima para baixo
    A['airKick'] = [
        (P(lean=-4, legF=(40, -70), legB=(0, -60), armF=(165, 0), armB=(150, 20), staff=dict(two=True, ext=12, back=19, layer='back'), ground=False, hip=(48, 45), flutter=0.6), 0.12),
        (P(lean=10, legF=(30, -50), legB=(-10, -40), armF=(95, -6), armB=(85, 10), staff=dict(two=True, ext=8, back=22), ground=False, hip=(48, 45), flutter=0.8, strike='staff'), 0.1),
        (P(lean=12, legF=(30, -50), legB=(-10, -40), armF=(60, 10), armB=(50, 20), staff=dict(two=True, ext=8, back=22), ground=False, hip=(48, 45), flutter=0.7, strike='staff'), 0.12),
    ]
    A['airKick_hit'] = (1, 2)
    A['grab'] = [
        (P(lean=12, legF=(30, -16), legB=(-24, 10), armF=(88, 0), armB=(-10, 30), staff=dict(angle=170, t=0.4, hand='B', layer='back'), flutter=0.3), 0.08),
        (P(lean=10, legF=(28, -16), legB=(-24, 10), armF=(80, 20), armB=(-10, 30), staff=dict(angle=172, t=0.4, hand='B', layer='back'), flutter=0.3), 0.12),
        (P(lean=4, legF=(22, -16), legB=(-20, 10), armF=(40, 80), armB=(-10, 30), staff=dict(angle=176, t=0.4, hand='B', layer='back'), flutter=0.2), 0.18),
    ]
    # ↓ + J: rasteira com o cajado rente ao chão
    A['sweep'] = [
        (P(lean=10, legF=(66, -110), legB=(-30, -70), armF=(10, 70), armB=(-20, 80), staff=dict(two=True, ext=12, back=20, flip=True, fork='back'), flutter=0.2), 0.04),
        (P(lean=20, legF=(70, -112), legB=(-40, -60), armF=(70, 20), armB=(50, 40), staff=dict(two=True, ext=11, back=20), flutter=0.5), 0.03),
        (P(lean=24, legF=(70, -112), legB=(-44, -56), armF=(84, 10), armB=(70, 20), staff=dict(two=True, ext=9, back=21), flutter=0.7, strike='staff'), 0.07),
        (P(lean=24, legF=(70, -112), legB=(-44, -56), armF=(80, 12), armB=(66, 24), staff=dict(two=True, ext=9, back=21), flutter=0.6, strike='staff'), 0.07),
        (P(lean=14, legF=(70, -112), legB=(-28, -78), armF=(55, 50), armB=(30, 70), staff=dict(two=True, ext=14, back=16), flutter=0.3), 0.14),
    ]
    A['sweep_hit'] = (2, 3)
    # K: Raiz de Corte (ergue o cajado e crava no chão)
    A['rootCast'] = [
        (P(lean=-2, legF=(16, -10), legB=(-18, 8), armF=(160, 10), armB=(150, 20), staff=dict(two=True, ext=6, back=26, flip=True, fork='back', layer='back'), head=(0, -0.4)), 0.05),
        (P(lean=12, legF=(30, -30), legB=(-24, 10), armF=(70, 20), armB=(60, 30), staff=dict(angle=175, t=0.78, hand='F'), flutter=0.4), 0.03),
        (P(lean=16, legF=(40, -50), legB=(-26, 4), armF=(60, 10), armB=(54, 20), staff=dict(angle=178, t=0.82, hand='F'), flutter=0.5, glow='staff'), 0.14),
        (P(lean=14, legF=(38, -46), legB=(-26, 6), armF=(58, 12), armB=(52, 22), staff=dict(angle=178, t=0.82, hand='F'), flutter=0.3, glow='staff'), 0.12),
        (P(lean=8, legF=(22, -16), legB=(-20, 10), **GUARD2), 0.08),
    ]
    A['rootCast_release'] = 2
    # super e domínio
    A['superPose'] = [
        (P(lean=-2, legF=(16, -8), legB=(-16, 6), armF=(172, 4), armB=(160, 16), staff=dict(two=True, ext=12, back=19, layer='back'), head=(0, -0.6), glow='staff'), 0.2),
        (P(lean=-2, legF=(16, -8), legB=(-16, 6), armF=(172, 4), armB=(160, 16), staff=dict(two=True, ext=12, back=19, layer='back'), head=(0, -0.6), glow='staff2'), 0.2),
    ]
    A['oakDash'] = [
        (P(lean=24, legF=(50, -20), legB=(-40, -30), armF=(84, 0), armB=(70, 24), staff=dict(two=True, ext=12, back=19), flutter=0.9, head=(1.4, 0.8)), 0.08),
        (P(lean=26, legF=(30, -40), legB=(-50, -10), armF=(84, 0), armB=(70, 24), staff=dict(two=True, ext=12, back=19), flutter=1.0, head=(1.4, 0.8)), 0.08),
    ]
    A['oakHit1'] = [A['jab'][1]]
    A['oakHit2'] = [A['cross'][2]]
    A['oakHit3'] = [A['kick'][3]]
    A['oakPlant'] = [A['rootCast'][2], A['rootCast'][3]]
    A['domain'] = A['superPose']
    A['intro'] = [
        (P(lean=3, legF=(8, -4), legB=(-8, 4), armF=(160, 20), armB=(-10, 30), staff=dict(angle=90, t=0.5, layer='back'), head=(0, -0.4)), 0.12),
        (P(lean=3, legF=(8, -4), legB=(-8, 4), armF=(160, 20), armB=(-10, 30), staff=dict(angle=135, t=0.5, layer='back'), head=(0, -0.4)), 0.1),
        (P(lean=3, legF=(8, -4), legB=(-8, 4), armF=(160, 20), armB=(-10, 30), staff=dict(angle=180, t=0.5, layer='back'), head=(0, -0.4)), 0.1),
        (P(lean=3, legF=(8, -4), legB=(-8, 4), armF=(160, 20), armB=(-10, 30), staff=dict(angle=225, t=0.5, layer='back'), head=(0, -0.4)), 0.1),
        (P(lean=12, legF=(30, -30), legB=(-24, 10), armF=(70, 20), armB=(60, 30), staff=dict(angle=175, t=0.78, hand='F'), flutter=0.4), 0.3),
        (P(lean=8, legF=(22, -16), legB=(-20, 10), **GUARD2), 0.2),
    ]
    return A



# ================================================================ ARMADURA: punhos de carvalho
AGUARD = dict(armF=(52, 104), armB=(32, 112))     # guarda de lutador: manoplas na altura do queixo
AH = (48.0, 48.0)


def armor_anims():
    A = {}
    A['idle'] = [
        (P(hip=AH, lean=4, legF=(12, -6), legB=(-12, 6), armF=(26, 70), armB=(-8, 64), flutter=0.15), 0.34),
        (P(hip=AH, lean=4, legF=(12, -7), legB=(-12, 5), armF=(26, 72), armB=(-8, 66), head=(0, 0.5), flutter=0.2), 0.26),
        (P(hip=AH, lean=5, legF=(13, -9), legB=(-12, 3), armF=(28, 74), armB=(-6, 68), head=(0, 1.0), flutter=0.25), 0.34),
        (P(hip=AH, lean=4, legF=(12, -7), legB=(-12, 5), armF=(26, 72), armB=(-8, 66), head=(0, 0.5), flutter=0.2), 0.26),
    ]
    A['stance'] = [
        (P(hip=AH, lean=8, legF=(22, -16), legB=(-20, 10), flutter=0.2, **AGUARD), 0.22),
        (P(hip=AH, lean=8, legF=(22, -18), legB=(-20, 8), head=(0, 0.5), flutter=0.25, armF=(52, 106), armB=(32, 114)), 0.2),
        (P(hip=AH, lean=9, legF=(23, -20), legB=(-21, 6), head=(0, 1.0), flutter=0.3, armF=(54, 108), armB=(34, 116)), 0.22),
        (P(hip=AH, lean=8, legF=(22, -18), legB=(-20, 8), head=(0, 0.5), flutter=0.25, armF=(52, 106), armB=(32, 114)), 0.2),
    ]
    walk = []
    for k in range(8):
        ph = k / 8 * 2 * math.pi
        lf = 22 * math.cos(ph)
        kf = -30 * max(0.0, math.sin(ph))
        lb = -22 * math.cos(ph)
        kb = -30 * max(0.0, -math.sin(ph))
        sw = 8 * math.cos(ph)
        walk.append((P(hip=AH, lean=8, legF=(lf, kf), legB=(lb, kb), head=(0, 0.7 * abs(math.sin(ph))),
                       armF=(50 - sw, 104), armB=(30 + sw, 112), flutter=0.4 + 0.2 * abs(math.sin(ph)),
                       footF=-8 * max(0.0, math.sin(ph))), 1 / 11))
    A['walk'] = walk
    A['jump'] = [
        (P(lean=6, legF=(30, -60), legB=(-6, -50), armF=(60, 100), armB=(40, 110), flutter=0.7, ground=False, hip=(48, 44)), 0.1),
        (P(lean=4, legF=(40, -80), legB=(4, -70), armF=(70, 90), armB=(50, 100), flutter=0.9, ground=False, hip=(48, 42)), 0.3),
    ]
    A['fall'] = [
        (P(lean=4, legF=(24, -30), legB=(-12, -24), armF=(70, 70), armB=(-40, 60), flutter=-0.3, ground=False, hip=(48, 45)), 0.12),
        (P(lean=4, legF=(14, -14), legB=(-14, -6), armF=(50, 60), armB=(-40, 50), flutter=-0.4, ground=False, hip=(48, 47)), 0.3),
    ]
    # defesa: antebraços cruzados na frente do elmo
    A['block'] = [(P(hip=AH, lean=-2, legF=(18, -12), legB=(-18, 8), armF=(40, 128), armB=(56, 118), head=(-0.4, 0.3), flutter=0.1), 1.0)]
    A['crouch'] = [(P(hip=AH, lean=16, legF=(70, -112), legB=(-28, -78), armF=(60, 100), armB=(40, 110), head=(0.6, 0), flutter=0.3), 1.0)]
    A['hurt'] = [
        (P(hip=AH, lean=-14, legF=(16, -8), legB=(-20, 6), head=(-1.2, 0.4), armF=(60, 40), armB=(-40, 40), flutter=0.7), 0.1),
        (P(hip=AH, lean=-9, legF=(14, -8), legB=(-18, 6), head=(-0.6, 0.2), armF=(50, 60), armB=(-30, 50), flutter=0.5), 0.2),
    ]
    A['hurtHeavy'] = [(P(hip=AH, lean=-22, legF=(22, -10), legB=(-22, 4), head=(-1.8, 0.6), armF=(90, 40), armB=(-70, 30), flutter=1.0), 1.0)]
    A['knockFly'] = [(P(lean=8, legF=(30, -30), legB=(10, -40), armF=(150, 20), armB=(-150, -20), flutter=0.6,
                        ground=False, hip=(48, 46), spin=1, spinLift=10), 1.0)]
    A['lie'] = [(P(lean=0, legF=(4, -2), legB=(-2, 2), armF=(170, 0), armB=(-170, 0), ground=False, hip=(48, 46), spin=1), 1.0)]
    A['getup'] = [
        (P(hip=AH, lean=26, legF=(80, -120), legB=(-10, -100), armF=(30, 30), armB=(10, 40), head=(1, 0.5)), 0.14),
        (P(hip=AH, lean=14, legF=(50, -80), legB=(-20, -50), armF=(40, 60), armB=(10, 60), head=(0.6, 0.2)), 0.12),
        (P(hip=AH, lean=8, legF=(22, -16), legB=(-20, 10), **AGUARD), 0.1),
    ]
    A['dizzy'] = [
        (P(hip=AH, lean=-6, legF=(12, -6), legB=(-12, 4), head=(-1, 0.6), armF=(40, 30), armB=(-20, 30)), 0.34),
        (P(hip=AH, lean=6, legF=(10, -8), legB=(-10, 2), head=(1, 0.2), armF=(30, 40), armB=(-10, 40)), 0.34),
    ]
    A['win'] = [
        (P(hip=AH, lean=2, legF=(12, -4), legB=(-12, 4), armF=(126, 54), armB=(-20, 60), head=(0, -0.4), flutter=0.4, glow='fist'), 0.5),
        (P(hip=AH, lean=2, legF=(12, -4), legB=(-12, 4), armF=(134, 46), armB=(-20, 60), head=(0, -0.6), flutter=0.6, glow='fist2'), 0.25),
        (P(hip=AH, lean=4, legF=(16, -6), legB=(-16, 6), armF=(70, 110), armB=(60, 116), flutter=0.3), 0.5),
    ]
    # J: soco reto de manopla
    A['jab'] = [
        (P(hip=AH, lean=4, legF=(22, -16), legB=(-20, 10), armF=(40, 120), armB=(32, 112), flutter=0.2), 0.06),
        (P(hip=AH, lean=14, legF=(30, -14), legB=(-26, 10), armF=(88, 2), armB=(20, 120), flutter=0.5, strike='fist'), 0.06),
        (P(hip=AH, lean=14, legF=(30, -14), legB=(-26, 10), armF=(88, 4), armB=(22, 118), flutter=0.6, strike='fist'), 0.05),
        (P(hip=AH, lean=9, legF=(24, -16), legB=(-22, 10), armF=(60, 90), armB=(32, 112), flutter=0.4), 0.09),
    ]
    A['jab_hit'] = (1, 2)
    # J J: gancho largo (puxa para trás, gira o tronco, acerta, passa)
    A['cross'] = [
        (P(hip=AH, lean=-4, legF=(18, -12), legB=(-22, 8), armF=(-40, 110), armB=(40, 110), head=(-0.4, 0), flutter=0.1), 0.04),
        (P(hip=AH, lean=8, legF=(26, -16), legB=(-24, 10), armF=(40, 70), armB=(30, 110), flutter=0.3), 0.03),
        (P(hip=AH, lean=16, legF=(34, -16), legB=(-28, 10), armF=(84, 18), armB=(20, 116), flutter=0.7, strike='fist'), 0.06),
        (P(hip=AH, lean=18, legF=(34, -16), legB=(-28, 10), armF=(96, 30), armB=(20, 116), flutter=0.8, strike='fist'), 0.05),
        (P(hip=AH, lean=10, legF=(26, -16), legB=(-22, 10), armF=(56, 100), armB=(32, 112), flutter=0.4), 0.1),
    ]
    A['cross_hit'] = (2, 3)
    # J J J: martelo de duas manoplas (ergue, arqueia, desce, bate no chão à frente)
    A['kick'] = [
        (P(hip=AH, lean=-4, legF=(16, -10), legB=(-18, 8), armF=(-30, 60), armB=(-20, 70), head=(-0.3, -0.2), flutter=0.2), 0.04),
        (P(hip=AH, lean=-10, legF=(16, -10), legB=(-20, 8), armF=(138, 44), armB=(128, 50), head=(-0.6, -0.6), flutter=0.3), 0.03),
        (P(hip=AH, lean=14, legF=(34, -24), legB=(-26, 12), armF=(110, -20), armB=(104, -16), flutter=0.6, strike='fist'), 0.05),
        (P(hip=AH, lean=26, legF=(48, -50), legB=(-30, 8), armF=(60, -6), armB=(56, -4), head=(1.2, 0.6), flutter=0.9, strike='fist'), 0.07),
        (P(hip=AH, lean=26, legF=(48, -50), legB=(-30, 8), armF=(58, -4), armB=(54, -2), head=(1.2, 0.6), flutter=0.6), 0.1),
        (P(hip=AH, lean=10, legF=(26, -18), legB=(-22, 10), armF=(56, 100), armB=(32, 112), flutter=0.3), 0.1),
    ]
    A['kick_hit'] = (2, 3)
    A['airKick'] = [
        (P(lean=-8, legF=(40, -70), legB=(0, -60), armF=(138, 44), armB=(128, 50), ground=False, hip=(48, 43), flutter=0.7), 0.12),
        (P(lean=12, legF=(30, -50), legB=(-10, -40), armF=(100, -10), armB=(94, -6), ground=False, hip=(48, 43), flutter=0.9, strike='fist'), 0.1),
        (P(lean=16, legF=(30, -50), legB=(-10, -40), armF=(66, -4), armB=(60, -2), ground=False, hip=(48, 43), flutter=0.8, strike='fist'), 0.12),
    ]
    A['airKick_hit'] = (1, 2)
    A['grab'] = [
        (P(hip=AH, lean=12, legF=(30, -16), legB=(-24, 10), armF=(90, 0), armB=(70, 30), flutter=0.4), 0.08),
        (P(hip=AH, lean=10, legF=(28, -16), legB=(-24, 10), armF=(80, 30), armB=(64, 40), flutter=0.4), 0.12),
        (P(hip=AH, lean=4, legF=(22, -16), legB=(-20, 10), armF=(40, 100), armB=(30, 110), flutter=0.3), 0.18),
    ]
    # ↓ + J: soco baixo rente ao chão
    A['sweep'] = [
        (P(hip=AH, lean=12, legF=(66, -110), legB=(-30, -70), armF=(20, 110), armB=(30, 110), flutter=0.3), 0.04),
        (P(hip=AH, lean=22, legF=(70, -112), legB=(-40, -60), armF=(60, 20), armB=(30, 110), flutter=0.5), 0.03),
        (P(hip=AH, lean=26, legF=(70, -112), legB=(-44, -56), armF=(76, 4), armB=(30, 110), flutter=0.8, strike='fist'), 0.07),
        (P(hip=AH, lean=26, legF=(70, -112), legB=(-44, -56), armF=(74, 6), armB=(30, 110), flutter=0.6, strike='fist'), 0.07),
        (P(hip=AH, lean=16, legF=(70, -112), legB=(-28, -78), armF=(60, 100), armB=(40, 110), flutter=0.3), 0.14),
    ]
    A['sweep_hit'] = (2, 3)
    # K: Raiz de Corte na forma de armadura: soco no chão
    A['rootCast'] = [
        (P(hip=AH, lean=-6, legF=(16, -10), legB=(-18, 8), armF=(136, 46), armB=(30, 110), head=(0, -0.4), flutter=0.2, glow='fist'), 0.05),
        (P(hip=AH, lean=18, legF=(36, -40), legB=(-24, 10), armF=(70, -20), armB=(30, 110), flutter=0.5), 0.03),
        (P(hip=AH, lean=26, legF=(50, -70), legB=(-28, 0), armF=(36, -10), armB=(30, 100), head=(1, 0.6), flutter=0.7, glow='fist'), 0.14),
        (P(hip=AH, lean=24, legF=(48, -66), legB=(-28, 2), armF=(36, -8), armB=(30, 100), head=(1, 0.6), flutter=0.4, glow='fist'), 0.12),
        (P(hip=AH, lean=8, legF=(22, -16), legB=(-20, 10), **AGUARD), 0.08),
    ]
    A['rootCast_release'] = 2
    # a forma acabou de vestir: pousa firme
    A['armorCast'] = [
        (P(hip=AH, lean=6, legF=(24, -24), legB=(-22, 8), armF=(40, 60), armB=(20, 70), flutter=0.8, glow='body'), 0.14),
        (P(hip=AH, lean=8, legF=(22, -16), legB=(-20, 10), flutter=0.3, **AGUARD), 0.12),
    ]
    A['superPose'] = [
        (P(hip=AH, lean=2, legF=(18, -10), legB=(-18, 8), armF=(130, 50), armB=(30, 110), head=(0, -0.6), glow='fist', flutter=0.5), 0.2),
        (P(hip=AH, lean=2, legF=(18, -10), legB=(-18, 8), armF=(130, 50), armB=(30, 110), head=(0, -0.6), glow='fist2', flutter=0.7), 0.2),
    ]
    A['oakDash'] = [
        (P(hip=AH, lean=26, legF=(50, -20), legB=(-40, -30), armF=(88, 0), armB=(20, 120), flutter=1.0, head=(1.4, 0.8)), 0.08),
        (P(hip=AH, lean=28, legF=(30, -40), legB=(-50, -10), armF=(88, 0), armB=(20, 120), flutter=1.0, head=(1.4, 0.8)), 0.08),
    ]
    A['oakHit1'] = [A['jab'][1]]
    A['oakHit2'] = [A['cross'][2]]
    A['oakHit3'] = [A['kick'][3]]
    A['oakPlant'] = [A['rootCast'][2], A['rootCast'][3]]
    A['domain'] = A['superPose']
    A['intro'] = A['win']
    return A
