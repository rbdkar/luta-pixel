import sys
sys.path.insert(0, '/home/claude/tools')
import numpy as np
from PIL import Image
from make_tiles import from_str, render
B = from_str('''
5543533355453353
4555445555533255
3520305334000050
02aa00b010a010bb
cacc0ada10dc00cd
cbabbdbddbdc1eee
eccccdgbaefbeebc
ccabceccabgfbacg
cdcccccccefebeed
cfecbedcccabdddd
cccebedbcbacdcfd
bbcggecabceccdff
dcafccedccccfccb
dddccdbddebacacf
dddccaadfbbbaccg
acdccdecdccbcaab
''')
assert B.shape == (16, 16)
np.save('tB.npy', B)
import os
os.makedirs('out_tiles', exist_ok=True)
for name, f in [('grass_a', 'tA'), ('grass_b', 'tB'), ('dirt_a', 'tC'), ('dirt_b', 'tD')]:
    m = np.load(f + '.npy')
    Image.fromarray(render(m)).save(f'out_tiles/{name}.png')
    print(name, Image.open(f'out_tiles/{name}.png').size, len(np.unique(m)))
