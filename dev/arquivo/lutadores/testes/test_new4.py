"""Marionete e Pavio: fio, puxão, controles trocados, espetáculo, bomba, bomba-relógio (batata
quente), barril e os dois domínios. Usa o mesmo harness dos outros testes."""
import asyncio
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS

EXTRA = """
() => {
  for (const n of ['stringAttach','yank','inverted','puppetCatch','puppetCut','timebombPlant','timebombPass','timebombBoom',
                   'boom','boomBig','boomSmall','bombBounce','sureHit','tangle','threadShot']) Game.events.on(n, () => T.ev.push(n));
  T.f = () => Game.current.app.fight;
  T.sc = () => Game.current.app.scene;
  T.tap = (a, hold = 2) => { Game.current.input.setVirtual(a, true); T.run(hold); Game.current.input.setVirtual(a, false); };
  T.count = (cls) => T.sc().entities.filter((e) => e instanceof Game[cls] && !e.dead).length;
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
        await pg.wait_for_timeout(1000)
        await pg.evaluate(HARNESS)
        await pg.evaluate(EXTRA)
        ev = lambda: pg.evaluate("() => T.ev.slice()")
        st = lambda: pg.evaluate("() => T.state()")

        # 1) Fio: lança, prende, K de novo puxa, J J J
        print('== Marionete: fio -> puxão -> combo')
        await pg.evaluate("() => T.setup('marionete', 'glasses')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(150, 260); T.run(2);
          T.tap('special'); T.run(30); const attached = T.count('PuppetString');
          const x0 = f.p2.cx; T.tap('special'); T.run(16); const x1 = f.p2.cx; const s1 = f.p2.state;
          T.tap('punch'); T.run(13); T.tap('punch'); T.run(14); T.tap('punch'); T.run(60);
          return { attached, x0: Math.round(x0), x1: Math.round(x1), s1, hp: f.p2.hp }; }""")
        print(' ', r, await ev())

        # 2) Fios Trocados de perto: controles trocados e o boneco anda para o lado errado
        print('== Marionete: fios trocados')
        await pg.evaluate("() => T.setup('marionete', 'glasses')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(200, 236); T.run(2);
          T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(30);
          const inv = f.p2.inverted; const x0 = f.p2.cx; T.ctl.held.right = true; T.run(30); T.ctl.held.right = false; const x1 = f.p2.cx;
          T.run(200); const after = f.p2.inverted;
          const y0 = f.p2.cx; T.ctl.held.right = true; T.run(20); T.ctl.held.right = false; const y1 = f.p2.cx;
          return { inv: +inv.toFixed(2), segurandoDireita: Math.round(x1 - x0), depois: +after.toFixed(2), normal: Math.round(y1 - y0) }; }""")
        print(' ', r, await ev())

        # 3) Espetáculo (super): pega, dança e cai
        print('== Marionete: Espetáculo')
        await pg.evaluate("() => T.setup('marionete', 'glasses')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(160, 250); f.p1.meter = 100; T.run(2);
          T.tap('super'); const states = []; for (let i = 0; i < 240; i++) { T.run(1); if (i % 20 === 0) states.push(f.p2.state); }
          return { states, hp: f.p2.hp, p1: f.p1.state }; }""")
        print(' ', r, await ev())

        # 4) Bomba em arco: perto, normal e longe
        print('== Pavio: bomba (perto / normal / longe)')
        for d, label in ((-1, 'perto'), (0, 'normal'), (1, 'longe')):
            await pg.evaluate("() => T.setup('pavio', 'glasses')")
            r = await pg.evaluate("""(d) => { const f = T.f(); T.place(140, 380); T.run(2);
              if (d) T.inp(d > 0 ? 'right' : 'left', true);
              T.tap('special'); T.run(14); if (d) T.inp(d > 0 ? 'right' : 'left', false);
              let maxX = 0; for (let i = 0; i < 140; i++) { T.run(1); const b = T.sc().entities.find((e) => e instanceof Game.Bomb); if (b) maxX = Math.max(maxX, b.cx); }
              return Math.round(maxX - f.p1.cx); }""", d)
            print(f'  {label}: a bomba foi até {r}px', (await ev())[-3:])
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(140, 250); T.run(2); T.tap('special'); T.run(120); return f.p2.hp; }""")
        print('  bomba acertando quem está a 110px: vida', r, await ev())

        # 5) Bomba-relógio: gruda, o boneco acerta o Pavio (passa), o Pavio acerta de volta (volta), explode
        print('== Pavio: bomba-relógio (batata quente)')
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(200, 222); T.run(2);
          T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(20);
          const tb = () => T.sc().entities.find((e) => e instanceof Game.TimeBomb && !e.dead);
          const c1 = tb() && tb().carrier === f.p2 ? 'p2' : '?';
          T.ctl.presses.punch = true; T.run(30);
          const c2 = tb() && (tb().carrier === f.p1 ? 'p1' : 'p2');
          T.run(40); T.tap('punch'); T.run(30);
          const c3 = tb() && (tb().carrier === f.p1 ? 'p1' : 'p2');
          const hp = [f.p1.hp, f.p2.hp];
          for (let i = 0; i < 400 && tb(); i++) T.run(1);
          return { c1, c2, c3, hpAntes: hp, hpDepois: [f.p1.hp, f.p2.hp] }; }""")
        print(' ', r, await ev())
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(150, 300); T.run(2);
          T.inp('down', true); T.run(1); T.tap('special'); T.inp('down', false); T.run(5);
          const tb = T.sc().entities.find((e) => e instanceof Game.TimeBomb); const floor = tb && !tb.carrier;
          f.p2.placeAt(f.p1.cx + 20, T.sc().floorY); for (let i = 0; i < 480 && T.sc().entities.some((e) => e instanceof Game.TimeBomb); i++) T.run(1);
          return { noChao: floor, hp2: f.p2.hp }; }""")
        print('  bomba-relógio no chão:', r)

        # 6) Barril (super)
        print('== Pavio: barril de pólvora')
        await pg.evaluate("() => T.setup('pavio', 'glasses')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(140, 300); f.p1.meter = 100; T.run(2); T.tap('super');
          let seen = 0; for (let i = 0; i < 260; i++) { T.run(1); if (T.count('PowderBarrel')) seen++; } return { framesRolando: seen, hp2: f.p2.hp, s2: f.p2.state }; }""")
        print(' ', r, await ev())

        # 7) Domínios: sure hits e o fio sempre preso
        for c in ('marionete', 'pavio'):
            await pg.evaluate("(c) => T.setup(c, 'glasses')", c)
            r = await pg.evaluate("""() => { const f = T.f(); T.place(180, 260); f.p1.meter = 200; T.run(2); T.tap('domain');
              for (let i = 0; i < 360; i++) T.run(1);
              return { dom: T.sc().domain && T.sc().domain.def.name, fios: T.count('PuppetString'), hp2: f.p2.hp }; }""")
            print(f'== domínio {c}:', r, (await ev())[-6:])

        # 8) Corvo copia o fio e a bomba
        print('== Corvo copiando')
        await pg.evaluate("() => T.setup('corvo', 'pavio')")
        r = await pg.evaluate("""() => { const f = T.f(); T.place(140, 260); T.run(2); T.ctl.presses.special = true; T.run(60);
          const copied = f.p1.copied; T.run(60); T.tap('special'); T.run(90); return { copied, bombas: T.ev.filter((e) => e === 'boom').length }; }""")
        print(' ', r)
        print('errors:', errors[:8])
        await b.close()

asyncio.run(main())
