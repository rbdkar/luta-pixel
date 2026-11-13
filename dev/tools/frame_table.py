import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
JS = """
() => {
  const out = [];
  for (const [id, ch] of Object.entries(Game.characters)) {
    const sheet = Game.sprites[ch.sprite] || Game.sheets && Game.sheets[ch.sprite];
    const anims = (sheet && sheet.animations) || (Game.SPRITES && Game.SPRITES[ch.sprite] && Game.SPRITES[ch.sprite].animations);
    if (!anims) { out.push(id + ' ?'); continue; }
    const row = [id];
    for (const k of [...ch.combo, 'sweep', ch.airAttack]) {
      const a = anims[k];
      if (!a || !a.hit) { row.push(k + ':-'); continue; }
      const d = a.durations || a.frames.map(() => 1 / (a.fps || 10));
      const start = d.slice(0, a.hit.frame).reduce((x, y) => x + y, 0);
      const total = d.reduce((x, y) => x + y, 0);
      row.push(`${k}:${a.hit.damage}dmg r${a.hit.x + a.hit.w} su${Math.round(start*1000)} t${Math.round(total*1000)}${a.lunge ? ' L' + a.lunge : ''}`);
    }
    out.push(row.join(' | '));
  }
  return out;
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(600)
        keys = await pg.evaluate("() => Object.keys(Game).filter(k => /sprite|sheet/i.test(k))")
        print(keys)
        for r in await pg.evaluate(JS): print(r)
        await b.close()
asyncio.run(main())
