import os
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS
from PIL import Image
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
HOLD = """() => { const app = Game.current.app; if (!window.__orig) { window.__orig = app.frame.bind(app);
  app.frame = (dt) => { if (!window.__hold) window.__orig(dt); }; } }"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS); await pg.evaluate(HOLD)
        await pg.evaluate("() => { window.__hold = false; T.setup('ademoir', 'kid'); T.run(60); }")
        await pg.evaluate("() => { const f = Game.current.app.fight; f.p1.specialCooldown = 0; T.place(150, 260); T.run(2); T.inp('special', true); T.run(1); T.inp('special', false); }")
        frames = []
        # roda até brotar e fotografa de 2 em 2 quadros
        for i in range(30):
            info = await pg.evaluate("""() => { window.__hold = false; T.run(2); window.__hold = true;
              const sc = Game.current.app.scene; const r = sc.entities.find((e) => e instanceof Game.CutRoot);
              return r ? [r.phase, +r.t.toFixed(3), Math.round(r.rx)] : null; }""")
            await pg.wait_for_timeout(40)
            if info and info[0] == 'curves':
                await pg.screenshot(path='/tmp/rs_%02d.png' % i, clip={'x': 760, 'y': 420, 'width': 300, 'height': 220})
                frames.append(('/tmp/rs_%02d.png' % i, info))
            if len(frames) >= 12: break
        ims = [Image.open(f) for f, _ in frames]
        sheet = Image.new('RGB', (300 * 6, 220 * ((len(ims) + 5) // 6)), (0, 0, 0))
        for k, im in enumerate(ims):
            sheet.paste(im, ((k % 6) * 300, (k // 6) * 220))
        sheet.save(OUT + 'ad_root_seq.png')
        print([info for _, info in frames])
        await b.close()
asyncio.run(main())
