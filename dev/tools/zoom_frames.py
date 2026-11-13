"""Mostra quadros escolhidos de um lutador em escala grande: python3 zoom_frames.py <modulo> <design> <poses> <nomes...>"""
import sys, importlib
import numpy as np
from PIL import Image
from rig import render, W, H
mod = importlib.import_module(sys.argv[1])
D = getattr(mod, sys.argv[2])()
A = getattr(mod, sys.argv[3])(D)
names = sys.argv[5:]
out = sys.argv[4]
frames = []
for n in names:
    key, _, idx = n.partition(':')
    plist = A[key]
    frames.append(render(plist[int(idx) if idx else 0], D))
scale = 9
o = Image.new('RGBA', (len(frames) * (W * scale + 8), H * scale), (72, 92, 124, 255))
for i, f in enumerate(frames):
    im = Image.fromarray(f).resize((W * scale, H * scale), Image.NEAREST)
    o.alpha_composite(im, (i * (W * scale + 8), 0))
o.save(out)
