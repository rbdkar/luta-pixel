"""Testa os 3 lutadores novos: cópia, Leitura, kunai, bolha, rebobinar, parada do tempo,
buraco negro, antigravidade, planar, supers e domínios."""
import asyncio, json
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS

EXTRA = """
() => {
  for (const n of ['copied','counter','rewind','floatUp','gravSlam','timeStop','timeResume','kunai','timeBubble','blackHole','holeCollapse','supernova','revoada','sureHit','domainOpen','super']) {
    Game.events.on(n, (d) => T.ev.push(n + (d && d.name ? ':' + d.name : '') + (d && d.debt !== undefined ? ':' + d.debt : '') + (d && d.heal !== undefined ? ':' + Math.round(d.heal) : '')));
  }
  T.f = () => Game.current.app.fight;
  T.sc = () => Game.current.app.scene;
  return 'ok';
}
"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' and 'ERR_TUNNEL' not in m.text and 'fonts' not in m.text else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        await pg.evaluate(EXTRA)
        ev = lambda: pg.evaluate("() => T.ev.slice()")
        st = lambda: pg.evaluate("() => T.state()")
        tap = "(a) => { Game.current.input.setVirtual(a, true); T.run(2); Game.current.input.setVirtual(a, false); }"

        # 1) Corvo sem cópia: kunai
        await pg.evaluate("() => T.setup('corvo','glasses')")
        await pg.evaluate("() => { T.place(150, 260); T.run(2); }")
        await pg.evaluate(tap, 'special')
        await pg.evaluate("() => T.run(60)")
        print('1 kunai:', await ev(), await st())

        # 2) Óculos joga um livro: o Corvo copia; K do Corvo agora joga livro
        await pg.evaluate("() => { T.ev.length = 0; T.place(150, 300); T.inp('down', true); T.run(3); T.ctl.presses.special = true; T.run(60); T.inp('down', false); T.run(20); }")
        cp = await pg.evaluate("() => T.f().p1.copied")
        await pg.evaluate("() => { T.place(150, 260); T.run(2); }")
        await pg.evaluate(tap, 'special')
        await pg.evaluate("() => T.run(70)")
        books = await pg.evaluate("() => T.ev.filter(e => e === 'throw').length")
        print('2 copy:', cp, await ev(), await st())

        # 3) Leitura: Corvo em postura, Óculos soca -> corvo aparece atrás e corta
        await pg.evaluate("() => T.setup('corvo','kid')")
        await pg.evaluate("() => { T.place(200, 222); T.run(2); T.inp('down', true); T.run(1); }")
        await pg.evaluate(tap, 'special')
        await pg.evaluate("() => { T.inp('down', false); T.run(2); T.ctl.presses.punch = true; T.run(50); }")
        print('3 counter:', await ev(), await st())

        # 4) Ampulheta: bolha deixa o Garoto lento
        await pg.evaluate("() => T.setup('ampulheta','kid')")
        await pg.evaluate("() => { T.place(150, 230); T.run(2); }")
        await pg.evaluate(tap, 'special')
        await pg.evaluate("() => T.run(30)")
        slow = await pg.evaluate("() => { const s = T.sc(); const f = T.f(); return [s.entities.filter(e => e instanceof Game.TimeBubble).length, s.timeScaleFor(f.p2), s.timeScaleFor(f.p1)]; }")
        print('4 bubble:', slow, await ev(), await st())

        # 5) Rebobinar: apanha e volta no tempo
        await pg.evaluate("() => T.setup('ampulheta','kid')")
        await pg.evaluate("() => { T.place(200, 222); T.run(30); T.ctl.presses.punch = true; T.run(18); T.ctl.presses.punch = true; T.run(40); }")
        hp_before = (await st())['p1']['hp']
        await pg.evaluate("() => { T.place(260, 330); T.run(5); T.inp('down', true); T.run(1); }")
        await pg.evaluate(tap, 'special')
        await pg.evaluate("() => { T.inp('down', false); T.run(50); }")
        print('5 rewind: hp antes', hp_before, await ev(), await st())

        # 6) Parada do Tempo
        await pg.evaluate("() => T.setup('ampulheta','kid')")
        await pg.evaluate("() => { T.place(200, 224); T.f().p1.meter = 100; T.run(2); }")
        await pg.evaluate(tap, 'super')
        await pg.evaluate("() => T.run(100)")
        ts = await pg.evaluate("() => !!T.sc().timeStop")
        await pg.evaluate("() => { for (let i = 0; i < 6; i++) { Game.current.input.setVirtual('punch', true); T.run(2); Game.current.input.setVirtual('punch', false); T.run(14); } T.run(140); }")
        print('6 timestop: parou?', ts, await ev(), await st())

        # 7) Órbita: buraco negro puxa
        await pg.evaluate("() => T.setup('orbita','glasses')")
        await pg.evaluate("() => { T.place(150, 260); T.run(2); }")
        x0 = (await st())['p2']['x']
        await pg.evaluate(tap, 'special')
        await pg.evaluate("() => T.run(90)")
        print('7 blackhole: x2', x0, '->', (await st())['p2']['x'], await ev(), await st())

        # 8) Antigravidade
        await pg.evaluate("() => T.setup('orbita','glasses')")
        await pg.evaluate("() => { T.place(150, 230); T.run(2); T.inp('down', true); T.run(1); }")
        await pg.evaluate(tap, 'special')
        await pg.evaluate("() => { T.inp('down', false); T.run(40); }")
        mid = await pg.evaluate("() => [T.f().p2.state, Math.round(T.f().p2.feet)]")
        await pg.evaluate("() => T.run(140)")
        print('8 antigrav:', mid, await ev(), await st())

        # 9) Planar
        await pg.evaluate("() => T.setup('orbita','glasses')")
        await pg.evaluate("() => { T.place(150, 300); T.run(2); T.inp('jump', true); T.run(60); }")
        air = await pg.evaluate("() => [T.f().p1.onGround, T.f().p1.floating, Math.round(T.f().p1.vy)]")
        await pg.evaluate("() => { T.inp('jump', false); T.run(60); }")
        print('9 glide:', air)

        # 10) supers
        for c in ('corvo', 'orbita'):
            await pg.evaluate("(c) => T.setup(c, 'glasses')", c)
            await pg.evaluate("() => { T.place(180, 230); T.f().p1.meter = 100; T.run(2); }")
            await pg.evaluate(tap, 'super')
            await pg.evaluate("() => T.run(260)")
            print('10 super', c, await ev(), await st())

        # 11) domínios
        for c in ('corvo', 'ampulheta', 'orbita'):
            await pg.evaluate("(c) => T.setup(c, 'kid')", c)
            await pg.evaluate("() => { T.place(180, 240); T.f().p1.meter = 200; T.run(2); }")
            await pg.evaluate(tap, 'domain')
            await pg.evaluate("() => T.run(420)")
            info = await pg.evaluate("() => { const d = T.sc().domain; return d ? [d.def.name, d.phase, Math.round(d.left)] : null; }")
            print('11 domain', c, info, await ev(), await st())
        print('ERROS:', errors)
        await b.close()

asyncio.run(main())
