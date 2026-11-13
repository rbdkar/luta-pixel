import os
import asyncio, json
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
EXTRA = ['freeze','shatter','teleport','iceCast','boltCast','blizzard','strike','domainCast','domainOpen','domainBreak','domainEnd','sureWarn','sureHit','domainClashStart','domainClash','super']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(1000)
        print('load errors', errors)
        await pg.evaluate(HARNESS.replace("'timeup','perfect']", "'timeup','perfect'," + ",".join("'%s'" % e for e in EXTRA) + "]"))
        ev = lambda: pg.evaluate("() => T.ev.slice()")
        st = lambda: pg.evaluate("() => T.state()")
        tap = lambda a: pg.evaluate("(a) => { Game.current.input.setVirtual(a, true); T.run(2); Game.current.input.setVirtual(a, false); }", a)

        # 1) Pico de gelo da Gélida
        print(await pg.evaluate("() => T.setup('gelida','trovao')"))
        await pg.evaluate("() => { T.place(150, 260); T.run(2); }")
        await tap('special')
        await pg.evaluate("() => T.run(30)")
        print('1 spike:', await ev(), await st())
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_spike.png')
        await pg.evaluate("() => T.run(60)")
        print('1b after:', await st())

        # 2) Mergulho
        await pg.evaluate("() => { T.ev.length = 0; T.place(150, 230); T.run(5); }")
        await pg.evaluate("() => { T.inp('right', true); Game.current.input.setVirtual('jump', true); T.run(2); Game.current.input.setVirtual('jump', false); T.inp('right', false); T.run(14); }")
        await tap('punch')
        await pg.evaluate("() => T.run(4)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_dive.png')
        await pg.evaluate("() => T.run(40)")
        print('2 dive:', await ev(), await st())

        # 3) Teleporte do Trovão
        print(await pg.evaluate("() => T.setup('trovao','kid')"))
        await pg.evaluate("() => { T.place(150, 230); T.run(2); }")
        await tap('special')
        await pg.evaluate("() => T.run(30)")
        print('3 teleport:', await ev(), await st())
        # 3b) teleporte para trás
        await pg.evaluate("() => { T.ev.length = 0; T.place(200, 300); T.run(30); T.inp('left', true); T.run(1); }")
        await tap('special')
        await pg.evaluate("() => { T.run(30); T.inp('left', false); }")
        print('3b teleport back:', await ev(), await st())

        # 4) Raio (↓ + K) na distância certa
        await pg.evaluate("() => { T.ev.length = 0; T.place(150, 242); T.run(40); T.inp('down', true); T.run(2); }")
        await tap('special')
        await pg.evaluate("() => { T.inp('down', false); T.run(8); }")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_bolt.png')
        await pg.evaluate("() => T.run(40)")
        print('4 bolt:', await ev(), await st())

        # 5) Supers novos
        print(await pg.evaluate("() => T.setup('gelida','kid')"))
        await pg.evaluate("() => { T.place(150, 230); Game.current.app.fight.p1.meter = 100; T.run(2); }")
        await tap('super')
        await pg.evaluate("() => T.run(60)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_blizzard.png')
        await pg.evaluate("() => T.run(60)")
        print('5 blizzard:', await ev(), await st(), await pg.evaluate("() => Game.current.app.fight.p1.meter"))
        print(await pg.evaluate("() => T.setup('trovao','glasses')"))
        await pg.evaluate("() => { T.place(150, 260); Game.current.app.fight.p1.meter = 100; T.run(2); }")
        await tap('super')
        await pg.evaluate("() => T.run(75)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_thunder.png')
        await pg.evaluate("() => T.run(60)")
        print('5b thunder:', await ev(), await st())

        # 6) Expansão de domínio
        print(await pg.evaluate("() => T.setup('gelida','kid')"))
        await pg.evaluate("() => { T.place(180, 250); Game.current.app.fight.p1.meter = 200; T.run(2); }")
        await tap('domain')
        await pg.evaluate("() => T.run(30)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_dom_cast.png')
        await pg.evaluate("() => T.run(52)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_dom_reveal.png')
        d = await pg.evaluate("() => { const d = Game.current.app.scene.domain; return d && {phase: d.phase, left: d.left, owner: d.owner.charKey}; }")
        print('6 domain:', d, await ev())
        await pg.evaluate("() => T.run(90)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/t_dom_active.png')
        await pg.evaluate("() => T.run(300)")
        d = await pg.evaluate("() => { const d = Game.current.app.scene.domain; return d && {phase: d.phase, left: d.left, owner: d.owner.charKey}; }")
        print('6b domain later:', d, await ev(), await st())
        await pg.evaluate("() => T.run(400)")
        d = await pg.evaluate("() => { const d = Game.current.app.scene.domain; return d && {phase: d.phase, left: d.left}; }")
        print('6c domain end:', d, await st())
        print('errors', errors)
        await b.close()
asyncio.run(main())
