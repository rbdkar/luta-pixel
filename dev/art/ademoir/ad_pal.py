"""Paleta do Ademoir (rampas por material) e quantização em Lab."""
import numpy as np

def hx(s):
    s = s.lstrip('#')
    return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))

OUTLINE = hx('#170b0c')
RAMPS = {
    'hair': ['#ec7a62', '#cc4b40', '#9c302c', '#6a1b1c', '#45110f'],
    'skin': ['#f9d2b8', '#e9a68c', '#c97a66', '#9c5548'],
    'beard': ['#a75b3c', '#7c3d2a', '#55271c'],
    'coat': ['#7a6461', '#57443f', '#3c2c2c', '#291c1e'],
    'shirt': ['#ece0d6', '#c6b0a4', '#957b72'],
    'shoe': ['#ddd2ca', '#a29089', '#665550'],
    'wood': ['#c27e4f', '#965a37', '#6a3a25', '#45241a'],
    'eye': ['#f2e8e2'],
}
PALETTE = [OUTLINE] + [hx(c) for r in RAMPS.values() for c in r]
NAMES = ['outline'] + [k for k, r in RAMPS.items() for _ in r]

def srgb_to_lab(rgb):
    rgb = np.asarray(rgb, dtype=np.float64) / 255.0
    lin = np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)
    M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = lin @ M.T
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    L = 116 * f[..., 1] - 16
    a = 500 * (f[..., 0] - f[..., 1])
    b = 200 * (f[..., 1] - f[..., 2])
    return np.stack([L, a, b], -1)

PAL = np.array(PALETTE, dtype=np.float64)
PAL_LAB = srgb_to_lab(PAL)

def quantize(rgb, allowed=None):
    """rgb: HxWx3 float. Retorna índices da paleta (nearest em Lab)."""
    lab = srgb_to_lab(np.clip(rgb, 0, 255))
    d = ((lab[..., None, :] - PAL_LAB[None, None, :, :]) ** 2).sum(-1)
    if allowed is not None:
        mask = np.ones(len(PALETTE), bool); mask[:] = False; mask[allowed] = True
        d[..., ~mask] = 1e9
    return d.argmin(-1)

# ---------------------------------------------------------------- material por cor (HSV)
import colorsys
RAMP_IDX = {}
_i = 1
for _k, _r in RAMPS.items():
    RAMP_IDX[_k] = list(range(_i, _i + len(_r)))
    _i += len(_r)

def material(r, g, b, yfrac):
    h, s, v = colorsys.rgb_to_hsv(r / 255.0, g / 255.0, b / 255.0)
    hd = h * 360
    red = hd >= 340 or hd <= 16
    orange = 8 <= hd <= 45
    if v < 0.3:
        if red and s > 0.62 and v > 0.2:
            return 'hair'
        if orange and s > 0.55 and v > 0.2:
            return 'wood'
        return 'coat'
    if s < 0.22:
        if v > 0.55:
            return 'shoe' if yfrac > 0.86 else 'shirt'
        return 'coat'
    if red and s > 0.42:
        return 'hair'
    if orange:
        if v > 0.62 and s < 0.52:
            return 'skin'
        if v > 0.8:
            return 'skin'
        return 'wood'
    if s < 0.35 and v < 0.55:
        return 'coat'
    if v > 0.6:
        return 'skin' if s > 0.12 else 'shirt'
    return 'coat'

def quantize_mat(rgb, alpha, mats=None):
    """Quantiza escolhendo antes o material de cada pixel (evita casaco virar cabelo)."""
    h, w = alpha.shape
    idx = np.full((h, w), -1)
    lab = srgb_to_lab(np.clip(rgb, 0, 255))
    ys = np.nonzero(alpha.any(1))[0]
    top, bot = (ys.min(), ys.max()) if len(ys) else (0, h - 1)
    for y in range(h):
        for x in range(w):
            if not alpha[y, x]:
                continue
            r, g, b = rgb[y, x]
            yf = (y - top) / max(1, bot - top)
            m = mats[y, x] if mats is not None and mats[y, x] else material(r, g, b, yf)
            cand = RAMP_IDX[m]
            d = ((PAL_LAB[cand] - lab[y, x]) ** 2).sum(-1)
            idx[y, x] = cand[int(d.argmin())]
    return idx
