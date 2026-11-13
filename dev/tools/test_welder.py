import os
import asyncio
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
EXTRA = ['torchOn', 'gateSlam', 'weld', 'cageBoom', 'rooted', 'strike', 'domainCast', 'domainOpen', 'sureHit', 'super', 'domainBreak']
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' and 'Failed to load' not in m.text else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(1000)
        await pg.evaluate(HARNESS.replace("'timeup','perfect']", "'timeup','perfect'," + ",".join("'%s'" % e for e in EXTRA) + "]"))
        st = lambda: pg.evaluate("() => T.state()")
        ev = lambda: pg.evaluate("() => T.ev.slice()")
        tap = lambda a: pg.evaluate("(a) => { Game.current.input.setVirtual(a, true); T.run(2); Game.current.input.setVirtual(a, false); }", a)
        # 1) maçarico de perto
        print(await pg.evaluate("() => T.setup('welder', 'kid')"))
        await pg.evaluate("() => { T.place(200, 236); T.run(2); }")
        await tap('special')
        await pg.evaluate("() => T.run(14)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/w_torch.png')
        await pg.evaluate("() => T.run(40)")
        print('1 torch', await ev(), await st())
        # 2) portão (↓ + K): cai na frente e vira parede
        await pg.evaluate("() => { T.ev.length = 0; T.place(150, 240); T.run(30); T.inp('down', true); T.run(2); }")
        await tap('special')
        await pg.evaluate("() => { T.inp('down', false); T.run(30); }")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/w_gate.png')
        g = await pg.evaluate("() => Game.current.app.scene.entities.filter(e => e instanceof Game.IronGate).map(e => [Math.round(e.x), e.solid])")
        print('2 gate', g, await ev())
        # o adversário tenta atravessar andando para a esquerda
        await pg.evaluate("() => { T.place(150, 230); T.ctl.held.left = true; T.run(60); T.ctl.held.left = false; }")
        print('2b blocked by gate (p2 should stay right of gate):', await st(), await pg.evaluate("() => Game.current.app.scene.entities.filter(e => e instanceof Game.IronGate).map(e => [Math.round(e.x), e.solid])"))
        await pg.evaluate("() => T.run(160)")
        print('2c gate gone:', await pg.evaluate("() => Game.current.app.scene.entities.filter(e => e instanceof Game.IronGate).length"))
        # 3) super Jaula de Ferro
        print(await pg.evaluate("() => T.setup('welder', 'glasses')"))
        await pg.evaluate("() => { T.place(150, 260); Game.current.app.fight.p1.meter = 100; T.run(2); }")
        await tap('super')
        await pg.evaluate("() => T.run(70)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/w_cage.png')
        await pg.evaluate("() => T.run(80)")
        print('3 cage', await ev(), await st())
        # 4) domínio: Serralheria Infinita
        print(await pg.evaluate("() => T.setup('welder', 'trovao')"))
        await pg.evaluate("() => { T.place(190, 250); Game.current.app.fight.p1.meter = 200; T.run(2); }")
        await tap('domain')
        await pg.evaluate("() => T.run(140)")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/w_domain.png')
        # maçarico no domínio (mais longo, solda os pés) e o portão duplo
        await pg.evaluate("() => { T.place(200, 250); T.run(1); }")
        await tap('special')
        await pg.evaluate("() => T.run(40)")
        print('4 torch in domain', await st())
        await pg.evaluate("() => { T.run(30); T.inp('down', true); T.run(1); }")
        await tap('special')
        await pg.evaluate("() => { T.inp('down', false); T.run(28); }")
        await pg.screenshot(path=os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/w_domain_gates.png')
        g = await pg.evaluate("() => Game.current.app.scene.entities.filter(e => e instanceof Game.IronGate).map(e => [Math.round(e.x), e.solid])")
        print('4b double gate', g, await st())
        await pg.evaluate("() => T.run(400)")
        print('4c', await ev(), await st())
        print('errors', errors)
        await b.close()
asyncio.run(main())
