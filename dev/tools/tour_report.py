import json, sys
from collections import defaultdict
d = json.load(open(sys.argv[1]))
W = defaultdict(int); L = defaultdict(int); RW = defaultdict(int); RL = defaultdict(int); DD = defaultdict(float); DT = defaultdict(float); M = defaultdict(int)
grid = defaultdict(dict)
for r in d['results']:
    a, b = r['c1'], r['c2']
    wa, wb = r['wins']
    M[a] += 1; M[b] += 1
    RW[a] += wa; RL[a] += wb; RW[b] += wb; RL[b] += wa
    DD[a] += r['dealt'][0]; DT[a] += r['dealt'][1]; DD[b] += r['dealt'][1]; DT[b] += r['dealt'][0]
    if wa > wb: W[a] += 1; L[b] += 1; grid[a][b] = grid[a].get(b, 0) + 1
    elif wb > wa: W[b] += 1; L[a] += 1; grid[b][a] = grid[b].get(a, 0) + 1
rows = sorted(M, key=lambda c: -(W[c] / max(1, M[c])))
print('%-10s %5s %7s %8s %9s %9s' % ('lutador', 'lutas', 'vitória', 'rounds', 'dano/luta', 'sofrido'))
for c in rows:
    print('%-10s %5d %6.0f%% %4d-%-4d %8.0f %9.0f' % (c, M[c], 100 * W[c] / max(1, M[c]), RW[c], RL[c], DD[c] / M[c], DT[c] / M[c]))
print('erros:', d.get('errors', [])[:5], 'segundos:', d.get('secs'))
