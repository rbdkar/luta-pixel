import os
import asyncio, json
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
EXTRA = ['freeze','shatter','teleport','strike','domainCast','domainOpen','domainBreak','domainEnd','sureWarn','sureHit','domainClashStart','domainClash','super']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(1000)
        await pg.evaluate(HARNESS.replace("'timeup','perfect']", "'timeup','perfect'," + ",".join("'%s'" % e for e in EXTRA) + "]"))
        st = lambda: pg.evaluate("() => T.state()")
        tap = lambda a: pg.evaluate("(a) => { Game.current.input.setVirtual(a, true); T.run(2); Game.current.input.setVirtual(a, false); }", a)
        for ch in ['hood', 'kid', 'glasses', 'brasa', 'gelida', 'trovao']:
            await pg.evaluate("(c) => T.setup(c, 'kid')", ch)
            await pg.evaluate("() => { T.place(200, 236); Game.current.app.fight.p1.meter = 200; T.run(2); }")
            await tap('domain')
            await pg.evaluate("() => T.run(150)")
            # combo + especial dentro do domínio
            await pg.evaluate("() => { T.place(200, 226); T.run(1); }")
            for k in range(3):
                await tap('punch')
                await pg.evaluate("() => T.run(12)")
            await pg.evaluate("() => T.run(6)")
            await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/d_%s.png' % ch)
            await pg.evaluate("() => T.run(40)")
            await pg.evaluate("() => { T.place(160, 270); T.run(2); }")
            await tap('special')
            await pg.evaluate("() => T.run(50)")
            ev = await pg.evaluate("() => T.ev.slice()")
            s = await st()
            d = await pg.evaluate("() => { const d = Game.current.app.scene.domain; return d && {phase: d.phase, left: Math.round(d.left*10)/10}; }")
            print(ch, 'hp2', s['p2']['hp'], d, [e for e in ev if e not in ('strike',)][:30])
        # embate: P1 encapuzado expande, P2 (roteiro) expande por cima; P1 aperta mais
        await pg.evaluate("() => T.setup('hood', 'trovao')")
        await pg.evaluate("() => { T.place(200, 260); const f = Game.current.app.fight; f.p1.meter = 200; f.p2.meter = 200; T.run(2); }")
        await tap('domain')
        await pg.evaluate("() => T.run(130)")
        await pg.evaluate("() => { T.ctl.presses.domain = true; T.run(2); }")
        await pg.evaluate("() => T.run(80)")
        c = await pg.evaluate("() => { const d = Game.current.app.scene.domain; return d && {phase: d.phase, clash: !!d.clash, owner: d.owner.charKey}; }")
        print('clash start', c)
        # mash: P1 aperta 9x/s, P2 6x/s
        for i in range(130):
            if i % 7 == 0:
                await pg.evaluate("() => Game.current.input.setVirtual('punch', true)")
            if i % 7 == 3:
                await pg.evaluate("() => Game.current.input.setVirtual('punch', false)")
            if i % 10 == 0:
                await pg.evaluate("() => { T.ctl.presses.punch = true; }")
            if i == 60:
                await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/d_clash.png')
            await pg.evaluate("() => T.run(1)")
        c = await pg.evaluate("() => { const d = Game.current.app.scene.domain; return d && {phase: d.phase, clash: !!d.clash, owner: d.owner.charKey, left: d.left}; }")
        print('clash end', c, await pg.evaluate("() => T.ev.filter(e => /domain|Clash/.test(e))"), await st())
        print('errors', errors)
        await b.close()
asyncio.run(main())
