"""Um lutador contra todos (dos dois lados), com variações de configuração.
  python3 tour_focus.py <lutador> <repetições> 'nome=<js>' ['nome2=<js>' ...]"""
import asyncio, json, sys, time
from playwright.async_api import async_playwright
from tournament import JS, URL
CHARS = ['hood', 'kid', 'glasses', 'welder', 'brasa', 'gelida', 'trovao', 'corvo', 'ampulheta', 'orbita', 'marionete', 'pavio', 'ademoir', 'dama']
STAGES = ['campo', 'cidade', 'dojo', 'bambuzal', 'deserto', 'observatorio']
async def main():
    focus, reps = sys.argv[1], int(sys.argv[2])
    variants = [a.split('=', 1) for a in sys.argv[3:]] or [['base', '']]
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        for name, patch in variants:
            await pg.goto(URL)
            await pg.wait_for_timeout(700)
            if patch: await pg.evaluate('() => { ' + patch + ' }')
            t0 = time.time()
            won = rounds_w = rounds_l = 0; n = 0; per = {}
            for rep in range(reps):
                for i, o in enumerate([c for c in CHARS if c != focus]):
                    for side in (0, 1):
                        c1, c2 = (focus, o) if side == 0 else (o, focus)
                        r = await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': 'normal', 'stage': STAGES[(i + rep + side) % 6], 'frames': 60 * 200})
                        mw, ow = (r['wins'][0], r['wins'][1]) if side == 0 else (r['wins'][1], r['wins'][0])
                        n += 1; rounds_w += mw; rounds_l += ow
                        w = 1 if mw > ow else 0
                        won += w
                        per.setdefault(o, [0, 0]); per[o][0] += w; per[o][1] += 1
            worst = ' '.join(f"{o[:5]}:{v[0]}/{v[1]}" for o, v in sorted(per.items(), key=lambda kv: -kv[1][0] / kv[1][1]))
            print(f"{name:14s} {focus}: {100*won/n:4.0f}% ({rounds_w}-{rounds_l})  [{worst}]  {time.time()-t0:.0f}s", flush=True)
        if errors: print('erros:', errors[:4])
        await b.close()
asyncio.run(main())
