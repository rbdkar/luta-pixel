"""Madara v2 (com a cuia de chimarrão): folhas do ChatGPT em src_v2/sprites → assets/sprites/madara.png,
js/sprites-madara.js e a Sombra.

Diferente da v1, as folhas não seguem a grade: os quadros são achados por componentes, agrupados em linhas
pelo centro vertical e ordenados da esquerda para a direita. A folha 07 veio maior (personagem ~30% mais
alto): é reduzida pelo fator que deixa o personagem em pé da mesma altura das outras.
Ajustes de pixel (cabelo preto, cuia, efeitos soltos) ficam em retouch_v2.py e são aplicados aqui.

  python3 dev/art/madara/build_v2.py          gera tudo
  python3 dev/art/madara/build_v2.py prev     só as folhas de conferência em /tmp/v2/
  python3 dev/art/madara/build_v2.py refazer  refaz também as animações aprovadas (regrava corrigidos/)
"""
import json
import pickle
import os
import sys

import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import build as B   # noqa: E402  (funções da v1: alinhamento, célula, paleta, Sombra)

SRC = os.path.join(HERE, 'src_v2', 'sprites')
ROOT = B.ROOT
MAG = B.MAG

# folha → linhas → (animação, nº de quadros); None = linha ignorada (rasteira antiga)
LAYOUT = {
    '01_parado_guarda_andar': [('idle', 6), ('stance', 6), ('walk', 6), ('walkBack', 6)],
    '02_pulo_agachar_defesa_tonto': [('jumpAll', 6), ('crouchAll', 4), ('blockAll', 6), ('dizzy', 6)],
    '03_dano_queda_levantar': [('hurt', 4), ('hurtHeavy', 4), ('down', 6), ('getup', 4)],
    '04_socos_chutes': [('jab', 6), ('cross', 6), ('kick', 6), ('airKick', 6)],
    '05_rasteira_original_e_agarrao': [(None, 6), ('grab', 6)],
    '06_rasteira_corrigida': [('sweep', 6)],
    '07_vitoria_entrada': [('win', 6), ('intro', 6)],
    # Gole Revigorante (1º especial): a linha 1 repete a vitória (fica de fora); a 2 é o gole pela bomba
    '08_gole_revigorante': [(None, 6), ('chimarrao', 6)],
    # Chicote Escaldante (2º especial): poses do chicote (o efeito de água é desenhado à parte)
    '09_chicote_escaldante': [('chicote', 6), ('chicoteFim', 2)],
}
SCALE_REF = ('01_parado_guarda_andar', 'idle')      # altura em pé de referência
SCALE_FIT = {'07_vitoria_entrada': ('win', 'intro'), '08_gole_revigorante': ('chimarrao',),
             '09_chicote_escaldante': ('chicote', 'chicoteFim')}  # folhas reescaladas para a altura da referência


def key_full(path):
    """Fundo magenta → alfa (com 'despill'), na resolução da folha."""
    a = np.array(Image.open(path).convert('RGB')).astype(np.float64)
    d = np.sqrt(((a - MAG) ** 2).sum(2))
    alpha = np.clip((d - 60.0) / (170.0 - 60.0), 0, 1)
    with np.errstate(divide='ignore', invalid='ignore'):
        fg = (a - (1 - alpha[..., None]) * MAG) / np.maximum(alpha[..., None], 1e-6)
    fg = np.clip(np.nan_to_num(fg), 0, 255)
    bad = (B.spill(a) > 5) & (alpha > 0)
    t = np.clip((a[..., 0] - B.OUTLINE[0]) / (MAG[0] - B.OUTLINE[0]), 0, 1)
    fg[bad] = B.OUTLINE
    alpha = np.where(bad, alpha * (1 - t), alpha)
    return fg, alpha


def reduce(fg, alpha, f):
    """Redução por média de área (alfa pré-multiplicado), fator f (2 = cada 2×2 vira 1 pixel)."""
    H, W = alpha.shape
    w, h = int(round(W / f)), int(round(H / f))
    pm = fg * alpha[..., None]
    chans = []
    for k in range(3):
        chans.append(np.array(Image.fromarray(pm[..., k].astype(np.float32), 'F').resize((w, h), Image.BOX)))
    a2 = np.array(Image.fromarray(alpha.astype(np.float32), 'F').resize((w, h), Image.BOX))
    pm2 = np.stack(chans, -1)
    with np.errstate(divide='ignore', invalid='ignore'):
        rgb = np.clip(np.nan_to_num(pm2 / np.maximum(a2[..., None], 1e-6)), 0, 255)
    op = a2 >= 0.5
    rgb[op & (B.spill(rgb) > 5)] = B.OUTLINE
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = rgb.round().astype(np.uint8)
    out[..., 3] = op * 255
    return out


def components(art):
    op = art[..., 3] > 0
    lab, n = ndimage.label(ndimage.binary_dilation(op, iterations=2))
    out = []
    for i, sl in enumerate(ndimage.find_objects(lab), 1):
        m = (lab[sl] == i) & op[sl]
        a = int(m.sum())
        if a < 3:
            continue
        out.append({'sl': sl, 'm': m, 'area': a, 'cy': sl[0].start + np.nonzero(m)[0].mean(),
                    'cx': sl[1].start + np.nonzero(m)[1].mean()})
    return out


