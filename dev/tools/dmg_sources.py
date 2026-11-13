"""De onde vem o dano de um lutador (CPU x CPU): python3 dmg_sources.py <lutador> [reps]"""
import asyncio, json, sys
from collections import defaultdict
from playwright.async_api import async_playwright
from tournament import JS, URL
CHARS = ['hood', 'kid', 'glasses', 'welder', 'brasa', 'gelida', 'trovao', 'corvo', 'ampulheta', 'orbita', 'marionete', 'pavio', 'ademoir', 'dama']
HOOK = """
() => {
  window.D = [];
  const orig = Game.Fighter.prototype.onHit;
  Game.Fighter.prototype.onHit = function (hit, from, scene) {
    const hp = this.hp;
    const r = orig.apply(this, arguments);
    const lost = hp - this.hp;
    if (lost > 0) {
      const owner = from && (from.owner || from);
      let src;
      if (hit.timeDebt) src = 'debt';
      else if (from instanceof Game.Fighter) src = from.attack ? from.attack.kind : (from.state || '?');
      else src = (from && from.constructor && from.constructor.name || '?') + (from && from.kind ? ':' + from.kind : '') + (hit.super ? ':super' : hit.timebomb ? ':relogio' : '');
      const inB = scene.entities.some((b) => b instanceof Game.TimeBubble && !b.dead && b.team !== this.team && b.contains(this));
      D.push([owner && owner.char ? owner.char.sprite : '?', src + (inB ? '[bolha]' : ''), lost, !!(owner && owner.inDomain)]);
    }
    return r;
  };
  Game.events.on('rewind', (d) => D.push([d.fighter.char.sprite, 'HEAL', -(d.heal || 0), false]));
  return 'ok';
}
"""
async def main():
    focus = sys.argv[1]; reps = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    agg = defaultdict(float); opp_agg = defaultdict(float); n = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 640, 'height': 360})
        await pg.goto(URL); await pg.wait_for_timeout(700)
        await pg.evaluate(HOOK)
        for rep in range(reps):
            for o in [c for c in CHARS if c != focus]:
                for side in (0, 1):
                    c1, c2 = (focus, o) if side == 0 else (o, focus)
                    await pg.evaluate("() => { D.length = 0; }")
                    await pg.evaluate(JS, {'c1': c1, 'c2': c2, 'level': 'normal', 'stage': 'campo', 'frames': 60 * 200})
                    rows = await pg.evaluate("() => D.slice()")
                    n += 1
                    for who, src, dmg, dom in rows:
                        key = src + ('(dom)' if dom else '')
                        if who == Game_sprite(focus): agg[key] += dmg
                        else: opp_agg[key] += dmg
        await b.close()
    print(f'{focus}: dano por luta, por fonte ({n} lutas)')
    for k, v in sorted(agg.items(), key=lambda kv: -kv[1]): print(f'   {k:28s} {v/n:6.1f}')
    print('   TOTAL', round(sum(v for v in agg.values() if v > 0) / n, 1))
    print('adversários: dano por luta, por fonte')
    for k, v in sorted(opp_agg.items(), key=lambda kv: -kv[1])[:14]: print(f'   {k:28s} {v/n:6.1f}')
    print('   TOTAL', round(sum(v for v in opp_agg.values() if v > 0) / n, 1))
def Game_sprite(c): return {'kid': 'player', 'glasses': 'npc', 'hood': 'hood'}.get(c, c)
asyncio.run(main())
