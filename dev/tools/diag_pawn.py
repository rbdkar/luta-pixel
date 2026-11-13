import asyncio, json, sys
from playwright.async_api import async_playwright
from tournament import JS, URL
CHARS = ['hood', 'kid', 'glasses', 'welder', 'brasa', 'gelida', 'trovao', 'corvo', 'ampulheta', 'orbita', 'marionete', 'pavio', 'ademoir']
HOOK = """() => { window.P = {}; const inc = (k) => P[k] = (P[k] || 0) + 1;
  for (const n of ['pawnPlace', 'pawnCapture', 'pawnBreak', 'pawnPromote', 'queenRush', 'knightJump']) Game.events.on(n, () => inc(n));
  Game.events.on('knightLand', (d) => inc('knight:' + d.result));
  const o = Game.Fighter.prototype.onHit;
  Game.Fighter.prototype.onHit = function (hit, from, scene) { const st = this.attack ? this.attack.kind : this.state; const hp = this.hp; const r = o.apply(this, arguments);
    if (this.charKey === 'dama' && hp > this.hp) { inc('hitIn:' + st); P.dmgIn = (P.dmgIn || 0) + hp - this.hp; }
    const ow = from && (from.owner || from); if (ow && ow.charKey === 'dama' && hp > this.hp) { const src = from instanceof Game.Fighter ? (from.attack ? from.attack.kind : from.state) : from.constructor.name; P['out:' + src] = (P['out:' + src] || 0) + hp - this.hp; }
    return r; };
  const ga = Game.Pawn.prototype.onHit; Game.Pawn.prototype.onHit = function () { const r = ga.apply(this, arguments); if (r) inc('pawnHitByOpp'); return r; };
  return 'ok'; }"""
async def main():
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        await pg.goto(URL); await pg.wait_for_timeout(700)
        if len(sys.argv) > 2: await pg.evaluate('() => { ' + sys.argv[2] + ' }')
        await pg.evaluate(HOOK)
        n = 0
        for rep in range(reps):
            for o in CHARS:
                for side in (0, 1):
                    c1, c2 = ('dama', o) if side == 0 else (o, 'dama')
                    await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': 'normal', 'stage': 'campo', 'frames': 60 * 200}); n += 1
        P = await pg.evaluate("() => P")
        for k, v in sorted(P.items(), key=lambda kv: -kv[1]): print(f'{k:24s} {v/n:7.2f}')
        await b.close()
asyncio.run(main())
