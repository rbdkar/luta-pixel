import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate("() => T.setup('pavio', 'kid')")
        for d in [20, 34, 50, 70, 100, 140, 180, 220]:
            r = await pg.evaluate("""(d) => { const f = Game.current.app.fight; const sc = Game.current.app.scene;
              f.p1.hp = 100; f.p2.hp = 100; f.p1.specialCooldown = 0; T.run(200);
              f.p1.placeAt(150, sc.floorY); f.p2.placeAt(150 + d, sc.floorY); T.run(3);
              const d0 = Math.round(f.p2.cx - f.p1.cx); const hp0 = f.p2.hp;
              T.inp('special', true); T.run(1); T.inp('special', false);
              let t = 0, hit = false;
              for (; t < 120; t++) { T.run(1); if (f.p2.hp < hp0) { hit = true; break; } }
              return [d0, hit ? 'ACERTOU' : 'errou', +(t / 60).toFixed(2), hp0 - f.p2.hp]; }""", d)
            print(r)
        await b.close()
asyncio.run(main())
