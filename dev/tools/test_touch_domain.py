import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for name, vp in [('L', {'width': 844, 'height': 390}), ('P', {'width': 390, 'height': 844}), ('tab', {'width': 1180, 'height': 820})]:
            ctx = await b.new_context(viewport=vp, has_touch=True, is_mobile=True, device_scale_factor=2)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append(str(e)))
            await pg.goto(URL)
            await pg.wait_for_timeout(900)
            await pg.evaluate("""() => { const app = Game.current.app; app.menu.sel.char = 'gelida'; app.menu.sel.mode = 'arcade'; app.menu.start(); app.vs.finish();
              for (let i = 0; i < 130; i++) app.frame(1/60); app.fight.p1.meter = 200; app.fight.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} }; app.frame(1/60); }""")
            await pg.wait_for_timeout(300)
            # toca no botão de domínio de verdade
            box = await pg.evaluate("() => { const r = document.querySelector('.tbtn-domain').getBoundingClientRect(); return [r.left + r.width/2, r.top + r.height/2, r.width]; }")
            ov = await pg.evaluate("""() => { const btns = [...document.querySelectorAll('.tbtn')].map(b => { const r = b.getBoundingClientRect(); return {c: b.className.split(' ')[1], x: r.left + r.width/2, y: r.top + r.height/2, r: r.width/2}; });
               const out = []; for (let i = 0; i < btns.length; i++) for (let j = i+1; j < btns.length; j++) { const a = btns[i], b2 = btns[j]; const d = Math.hypot(a.x-b2.x, a.y-b2.y); if (d < a.r + b2.r) out.push(a.c + '/' + b2.c + ' ' + Math.round(d) + '<' + Math.round(a.r+b2.r)); } return out; }""")
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/touch_%s.png' % name)
            await pg.touchscreen.tap(box[0], box[1])
            await pg.wait_for_timeout(100)
            for i in range(40):
                await pg.evaluate("() => Game.current.app.frame(1/60)")
            st = await pg.evaluate("() => { const app = Game.current.app; const d = app.scene.domain; return {state: app.fight.p1.state, domain: d && d.phase, meter: app.fight.p1.meter}; }")
            print(name, 'btn', [round(v) for v in box], 'overlaps', ov, 'after tap', st, errors)
            await ctx.close()
        await b.close()
asyncio.run(main())
