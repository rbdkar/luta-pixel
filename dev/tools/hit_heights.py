import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
JS = """
() => {
  const out = [];
  const ch = Game.config.fight.crouchHeight;
  for (const [id, c] of Object.entries(Game.characters)) {
    const A = Game.sprites[c.sprite].animations;
    const row = [id.padEnd(10)];
    for (const k of [...c.combo, 'sweep', c.airAttack, 'dash', 'slash', 'rise']) {
      const a = A[k];
      if (!a || !a.hit) continue;
      const top = a.hit.y, bot = a.hit.y + a.hit.h;
      row.push(`${k}[${top}..${bot}]${bot > -ch ? '' : ' ALTO'}`);
    }
    out.push(row.join('  '));
  }
  return out;
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        await pg.goto(URL); await pg.wait_for_timeout(600)
        for r in await pg.evaluate(JS): print(r)
        await b.close()
asyncio.run(main())
