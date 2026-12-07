"""Dama: Tabuleiro Infinito (Zugzwang, peão de duas casas, até três peões, cavalo sem espera, acerto garantido)."""
import asyncio, json
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL); await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        print('setup', await pg.evaluate("() => T.setup('dama', 'trovao')"))
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const sc = Game.current.app.scene; const out = {};
          window.EV = []; for (const n of ['pawnPlace', 'pawnLeap', 'pawnCapture', 'pawnBreak', 'pawnPromote', 'queenRush', 'knightJump', 'knightLand', 'zugzwang', 'sureHit'])
            Game.events.on(n, (d = {}) => EV.push(n + (d.result !== undefined ? ':' + d.result : '')));
          const pawns = () => sc.entities.filter((e) => e instanceof Game.Pawn && !e.dead);
          f.p1.meter = f.p1.maxMeter; T.place(150, 290); T.run(2); let hp = f.p2.hp;
          T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(150);
          out.zug_parado = [hp - f.p2.hp, EV.slice(), sc.domain && sc.domain.phase];
          // três peões seguidos, cada um anda duas casas por passo
          EV.length = 0;
          const made = [];
          for (let k = 0; k < 4; k++) { f.p1.specialCooldown = 0; T.inp('special', true); T.run(1); T.inp('special', false); T.run(36); made.push(pawns().length); }
          const pw = pawns()[0]; const a = pw ? pw.px : null; T.run(Math.round(60 * 0.6)); const b2 = pw ? pw.px : null;
          out.pecas = [made, 'passo', a !== null ? Math.round(b2 - a) : null];
          T.run(120);
          // cavalo sem espera
          f.p1.specialCooldown = 0; T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false); T.run(80);
          out.cavalo_cd = Math.round(f.p1.specialCooldown * 100) / 100;
          T.run(60 * 4);
          out.fim = [hp - f.p2.hp, EV.filter((e) => e !== 'pawnPlace'), f.time];
          return out; }""")
        for k, v in r.items(): print(k, json.dumps(v, ensure_ascii=False))
        print('ERROS', errors[:5])
        await b.close()
asyncio.run(main())
