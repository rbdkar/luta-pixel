from PIL import Image
import numpy as np
from scipy.cluster.vq import kmeans2
g = np.array(Image.open('ground24.png')).astype(float)
px = g.reshape(-1, 3)
green = px[:, 1] > px[:, 0] + 10
res = {}
for name, sel, K in [('green', green, 6), ('brown', ~green, 7)]:
    c, l = kmeans2(px[sel], K, minit='++', seed=7)
    order = np.argsort(c.sum(1))  # escuro -> claro
    res[name] = c[order].round().astype(int)
    cnt = np.bincount(l, minlength=K)[order]
    for cc, n in zip(res[name], cnt):
        print(name, '#%02x%02x%02x' % tuple(cc), n)
np.save('ground_pal.npy', np.concatenate([res['green'], res['brown']]))