def frames_of(art, rows):
    """Quadros da folha, na ordem das linhas pedidas; pedaços pequenos vão para o quadro mais perto."""
    comps = components(art)
    big = sorted([c for c in comps if c['area'] > 400], key=lambda c: c['cy'])
    small = [c for c in comps if c['area'] <= 400]
    # linhas: corta onde o centro vertical salta mais de 40 px
    groups, cur = [], [big[0]]
    for c in big[1:]:
        if c['cy'] - cur[-1]['cy'] > 40:
            groups.append(cur)
            cur = [c]
        else:
            cur.append(c)
    groups.append(cur)
    assert len(groups) == len(rows), (len(groups), rows)
    frames = []
    for g, (anim, n) in zip(groups, rows):
        g = sorted(g, key=lambda c: c['cx'])
        assert len(g) == n, (anim, len(g), n)
        for k, c in enumerate(g):
            c['parts'] = [c]
            frames.append((anim, k, c))
    bigs = [c for _, _, c in frames]
    for s in small:
        def dist(c):
            (y0, y1), (x0, x1) = (c['sl'][0].start, c['sl'][0].stop), (c['sl'][1].start, c['sl'][1].stop)
            dy = max(0, y0 - s['cy'], s['cy'] - y1)
            dx = max(0, x0 - s['cx'], s['cx'] - x1)
            return np.hypot(dx, dy)
        near = min(bigs, key=dist)
        s['dist'] = dist(near)
        near['parts'].append(s)
    out = []
    for anim, k, c in frames:
        parts = c['parts']
        y0 = min(p['sl'][0].start for p in parts); y1 = max(p['sl'][0].stop for p in parts)
        x0 = min(p['sl'][1].start for p in parts); x1 = max(p['sl'][1].stop for p in parts)
        img = np.zeros((y1 - y0, x1 - x0, 4), np.uint8)
        for p in parts:
            s = p['sl']
            sub = art[s].copy()
            sub[~p['m']] = 0
            dst = img[s[0].start - y0:s[0].stop - y0, s[1].start - x0:s[1].stop - x0]
            dst[p['m']] = sub[p['m']]
        out.append((anim, k, img, [(p['area'], round(p.get('dist', 0), 1)) for p in parts[1:]]))
    return out


def height(img):
    return int((img[..., 3] > 0).any(1).sum())


def extract():
    """{(anim, k): imagem RGBA na escala comum} e o log dos pedaços soltos."""
    keyed = {name: key_full(os.path.join(SRC, name + '.png')) for name in LAYOUT}
    base = {}
    for name, rows in LAYOUT.items():
        fg, al = keyed[name]
        base[name] = frames_of(reduce(fg, al, 2.0), [r for r in rows])
    ref = np.median([height(img) for a, k, img, _ in base[SCALE_REF[0]] if a == SCALE_REF[1]])
    frames, extra, scale = {}, {}, {}
    for name, rows in LAYOUT.items():
        lst = base[name]
        f = 2.0
        if name in SCALE_FIT:
            h = np.median([height(img) for a, k, img, _ in lst if a in SCALE_FIT[name]])
            f = 2.0 * h / ref
            fg, al = keyed[name]
            lst = frames_of(reduce(fg, al, f), rows)
        scale[name] = round(f, 3)
        for anim, k, img, parts in lst:
            if anim is None:
                continue
            frames[(anim, k)] = img
            if parts:
                extra[(anim, k)] = parts
    return frames, extra, scale, ref


