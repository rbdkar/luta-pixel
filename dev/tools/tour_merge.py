"""Junta vários torneios: python3 tour_merge.py a.json b.json ..."""
import json, sys
from collections import defaultdict
W = defaultdict(int); M = defaultdict(int); RW = defaultdict(int); RL = defaultdict(int)
DD = defaultdict(float); DT = defaultdict(float); FR = defaultdict(int)
H2H = defaultdict(lambda: [0, 0])
errs = []; unfinished = 0
for path in sys.argv[1:]:
    d = json.load(open(path))
    errs += d.get('errors', [])
    for r in d['results']:
        a, b = r['c1'], r['c2']
        w1, w2 = r['wins']
        M[a] += 1; M[b] += 1
        RW[a] += w1; RL[a] += w2; RW[b] += w2; RL[b] += w1
        DD[a] += r['dealt'][0]; DT[a] += r['dealt'][1]; DD[b] += r['dealt'][1]; DT[b] += r['dealt'][0]
        FR[a] += r['frames']; FR[b] += r['frames']
        if r['screen'] != 'result' and w1 < 2 and w2 < 2: unfinished += 1
        if w1 > w2: W[a] += 1; H2H[(a, b)][0] += 1
        elif w2 > w1: W[b] += 1; H2H[(a, b)][1] += 1
rows = sorted(M, key=lambda c: -W[c] / M[c])
print(f"{'lutador':10s} vitórias  rounds   dano dado/levado  tempo médio")
for c in rows:
    print(f"{c:10s} {100*W[c]/M[c]:5.0f}%   {RW[c]:3d}-{RL[c]:<3d}  {DD[c]/M[c]:6.0f} / {DT[c]/M[c]:<6.0f}  {FR[c]/M[c]/60:5.1f}s")
print('lutas sem fim:', unfinished, ' erros:', errs[:5])
