"""Combate mais fluido: combo soco-soco-chute, rasteira (baixo), defesa por perto,
contra-golpe, dash -> golpe, quique no chão, rastros e buffer de botões."""
import asyncio, json
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS

EXTRA = """
() => {
  for (const n of ['counterHit','bounce','dash']) Game.events.on(n, (d) => T.ev.push(n));
  T.f = () => Game.current.app.fight;
  T.sc = () => Game.current.app.scene;
  T.tap = (a, hold = 2) => { Game.current.input.setVirtual(a, true); T.run(hold); Game.current.input.setVirtual(a, false); };
  T.swooshes = 0;
  const add = Game.Scene.prototype.add;
  Game.Scene.prototype.add = function (e) { if (e instanceof Game.Swoosh) T.swooshes++; return add.call(this, e); };
  return 'ok';
}
"""

CHARS = ['kid', 'hood', 'glasses', 'brasa', 'welder', 'gelida', 'trovao', 'corvo', 'ampulheta', 'orbita']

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

        # 1) combo J J J de todos: soco, soco, chute (o 3º derruba)
        print('== combo J J J')
        for c in CHARS:
            await pg.evaluate("(c) => T.setup(c, 'glasses')", c)
            await pg.evaluate("""() => { T.place(200, 222); T.run(2); T.swooshes = 0; const kinds = [];
              for (let k = 0; k < 3; k++) { T.tap('punch'); for (let i = 0; i < 14; i++) { T.run(1); const a = T.f().p1.attack; if (a && kinds[kinds.length-1] !== a.kind) kinds.push(a.kind); } }
              T.kinds = kinds; T.run(70); }""")
            e = await ev()
            kinds = await pg.evaluate("() => T.kinds")
            sw = await pg.evaluate("() => T.swooshes")
            s = await st()
            print(f'  {c:10s} golpes={kinds} hits={sum(1 for x in e if x.startswith("hit"))} kd={"knockdown" in " ".join(e)} bounce={"bounce" in e} swoosh={sw} hp2={s["p2"]["hp"]}')

        # 2) rasteira (↓+J) de todos contra quem defende EM PÉ -> acerta e derruba
        print('== rasteira vs defesa em pé / agachada')
        for c in CHARS:
            res = []
            for crouch in (False, True):
                await pg.evaluate("(c) => T.setup(c, 'glasses')", c)
                await pg.evaluate("""(crouch) => { T.place(200, 220); T.ctl.held.right = true; if (crouch) T.ctl.held.down = true; T.run(4);
                  T.inp('down', true); T.run(2); T.tap('punch'); T.run(3); T.kind = T.f().p1.attack && T.f().p1.attack.kind; T.run(30); T.inp('down', false); T.run(40); }""", crouch)
                e = await ev()
                kind = await pg.evaluate("() => T.kind")
                res.append((kind, [x for x in e if x.startswith(('hit', 'block', 'knock'))]))
            print(f'  {c:10s} em pé: {res[0]}  agachado: {res[1]}')

        # 3) defesa por perto: segurar para trás com golpe vindo -> fica parado e defende
        print('== defesa por perto')
        await pg.evaluate("() => T.setup('kid', 'glasses')")
        await pg.evaluate("() => { T.place(200, 236); T.run(2); T.inp('left', true); T.run(1); T.ctl.presses.punch = true; T.x0 = T.f().p1.cx; T.run(8); T.x1 = T.f().p1.cx; T.g = T.f().p1.guarding; T.run(30); T.inp('left', false); }")
        print('  parado?', await pg.evaluate("() => [Math.round(T.x0), Math.round(T.x1), T.g]"), await ev())
        await pg.evaluate("() => { T.ev.length = 0; T.place(150, 330); T.run(20); T.x0 = T.f().p1.cx; T.inp('left', true); T.run(20); T.inp('left', false); T.x1 = T.f().p1.cx; }")
        print('  sem ameaça anda para trás:', await pg.evaluate("() => [Math.round(T.x0), Math.round(T.x1)]"))

        # 4) contra-golpe: acertar no começo do golpe do outro
        print('== contra-golpe')
        await pg.evaluate("() => T.setup('kid', 'glasses')")
        await pg.evaluate("() => { T.place(200, 220); T.run(2); T.f().p2.startAttack('kick'); T.tap('punch', 1); T.run(40); }")
        print(' ', await ev(), await st())

        # 5) dash -> golpe
        print('== dash -> soco')
        await pg.evaluate("() => T.setup('hood', 'glasses')")
        await pg.evaluate("""() => { T.place(120, 300); T.run(4);
          T.inp('right', true); T.run(2); T.inp('right', false); T.run(3); T.inp('right', true); T.run(2); T.inp('right', false);
          T.run(8); T.s0 = T.f().p1.state; T.tap('punch'); T.run(2); T.s1 = T.f().p1.state; T.k = T.f().p1.attack && T.f().p1.attack.kind; T.run(40); }""")
        print(' ', await pg.evaluate("() => [T.s0, T.s1, T.k]"), await ev())

        # 6) buffer: apertar soco um pouco antes de terminar o golpe anterior emenda o combo
        print('== buffer')
        await pg.evaluate("() => T.setup('kid', 'glasses')")
        await pg.evaluate("""() => { T.place(200, 222); T.run(2); T.tap('punch', 1); T.run(5); T.tap('punch', 1);
          const kinds = []; for (let i = 0; i < 40; i++) { T.run(1); const a = T.f().p1.attack; if (a && kinds[kinds.length-1] !== a.kind) kinds.push(a.kind); } T.kinds = kinds; }""")
        print('  apertos cedo:', await pg.evaluate("() => T.kinds"))
        await pg.evaluate("() => T.setup('kid', 'glasses')")
        await pg.evaluate("""() => { T.place(200, 222); T.run(2); T.tap('punch', 1); T.run(1); T.tap('punch', 1); T.run(60);
          const k = []; T.tap('punch', 1); for (let i = 0; i < 30; i++) { T.run(1); const a = T.f().p1.attack; if (a && k[k.length-1] !== a.kind) k.push(a.kind); } T.k2 = k; }""")
        print('  aperto velho não vale depois de 1s:', await pg.evaluate("() => T.k2"))

        # 7) escala do combo: dano dos golpes seguidos diminui
        print('== escala do combo (Corvo no canto)')
        await pg.evaluate("() => T.setup('corvo', 'glasses')")
        await pg.evaluate("""() => { T.place(470, 500); T.run(2); const f = T.f(); const hp = [f.p2.hp];
          for (let r = 0; r < 3; r++) { for (let k = 0; k < 3; k++) { T.tap('punch'); T.run(13); hp.push(f.p2.hp); } T.run(4); }
          T.hp = hp; }""")
        print('  hp:', await pg.evaluate("() => T.hp"))

        print('errors:', errors[:8])
        await b.close()

asyncio.run(main())