def contact(frames, path, z=3, cols=12, bg=(58, 62, 80)):
    keys = list(frames)
    cw = max(f.shape[1] for f in frames.values()) + 6
    ch = max(f.shape[0] for f in frames.values()) + 6
    rows = (len(keys) + cols - 1) // cols
    sheet = Image.new('RGBA', (cols * cw, rows * ch), bg + (255,))
    for i, key in enumerate(keys):
        img = Image.fromarray(frames[key])
        r, c = divmod(i, cols)
        sheet.alpha_composite(img, (c * cw + (cw - img.width) // 2, r * ch + ch - img.height - 3))
    sheet = sheet.resize((sheet.width * z, sheet.height * z), Image.NEAREST)
    sheet.save(path)


# ------------------------------------------------------------------ retoques (pixel a pixel, por regra)
from skimage.color import rgb2lab, lab2rgb   # noqa: E402

SHEET_OF = {a: name[:2] for name, rows in LAYOUT.items() for a, n in rows if a}
UPRIGHT = {'idle', 'stance', 'walk', 'walkBack', 'blockAll', 'hurt', 'hurtHeavy', 'jab', 'cross', 'kick', 'win',
           'intro', 'grab', 'dizzy', 'crouchAll', 'chimarrao', 'chicote', 'chicoteFim'}
# cabelo preto: preto, cinza-carvão e reflexos acinzentados (degraus pela claridade L* do pixel)
HAIR_RAMP = [(13, 12, 17), (24, 23, 30), (37, 36, 46), (54, 53, 66), (80, 79, 94)]
HAIR_CUTS = [13, 21, 29, 39]
# quadros com riscos de efeito desenhados (impacto, poeira, vapor): os riscos claros soltos saem
EFFECT_FRAMES = {('hurt', 1), ('down', 3), ('win', 4)}


def labof(img):
    return rgb2lab(img[..., :3] / 255.)


def unify_colors(frames):
    """Mesmo tom em todas as folhas: desloca a* e b* de cada folha para a média das folhas 02–07
    (a 01 veio com calça e colete arroxeados e camisa rosada; a 06, mais amarelada)."""
    acc = {}
    for (a, k), img in frames.items():
        m = img[..., 3] > 0
        acc.setdefault(SHEET_OF[a], []).append(labof(img)[m])
    mean = {s: np.concatenate(v).mean(0) for s, v in acc.items()}
    target = np.mean([mean[s] for s in ('02', '03', '04', '05', '06', '07')], 0)
    out = {}
    for key, img in frames.items():
        s = SHEET_OF[key[0]]
        lab = labof(img)
        lab[..., 1] += target[1] - mean[s][1]
        lab[..., 2] += target[2] - mean[s][2]
        rgb = np.clip(lab2rgb(lab) * 255, 0, 255).round().astype(np.uint8)
        o = img.copy()
        m = o[..., 3] > 0
        o[..., :3][m] = rgb[m]
        out[key] = o
    return out, {s: (round(target[1] - v[1], 1), round(target[2] - v[2], 1)) for s, v in mean.items()}


def drop_effects(key, img):
    """Riscos claros soltos (efeito de impacto/poeira/vapor) somem; o resto fica como está."""
    if key not in EFFECT_FRAMES:
        return img, 0
    op = img[..., 3] > 0
    lab, n = ndimage.label(op, structure=np.ones((3, 3)))
    sz = ndimage.sum(op, lab, range(1, n + 1))
    main = 1 + int(np.argmax(sz))
    o = img.copy()
    gone = 0
    for i in range(1, n + 1):
        if i == main:
            continue
        comp = lab == i
        if sz[i - 1] < 80:     # (os riscos do impacto têm contorno escuro: vale pelo tamanho, não pela cor)
            o[comp] = 0
            gone += int(sz[i - 1])
    return o, gone


def _hue_mask(img, lab):
    m = img[..., 3] > 0
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    return m & (lab[..., 0] > 8) & (lab[..., 0] < 60) & (hue < 18) & (lab[..., 1] > 4)


def _scan_mask(img, lab, frac):
    """Folha 01 (cabelo e colete com a mesma cor): o escuro acima do primeiro claro (pele/camisa) de cada
    coluna. Nas colunas sem nenhum claro (as costas, atrás do braço), o cabelo para na linha do ombro:
    abaixo dela o escuro é o colete."""
    m = img[..., 3] > 0
    light = m & (lab[..., 0] > 45)
    ys = np.nonzero(m.any(1))[0]
    top, h = ys.min(), ys.max() - ys.min()
    lim = top + int(h * frac)
    # linha do ombro: o claro mais alto (manga/ombro) nas colunas de trás da cabeça
    head_cols = np.nonzero(m[top:top + int(h * 0.12)].any(0))[0]
    head_cx = (head_cols.min() + head_cols.max()) / 2 if len(head_cols) else m.shape[1] / 2
    firsts = []
    for x in range(m.shape[1]):
        if x >= head_cx - 4:
            continue
        lt = np.nonzero(light[top + int(h * 0.12):lim, x])[0]
        if len(lt):
            firsts.append(top + int(h * 0.12) + lt[0])
    shoulder = min(firsts) + 2 if firsts else lim
    out = np.zeros_like(m)
    for x in range(m.shape[1]):
        lt = np.nonzero(light[:lim, x])[0]
        stop = lt[0] if len(lt) else min(lim, shoulder)
        out[:stop, x] = m[:stop, x] & (lab[:stop, x, 0] > 6)
    return out


def _keep_head(mask, upright, top, h):
    lab, n = ndimage.label(mask, structure=np.ones((3, 3)))
    if n == 0:
        return mask
    idx = np.arange(1, n + 1)
    sz = ndimage.sum(mask, lab, idx)
    cy = np.array(ndimage.center_of_mass(mask, lab, idx))[:, 0]
    main = idx[np.argmax(sz)]
    keep = lab == main
    near = ndimage.binary_dilation(keep, iterations=5)
    for i, s, y in zip(idx, sz, cy):
        if i == main:
            continue
        comp = lab == i
        if (comp & near).any() or (s >= 25 and (not upright or y < top + 0.45 * h)):
            keep |= comp
    return keep


K8 = np.ones((3, 3), int)
K8[1, 1] = 0


LYING = {'down', 'getup'}     # quadros com a cabeça de lado (o resto tem a cabeça em cima)


def shoulder_line(m, light, top, h):
    """Linha do ombro: o claro mais alto (manga, ombro, gola) nas colunas de trás da cabeça."""
    head_cols = np.nonzero(m[top:top + max(3, int(h * 0.12))].any(0))[0]
    head_cx = (head_cols.min() + head_cols.max()) / 2 if len(head_cols) else m.shape[1] / 2
    y0 = top + int(h * 0.12)
    firsts = []
    for x in range(int(head_cx) - 4):
        lt = np.nonzero(light[y0:top + int(h * 0.6), x])[0]
        if len(lt):
            firsts.append(y0 + lt[0])
    return (min(firsts) if firsts else top + int(h * 0.3)), head_cx


def hair_mask(key, img):
    """Máscara do cabelo:
    1. núcleo: tom roxo do cabelo (folhas 02–08) ou o escuro acima da pele/ombro (folha 01);
    2. só os pedaços ligados à cabeça;
    3. com a cabeça em cima (quase todos os quadros), nos 55% de cima: pixels escuros/médios de tom
       marrom-avermelhado ligados ao núcleo também são cabelo (mechas e pontas); o colete, de tom mais
       amarelado, não entra. Na folha 01 o cabelo para na linha do ombro;
    4. deitado (queda, levantar): o núcleo cresce 2 px só para escuros com tom de cabelo;
    5. reflexos: pixel que não é pele clara e está cercado de cabelo (5 de 8 vizinhos) vira cabelo;
       buraquinhos fechados (até 12 px, sem claros) também."""
    lab = labof(img)
    m = img[..., 3] > 0
    L = lab[..., 0]
    C = np.hypot(lab[..., 1], lab[..., 2])
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    ys = np.nonzero(m.any(1))[0]
    top, h = ys.min(), ys.max() - ys.min()
    rows = np.arange(m.shape[0])[:, None]
    light = m & (L > 45)
    skin_light = (L > 62) | ((L > 48) & (hue > 35) & (hue < 80) & (C > 18))
    lying = key[0] in LYING
    up = not lying
    if SHEET_OF[key[0]] == '01':
        base = _scan_mask(img, lab, 0.30)
    else:
        base = _hue_mask(img, lab)
    if up:
        zone = rows < top + 0.55 * h
        if SHEET_OF[key[0]] == '01':
            # folha 01: cabelo e colete da mesma cor; o cabelo não desce abaixo da linha do ombro
            sh, _ = shoulder_line(m, light, top, h)
            zone &= rows < sh + 2
        base &= zone
        base = _keep_head(base, True, top, h)
        # mechas de tom marrom-avermelhado ligadas ao cabelo; o colete (tom mais amarelado) fica de fora
        region = m & zone & ~skin_light & (L > 6) & (L < 56) & (hue < 26) & (C >= 5)
        lab_r, n_r = ndimage.label(region | base, structure=np.ones((3, 3)))
        touch = np.unique(lab_r[base])
        base |= np.isin(lab_r, touch[touch > 0]) & region
    else:
        zone = np.ones_like(m)
        base = _keep_head(base, False, top, h)
        hairish = m & (L > 6) & (L < 40) & ((C < 7) | (hue < 20))
        for _ in range(2):
            base |= ndimage.binary_dilation(base) & hairish
    for _ in range(3):
        nb = ndimage.convolve(base.astype(int), K8, mode='constant')
        # cercado de cabelo: 5 vizinhos bastam; reflexo laranja (tom de pele) precisa de 6 e não pode ser claro
        add = m & zone & ~base & (((nb >= 5) & ~skin_light) | ((nb >= 6) & (L <= 66)))
        if not add.any():
            break
        base |= add
    holes = ndimage.binary_fill_holes(base) & ~base & m
    hl, hn = ndimage.label(holes)
    for k in range(1, hn + 1):
        comp = hl == k
        if comp.sum() <= 12 and not (comp & skin_light).any():
            base |= comp
    return base & m


# Chicote Escaldante: as mechas que voam para trás têm o mesmo marrom escuro do colete, então a cor sozinha
# não separa. Nessas poses, dentro de uma caixa atrás/acima da cabeça (coordenadas da célula 209×133), os
# escuros ligados ao cabelo também viram cabelo. O colete fica fora das caixas.
HAIR_EXTRA = {   # caixas onde procurar; 'fora' = rosto e pescoço (a sombra da pele tem o mesmo marrom)
    ('chicote', 0): {'em': [(82, 8, 112, 38)], 'fora': [(100, 16, 116, 40)]},
    ('chicote', 1): {'em': [(80, 10, 112, 38)], 'fora': [(98, 18, 116, 40)]},
    ('chicote', 2): {'em': [(88, 8, 118, 40)], 'fora': [(79, 21, 97, 40)]},
    ('chicote', 3): {'em': [(52, 10, 86, 64), (96, 4, 109, 34)], 'fora': [(85, 14, 97, 41)]},
    ('chicote', 4): {'em': [(68, 10, 116, 40)], 'fora': [(114, 30, 133, 47)]},
    ('chicote', 5): {'em': [(86, 12, 134, 46)], 'fora': [(115, 32, 134, 48)]},
    ('chicoteFim', 0): {'em': [(72, 12, 110, 42)], 'fora': [(96, 22, 112, 44)]},
    ('chicoteFim', 1): {'em': [(70, 10, 120, 42)], 'fora': [(100, 20, 120, 44)]},
}


def hair_extra(cell, hair, box):
    """Cabelo a mais dentro da caixa: escuros (não pele) ligados ao cabelo e o que estiver cercado por ele."""
    lab = labof(cell)
    m = cell[..., 3] > 0
    L = lab[..., 0]
    C = np.hypot(lab[..., 1], lab[..., 2])
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    inside = np.zeros_like(m)
    for x0, y0, x1, y1 in box['em']:
        inside[y0:y1, x0:x1] = True
    for x0, y0, x1, y1 in box.get('fora', []):
        inside[y0:y1, x0:x1] = False
    skin_light = (L > 62) | ((L > 48) & (hue > 35) & (hue < 80) & (C > 18))
    cand = m & inside & ~skin_light & (L < 40)     # (o rosto e o pescoço ficam fora das caixas)
    lab_r, _ = ndimage.label(cand | (hair & inside), structure=np.ones((3, 3)))
    touch = np.unique(lab_r[hair & inside])
    add = np.isin(lab_r, touch[touch > 0]) & cand & ~hair
    full = hair | add
    for _ in range(2):
        nb = ndimage.convolve(full.astype(int), K8, mode='constant')
        more = m & inside & ~full & (((nb >= 5) & (L <= 70)) | ((nb >= 4) & (L <= 75) & (hue < 70)))
        if not more.any():
            break
        full |= more
    return full & m


# Acabamento do cabelo na folha final (vale para todos os quadros, inclusive os aprovados). O cabelo é achado
# pela cor (a rampa HAIR_RAMP só existe no cabelo) e recebe:
# 1. contorno: o contorno avermelhado do desenho original em volta do cabelo (e nas pontas finas) vira o tom mais
#    escuro da rampa — some o halo marrom em volta do cabelo preto;
# 2. mechas: marrom escuro com 3+ vizinhos de cabelo (franja sobre o rosto, mechas atrás do pescoço) vira cabelo;
# 3. ilhas: pixel cercado de cabelo (5 de 8 vizinhos, sem ser claro) vira cabelo (pontinhos laranja/marrons);
# 4. rampa final com um pouco mais de contraste nos dois tons claros, para os fios aparecerem.
HAIR_FINAL = [(12, 11, 17), (24, 23, 31), (38, 38, 49), (57, 58, 74), (86, 89, 110)]


def polish_hair(cell):
    op = cell[..., 3] > 0
    ramp = np.array(HAIR_RAMP)
    H = op & (cell[..., :3][..., None, :] == ramp[None, None]).all(-1).any(-1)
    if not H.any():
        return cell, 0
    lab = labof(cell)
    L = lab[..., 0]
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    nb = lambda m: ndimage.convolve(m.astype(int), K8, mode='constant')
    out = cell.copy()
    empty = nb(~op)
    nbH = nb(H)
    edge = op & ~H & (L < 22) & (nbH >= 2) & ((empty >= 1) | (nbH >= 4))
    hair = H | edge
    for _ in range(3):
        tip = op & ~hair & (L < 22) & (nb(hair) >= 1) & (nb(~op) >= 3)
        edge |= tip
        hair |= tip
    strands = np.zeros_like(H)
    for _ in range(2):
        add = op & ~hair & (L >= 8) & (L < 32) & (hue > 10) & (hue < 55) & (nb(hair) >= 3)
        strands |= add
        hair |= add
    isl = op & ~hair & (nb(hair) >= 5) & (L < 70)
    # brilhos soltos (1–3 px claros/laranja) com cabelo em volta toda
    comp, n = ndimage.label(op & ~hair & ~isl, structure=np.ones((3, 3)))
    if n:
        sizes = ndimage.sum(np.ones_like(comp), comp, range(1, n + 1))
        ring = ndimage.binary_dilation(comp > 0) & ~(comp > 0)
        for i in np.nonzero(sizes <= 3)[0] + 1:
            c = comp == i
            around = ndimage.binary_dilation(c) & ~c
            if (hair[around] | ~op[around]).mean() >= 0.85 and hair[around].mean() >= 0.6:
                isl |= c
    hair |= isl
    out[edge, :3] = HAIR_RAMP[0]
    out[strands, :3] = HAIR_RAMP[1]
    out[isl, :3] = HAIR_RAMP[2]
    for o, n in zip(HAIR_RAMP, HAIR_FINAL):
        out[hair & (out[..., :3] == o).all(-1), :3] = n
    return out, int((edge | strands | isl).sum())


def black_hair(img, mask):
    o = img.copy()
    step = np.digitize(labof(img)[..., 0], HAIR_CUTS)
    for i, c in enumerate(HAIR_RAMP):
        o[mask & (step == i), :3] = c
    return o


def no_magenta(img, keep):
    """Sobras do fundo magenta (bombilha lilás, pontinhos rosados): o tom vira cinza-prata, a claridade fica.
    Se o pixel está cercado de pele ou camisa, pega a cor dos vizinhos."""
    m = img[..., 3] > 0
    lab = labof(img)
    C = np.hypot(lab[..., 1], lab[..., 2])
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    bad = m & ~keep & (lab[..., 0] > 32) & (C > 6) & (hue < 8)
    if not bad.any():
        return img, 0
    o = img.copy()
    warm = m & ~bad & (lab[..., 0] > 45) & (hue > 30) & (hue < 85)
    for y, x in zip(*np.nonzero(bad)):
        y0, y1, x0, x1 = max(0, y - 1), y + 2, max(0, x - 1), x + 2
        nb = warm[y0:y1, x0:x1]
        if nb.sum() >= 4:
            o[y, x, :3] = np.median(img[y0:y1, x0:x1][nb][:, :3], 0).round()
        else:
            l2 = lab[y, x].copy()
            l2[1] *= 0.15
            l2[2] = l2[2] * 0.15 - 1.5     # prata levemente fria
            o[y, x, :3] = np.clip(lab2rgb(l2[None, None])[0, 0] * 255, 0, 255).round()
    return o, int(bad.sum())


def retouch(frames):
    frames, shift = unify_colors(frames)
    log = {'deslocamento de cor por folha (a*, b*)': shift, 'efeitos removidos (px)': {}, 'magenta corrigido (px)': 0}
    out, hair = {}, {}
    for key, img in frames.items():
        img, gone = drop_effects(key, img)
        if gone:
            log['efeitos removidos (px)']['%s %d' % key] = gone
        hm = hair_mask(key, img)
        img = black_hair(img, hm)
        img, nm = no_magenta(img, hm)
        log['magenta corrigido (px)'] += nm
        out[key], hair[key] = img, hm
    return out, hair, log


# ------------------------------------------------------------------ alinhamento e folha final
FEET = {'idle', 'stance', 'dizzy', 'jab', 'cross', 'hurt', 'hurtHeavy', 'crouchAll', 'blockAll', 'grab', 'win',
        'intro', 'getup', 'chimarrao', 'chicote', 'chicoteFim'}
HIPS = {'walk', 'walkBack'}
BACKFOOT = {'kick', 'sweep'}          # o pé de apoio (o de trás) fica no lugar
BBOX = {'down'}
AIR = {('jumpAll', 1), ('jumpAll', 2), ('jumpAll', 3), ('jumpAll', 4)} | {('airKick', k) for k in range(6)}
COUNTS = {a: n for rows in LAYOUT.values() for a, n in rows if a}
STAND_UNITS = B.STAND_UNITS
COLORS = 40


def back_foot(img):
    op = img[..., 3] > 0
    h = op.shape[0]
    band = op[max(0, h - max(4, h // 9)):]
    xs = np.nonzero(band.any(0))[0]
    return float(xs.min())


def anchors_for(frames, h_stand):
    anchors = {}
    for anim, n in COUNTS.items():
        first = frames[(anim, 0)]
        for k in range(n):
            img = frames[(anim, k)]
            key = (anim, k)
            if anim in BBOX:
                xs = np.nonzero((img[..., 3] > 0).any(0))[0]
                anchors[key] = (xs.min() + xs.max() + 1) / 2
            elif anim in FEET:
                anchors[key] = B.feet_center(img)
            elif anim in HIPS:
                anchors[key] = B.hips_center(img, h_stand) - (B.hips_center(first, h_stand) - B.feet_center(first))
            elif anim in BACKFOOT:
                anchors[key] = back_foot(img) + (B.feet_center(first) - back_foot(first))
            elif k == 0:
                anchors[key] = B.feet_center(img)
            else:
                anchors[key] = B.register(img, first, anchors[(anim, 0)], h_stand)
    return anchors


def build(preview=False, redo=False):
    raw, extra, scale, ref = extract()
    frames, hair, log = retouch(raw)
    h_stand = height(frames[('stance', 0)])
    idle_h = height(frames[('idle', 0)])
    density = round(round(idle_h / STAND_UNITS / 0.05) * 0.05, 2)
    anchors = anchors_for(frames, h_stand)
    # quadros no ar: o alto da cabeça na altura de quem está em pé (as pernas encolhidas sobem)
    dy = {key: -(h_stand - height(frames[key])) for key in AIR if height(frames[key]) < h_stand}
    left = right = up = 0
    for key, img in frames.items():
        op = img[..., 3] > 0
        xs = np.nonzero(op.any(0))[0]
        ys = np.nonzero(op.any(1))[0]
        left = max(left, anchors[key] - xs.min())
        right = max(right, xs.max() + 1 - anchors[key])
        up = max(up, ys.max() + 1 - ys.min() - dy.get(key, 0))
    half = int(np.ceil(max(left, right))) + 2
    CW, CH = 2 * half, int(np.ceil(up)) + 2
    while abs(CW / density - round(CW / density, 2)) > 1e-9:
        CW += 1
    while abs(CH / density - round(CH / density, 2)) > 1e-9:
        CH += 1
    AX = CW / 2
    order, cells = {}, []
    for anim, n in COUNTS.items():
        order[anim] = []
        for k in range(n):
            order[anim].append(len(cells))
            cells.append(B.place(frames[(anim, k)], anchors[(anim, k)], CW, CH, AX, dy.get((anim, k), 0)))
    # paleta única: o cabelo fica com a rampa de preto; o resto divide as outras cores
    hair_cells = []
    for anim, n in COUNTS.items():
        for k in range(n):
            img = frames[(anim, k)].copy()          # mesma geometria do quadro: só a cor marca o cabelo
            img[..., :3] = 0
            img[hair[(anim, k)], 0] = 255
            pl = B.place(img, anchors[(anim, k)], CW, CH, AX, dy.get((anim, k), 0))
            hair_cells.append((pl[..., 3] > 0) & (pl[..., 0] == 255))
    if preview:
        pickle.dump({key: (cells[order[key[0]][key[1]]].copy(), hair_cells[order[key[0]][key[1]]].copy())
                     for key in HAIR_EXTRA}, open('/tmp/v2/pre_extra.pkl', 'wb'))
    for key, box in HAIR_EXTRA.items():
        k = order[key[0]][key[1]]
        hm = hair_extra(cells[k], hair_cells[k], box)
        cells[k] = black_hair(cells[k], hm & ~hair_cells[k]) if (hm & ~hair_cells[k]).any() else cells[k]
        log.setdefault('cabelo a mais no chicote (px)', {})['%s %d' % key] = int((hm & ~hair_cells[k]).sum())
        hair_cells[k] = hm
    body = [c.copy() for c in cells]
    for c, hm in zip(body, hair_cells):
        c[hm] = 0
    body = quantize_locked(body, COLORS - len(HAIR_RAMP))
    for c, b, hm in zip(cells, body, hair_cells):
        m = (c[..., 3] > 0) & ~hm
        c[m] = b[m]
    # pixels soltos de 1–2 px somem
    for c in cells:
        op = c[..., 3] > 0
        lab, n = ndimage.label(op, structure=np.ones((3, 3)))
        if n > 1:
            sz = ndimage.sum(op, lab, range(1, n + 1))
            for i, v in enumerate(sz, 1):
                if v <= 2:
                    c[lab == i] = 0
    kept = [] if redo else keep_approved(cells, order, CW, CH)
    log['quadros aprovados mantidos sem mudança'] = kept
    raw_cells = [c.copy() for c in cells]          # as tiras guardam o cabelo antes do acabamento
    fixed = 0
    for k, c in enumerate(cells):
        cells[k], n = polish_hair(c)
        fixed += n
    log['acabamento do cabelo (px de contorno, mechas e ilhas)'] = fixed
    rows = (len(cells) + B.COLS - 1) // B.COLS
    sheet = np.zeros((rows * CH, B.COLS * CW, 4), np.uint8)
    for k, c in enumerate(cells):
        r, col = divmod(k, B.COLS)
        sheet[r * CH:(r + 1) * CH, col * CW:(col + 1) * CW] = c
    ncol = len(np.unique(sheet[sheet[..., 3] > 0][:, :3], axis=0))
    info = {'density': density, 'cell': (CW, CH), 'frames': len(cells), 'stand_px': h_stand, 'idle_px': idle_h,
            'colors': ncol, 'scale': {k: float(v) for k, v in scale.items()}}
    log['info'] = info
    if preview:
        big = Image.fromarray(sheet).resize((sheet.shape[1] * 2, sheet.shape[0] * 2), Image.NEAREST)
        bg = Image.new('RGBA', big.size, (40, 44, 60, 255))
        bg.alpha_composite(big)
        bg.save('/tmp/v2/madara_sheet.png')
        pickle_dump((cells, order, info, CW, CH, AX, density))
        pickle.dump(raw_cells, open('/tmp/v2/raw_cells.pkl', 'wb'))
        print(json.dumps(log, default=str, ensure_ascii=False, indent=1))
        return cells, order, info
    B.save_indexed(sheet, os.path.join(ROOT, 'assets', 'sprites', 'madara.png'))
    save_strips(raw_cells, order, CW, CH, overwrite=redo)
    write_def(cells, order, CW, CH, AX, density)
    B.portrait()
    portrait_black_hair()
    B.sombra(sheet, CW, CH)
    print(json.dumps(log, default=str, ensure_ascii=False, indent=1))
    return cells, order, info


def strip_path(n, anim):
    return os.path.join(HERE, 'corrigidos', '%02d_%s.png' % (n, anim))


def keep_approved(cells, order, CW, CH):
    """Quadros já aprovados não mudam: se a tira da animação existe em corrigidos/, os quadros vêm dela,
    pixel a pixel (só os quadros novos são processados). Para refazer uma animação, apague a tira dela."""
    kept = []
    for n, (anim, idx) in enumerate(order.items(), 1):
        path = strip_path(n, anim)
        if not os.path.exists(path):
            continue
        st = np.array(Image.open(path).convert('RGBA'))
        h, w = st.shape[:2]
        cw = w // len(idx)
        if cw * len(idx) != w:
            continue
        for i, k in enumerate(idx):
            src = st[:, i * cw:(i + 1) * cw]
            cell = np.zeros((CH, CW, 4), np.uint8)
            # mesma âncora (meio da célula) e pés na última linha, mesmo se a célula mudou de tamanho
            ox, oy = (CW - cw) // 2, CH - h
            sx0, sy0 = max(0, -ox), max(0, -oy)
            dx0, dy0 = max(0, ox), max(0, oy)
            ww, hh = min(cw - sx0, CW - dx0), min(h - sy0, CH - dy0)
            cell[dy0:dy0 + hh, dx0:dx0 + ww] = src[sy0:sy0 + hh, sx0:sx0 + ww]
            cells[k] = cell
        kept.append(anim)
    return kept


def save_strips(cells, order, CW, CH, overwrite=False):
    """Cópia dos sprites refinados, uma tira por animação (pasta separada; os originais ficam em src_v2)."""
    out = os.path.join(HERE, 'corrigidos')
    os.makedirs(out, exist_ok=True)
    for n, (anim, idx) in enumerate(order.items(), 1):
        strip = np.zeros((CH, CW * len(idx), 4), np.uint8)
        for i, k in enumerate(idx):
            strip[:, i * CW:(i + 1) * CW] = cells[k]
        path = strip_path(n, anim)
        if overwrite or not os.path.exists(path):   # tira aprovada só é regravada com 'refazer'
            B.save_indexed(strip, path)


def pickle_dump(obj):
    import pickle
    pickle.dump(obj, open('/tmp/v2/build.pkl', 'wb'))


PALETTE_FILE = os.path.join(HERE, 'paleta_v2.json')


def quantize_locked(cells, n):
    """Paleta travada: se paleta_v2.json existe, todos os quadros usam essas cores (quadros novos entram sem
    mudar a cor dos aprovados); se não existe, calcula pela mediana e grava."""
    if os.path.exists(PALETTE_FILE):
        pal = np.array(json.load(open(PALETTE_FILE))['cores'])
        return map_to(cells, pal)
    out, pal = quantize_n(cells, n, return_palette=True)
    json.dump({'nota': 'Paleta travada do Madara (sem a rampa do cabelo).', 'cores': pal.tolist()}, open(PALETTE_FILE, 'w'), indent=0)
    return out


def map_to(cells, pal):
    out = []
    for c in cells:
        o = c.copy()
        m = o[..., 3] > 0
        if m.any():
            pix = o[m][:, :3].astype(np.int32)
            d = ((pix[:, None, :] - pal[None, :, :]) ** 2).sum(2)
            o[..., :3][m] = pal[d.argmin(1)].astype(np.uint8)
        out.append(o)
    return out


def quantize_n(cells, n, return_palette=False):
    big = np.concatenate([c.reshape(-1, 4) for c in cells])
    px = big[big[:, 3] > 0][:, :3]
    q = Image.fromarray(px.reshape(-1, 1, 3)).quantize(colors=n, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    pal = np.array(q.getpalette()[:n * 3]).reshape(-1, 3)
    out = []
    for c in cells:
        o = c.copy()
        m = o[..., 3] > 0
        if m.any():
            pix = o[m][:, :3].astype(np.int32)
            d = ((pix[:, None, :] - pal[None, :, :]) ** 2).sum(2)
            o[..., :3][m] = pal[d.argmin(1)].astype(np.uint8)
        out.append(o)
    return (out, pal) if return_palette else out


def portrait_black_hair():
    """Retrato grande: o cabelo cinza-arroxeado vira a mesma rampa de preto do sprite."""
    path = os.path.join(ROOT, 'assets', 'retratos', 'madara.png')
    im = Image.open(path).convert('RGBA')
    a = np.array(im)
    m = a[..., 3] > 0
    lab = labof(a)
    hue = np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    C = np.hypot(lab[..., 1], lab[..., 2])
    # cabelo: arroxeado (R≈B>G), sem o laranja da pele nem o vermelho da cicatriz
    hairm = m & (lab[..., 0] > 4) & (lab[..., 0] < 62) & (hue < 0) & (C > 2) & (C < 30)
    step = np.digitize(lab[..., 0], [12, 22, 32, 44])
    for i, c in enumerate(HAIR_RAMP):
        a[hairm & (step == i), :3] = c
    B.save_indexed(a, path)


# ------------------------------------------------------------------ definição para o jogo
def chicote_anim(I, AX, d):
    """Animação do Chicote Escaldante a partir da linha do tempo do efeito. O golpe acerta no estalo (esticado
    ao máximo) e no repique; a ponta bate mais forte; defendido, quebra a defesa (guardBreak)."""
    sys.path.insert(0, os.path.join(ROOT, 'dev', 'art', 'chicote'))
    import efeito as E
    poses = I['chicote'] + I['chicoteFim']
    frames = [poses[p] for p, _, _ in E.TIMELINE]
    whip = [-1 if f is None else f for _, f, _ in E.TIMELINE]
    crack = whip.index(E.CRACK_FX)
    # alcance: da ponta da bomba na pose do estalo até o estouro na ponta (+ respingos)
    tip_x = E.TIPS[5][0] + E.CRACK_REACH
    reach = round((tip_x - AX) / d, 1)
    return {'frames': frames, 'durations': [t for _, _, t in E.TIMELINE], 'loop': False, 'whip': whip,
            'hit': {'x': 2, 'y': -52, 'w': round(reach - 2, 1), 'h': 38, 'damage': 9, 'knockback': 150, 'stun': 0.6,
                    'heavy': True, 'special': True, 'guardBreak': True, 'sweep': True,
                    'frame': crack, 'lastFrame': crack + 1,
                    'tip': {'x': round(reach - 24, 1), 'w': 24, 'damage': 13, 'knockback': 230}}}


def write_def(cells, I, CW, CH, AX, d):
    fw, fh = round(CW / d, 4), round(CH / d, 4)

    def hit(anim, k, w0, h, y=None, down=None, **kw):
        cell = cells[I[anim][k]]
        reach = round(B.reach(cell, AX, d), 1)
        if y is None:
            y = round(B.height_at(cell, d) - h / 2, 1)
        if down is not None:
            h = round(down - y, 1)
        return dict({'x': 2, 'y': y, 'w': max(w0, round(reach - 2, 1)), 'h': h}, **kw)

    J, C, Bk, A, D = I['jumpAll'], I['crouchAll'], I['blockAll'], I['airKick'], I['down']
    anims = {
        'idle': {'frames': I['idle'], 'fps': 6},
        'stance': {'frames': I['stance'], 'fps': 8},
        'walk': {'frames': I['walk'], 'fps': 10},
        'walkBack': {'frames': I['walkBack'], 'fps': 10},
        # pulo: saindo do chão, subindo, topo; caindo; pouso (joelhos dobrados e o agachado do impulso)
        'jump': {'frames': J[1:4], 'durations': [0.07, 0.13, 1], 'loop': False},
        'fall': {'frames': J[4:5], 'fps': 1},
        'land': {'frames': [J[5], J[0]], 'durations': [0.05, 0.06], 'loop': False},
        'crouch': {'frames': C[0:2], 'durations': [0.04, 1], 'loop': False},
        'crouchUp': {'frames': C[2:4], 'durations': [0.04, 0.04], 'loop': False},
        'block': {'frames': Bk[0:2], 'durations': [0.04, 1], 'loop': False},
        'blockHit': {'frames': [Bk[2], Bk[1]], 'durations': [0.1, 1], 'loop': False},
        'crouchBlock': {'frames': Bk[3:5], 'durations': [0.04, 1], 'loop': False},
        'crouchBlockHit': {'frames': [Bk[5], Bk[4]], 'durations': [0.1, 1], 'loop': False},
        'hurt': {'frames': I['hurt'], 'durations': [0.05, 0.08, 0.08, 1], 'loop': False},
        'hurtHeavy': {'frames': I['hurtHeavy'], 'durations': [0.06, 0.09, 0.09, 1], 'loop': False},
        'knockFly': {'frames': D[0:3], 'durations': [0.1, 0.12, 1], 'loop': False},
        'lie': {'frames': D[3:6], 'durations': [0.07, 0.08, 1], 'loop': False},
        'getup': {'frames': I['getup'], 'durations': [0.1, 0.1, 0.09, 0.08], 'loop': False},
        'dizzy': {'frames': I['dizzy'], 'fps': 6},
        # golpes: o 4º quadro (índice 3) é o esticado, o que acerta
        'jab': {'frames': I['jab'], 'durations': [0.03, 0.03, 0.03, 0.08, 0.05, 0.04], 'loop': False,
                'hit': dict(hit('jab', 3, 24, 16, down=-12, damage=5, knockback=70), frame=3)},
        'cross': {'frames': I['cross'], 'durations': [0.04, 0.03, 0.03, 0.09, 0.06, 0.05], 'loop': False, 'lunge': 50,
                  'hit': dict(hit('cross', 3, 26, 18, down=-12, damage=7, knockback=120, heavy=True), frame=3)},
        'kick': {'frames': I['kick'], 'durations': [0.03, 0.03, 0.03, 0.1, 0.08, 0.08], 'loop': False, 'lunge': 95,
                 'hit': dict(hit('kick', 3, 30, 20, down=-12, damage=10, knockback=160, heavy=True, launch=True), frame=3)},
        'airKick': {'frames': A, 'durations': [0.02, 0.02, 0.02, 0.2, 0.1, 1], 'loop': False,
                    'hit': dict(hit('airKick', 3, 26, 34, damage=8, knockback=120, heavy=True, sweep=True), frame=3, lastFrame=4)},
        'sweep': {'frames': I['sweep'], 'durations': [0.03, 0.04, 0.04, 0.12, 0.08, 0.08], 'loop': False,
                  'hit': dict(hit('sweep', 3, 30, 12, -12, damage=8, knockback=110, heavy=True, launch=True, trip=True, low=True), frame=3)},
        # agarrão: avança e agarra (o 3º quadro segura até o arremesso, que começa no 4º: throwFrom)
        'grab': {'frames': I['grab'], 'durations': [0.03, 0.03, 1, 0.08, 0.12, 0.12], 'loop': False, 'throwFrom': 3},
        'win': {'frames': I['win'], 'durations': [0.2, 0.2, 0.25, 0.6, 0.35, 0.8]},
        # entrada: a versão nova, com o gole pela bomba (mesmos quadros do Gole Revigorante); a entrada
        # antiga (folha 07, linha 2) continua na folha, sem uso, caso queira voltar
        'intro': {'frames': I['chimarrao'], 'durations': [0.18, 0.15, 0.3, 0.3, 0.15, 0.2], 'loop': False},
        # Gole Revigorante: tira a cuia, toma pela bomba (quadros 3 e 4: a cura e a aura), guarda e volta à guarda
        'chimarrao': {'frames': I['chimarrao'], 'durations': [0.1, 0.12, 0.35, 0.35, 0.14, 0.1], 'loop': False,
                      'heal': {'from': 2, 'to': 3}},
        # Chicote Escaldante (2º especial, ↓ + K): poses da folha 09 na linha do tempo do efeito
        # (dev/art/chicote/efeito.py); 'whip' diz qual quadro do efeito vai em cada quadro (-1 = nenhum)
        'chicote': chicote_anim(I, AX, d),
        'superPose': {'frames': I['win'][3:5], 'fps': 6},
        'domain': {'frames': I['win'][5:6], 'fps': 1},
    }
    d_ = {'image': 'madara', 'frameWidth': fw, 'frameHeight': fh, 'density': d,
          'anchor': {'x': round(fw / 2, 4), 'y': fh}, 'animations': anims}
    head = B.head_box(cells[I['stance'][0]], d, I['stance'][0])
    js = ('/*\n * Madara (folhas do ChatGPT com a cuia de chimarrão, convertidas e retocadas por\n'
          ' * dev/art/madara/build_v2.py). GERADO — não edite à mão: mude build_v2.py e rode o script.\n */\n'
          'window.Game = window.Game || {};\nGame.sprites = Game.sprites || {};\n'
          'Game.sprites.madara = ' + json.dumps(d_, ensure_ascii=False) + ';\n'
          '/* rosto do HUD (recalculado a cada build) */\n'
          'if (Game.characters && Game.characters.madara) Game.characters.madara.portrait = ' + json.dumps(head) + ';\n'
          '/* Sombra (personagem de teste): o Madara sombrio — mesma folha recolorida (assets/sprites/sombra.png),\n'
          ' * mesmas animações, golpes e tamanho */\n'
          "Game.sprites.sombra = Object.assign({}, Game.sprites.madara, { image: 'sombra' });\n"
          'if (Game.characters && Game.characters.sombra) Game.characters.sombra.portrait = ' + json.dumps(head) + ';\n')
    open(os.path.join(ROOT, 'js', 'sprites-madara.js'), 'w', encoding='utf-8').write(js)


if __name__ == '__main__':
    os.makedirs('/tmp/v2', exist_ok=True)
    build(preview='prev' in sys.argv[1:], redo='refazer' in sys.argv[1:])
