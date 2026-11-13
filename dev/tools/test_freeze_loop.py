import asyncio
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS.replace("'timeup','perfect']", "'timeup','perfect','freeze','shatter','teleport']"))
        # Gélida no domínio spamando o pico: o adversário não pode ficar congelado para sempre
        r = await pg.evaluate("""() => { T.setup('gelida', 'kid'); const app = Game.current.app; const f = app.fight;
          T.place(150, 260); f.p1.meter = 200; T.run(1);
          Game.current.input.setVirtual('domain', true); T.run(2); Game.current.input.setVirtual('domain', false); T.run(120);
          let icedFrames = 0, maxRun = 0, run = 0;
          for (let i = 0; i < 600; i++) {
            if (i % 20 === 0) Game.current.input.setVirtual('special', true);
            if (i % 20 === 2) Game.current.input.setVirtual('special', false);
            T.run(1);
            if (f.p2.state === 'iced') { icedFrames++; run++; maxRun = Math.max(maxRun, run); } else run = 0;
          }
          return {icedFrames, maxRun, hp: f.p2.hp, ev: T.ev.filter(e => /freeze|shatter/.test(e)).length}; }""")
        print('spike spam in domain', r)
        # Trovão: teleporte e soco logo ao reaparecer (atrás do adversário)
        r = await pg.evaluate("""() => { T.setup('trovao', 'kid'); const f = Game.current.app.fight; T.ev.length = 0;
          T.place(150, 230); T.run(2);
          Game.current.input.setVirtual('special', true); T.run(2); Game.current.input.setVirtual('special', false);
          T.run(14); Game.current.input.setVirtual('punch', true); T.run(2); Game.current.input.setVirtual('punch', false); T.run(30);
          return {ev: T.ev.slice(), st: T.state()}; }""")
        print('teleport + jab', r)
        print(errors)
        await b.close()
asyncio.run(main())
