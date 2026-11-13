"""Bomba-relógio: fita (não passa logo depois de grudar), passe depois, passe de volta e dano no próprio Pavio."""
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const sc = Game.current.app.scene;
          const tb = () => sc.entities.find((e) => e instanceof Game.TimeBomb && !e.dead);
          const who = () => { const b = tb(); return b ? (b.carrier === f.p1 ? 'pavio' : b.carrier === f.p2 ? 'oculos' : 'chao') : '-'; };
          const out = {};
          T.place(200, 222); T.run(2);
          const hp0 = f.p2.hp;
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(14);
          out.plant = [who(), 'tapa tirou', hp0 - f.p2.hp, 'distância depois do tapa', Math.round(f.p2.cx - f.p1.cx), f.p2.state];
          T.run(20); f.p2.placeAt(f.p1.cx + 12 - f.p2.w / 2, sc.floorY); T.run(1);
          // o Óculos bate logo (ainda com a fita): não passa
          T.ctl.presses.punch = true; T.run(30);
          out.cedo = [who(), 'fita', +tb().lock.toFixed(2), 'pavio vida', f.p1.hp];
          T.run(40); f.p2.placeAt(f.p1.cx + 12 - f.p2.w / 2, sc.floorY); T.run(1);
          T.ctl.presses.punch = true; T.run(20);
          out.depois = [who(), 'resta', +tb().left.toFixed(2)];
          // o Pavio fica com ela até explodir: leva metade
          const hpP = f.p1.hp; f.p1.placeAt(80, sc.floorY); f.p2.placeAt(300, sc.floorY);
          let n = 0; while (tb() && n < 400) { T.run(1); n++; }
          T.run(10);
          out.explodiu = ['pavio perdeu', hpP - f.p1.hp, 'quadros', n];
          return out; }""")
        for k, v in r.items(): print(k, v)
        print(errors)
        await b.close()
asyncio.run(main())
