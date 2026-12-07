"""Dama: combo, Peão em Marcha (captura, trava, quebra, promoção), Salto do Cavalo (por cima, pisão de
cima, para trás), Roque, XEQUE-MATE e Tabuleiro Infinito (Zugzwang, peão de duas casas)."""
import asyncio
import json
from playwright.async_api import async_playwright
from test_mechanics import URL, HARNESS


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        pg.on('console', lambda m: errors.append('console: ' + m.text) if m.type == 'error' else None)
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        await pg.evaluate(HARNESS)
        print('setup', await pg.evaluate("() => T.setup('dama', 'trovao')"))
        r = await pg.evaluate("""() => { const f = Game.current.app.fight; const sc = Game.current.app.scene; const out = {};
          window.EV = []; for (const n of ['pawnPlace', 'pawnStep', 'pawnLeap', 'pawnCapture', 'pawnBreak', 'pawnPromote', 'queenRush',
              'knightJump', 'knightLand', 'toss', 'check', 'matePiece', 'checkmate', 'zugzwang', 'sureHit', 'block'])
            Game.events.on(n, (d = {}) => EV.push(n + (d.result !== undefined ? ':' + d.result : '') + (d.piece ? ':' + d.piece : '') + (d.castle ? ':roque' : '')));
          const pawns = () => sc.entities.filter((e) => e instanceof Game.Pawn && !e.dead);
          const reset = () => { f.p1.hp = 100; f.p2.hp = 100; f.p1.specialCooldown = 0; f.p1.attack = null; f.p1.enterIdle(); f.p2.enterIdle();
            for (const e of pawns()) e.dead = true; T.ctl.held = {}; T.ctl.presses = {}; EV.length = 0; };
          // combo J J J
          reset(); T.place(200, 222); T.run(2); let hp = f.p2.hp;
          for (let k = 0; k < 3; k++) { T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(14); }
          T.run(50);
          out.combo = [hp - f.p2.hp, f.p2.state];
          T.run(150);
          // peão de meia distância: marcha até a casa da frente dele e captura
          reset(); T.place(150, 250); T.run(2); hp = f.p2.hp;
          T.inp('special', true); T.run(1); T.inp('special', false);
          let steps = []; for (let i = 0; i < 60 * 5; i++) { T.run(1); const pw = pawns()[0]; if (pw && steps[steps.length - 1] !== Math.round(pw.px)) steps.push(Math.round(pw.px)); }
          out.peao = [hp - f.p2.hp, f.p2.state, steps.slice(0, 12), EV.slice()];
          T.run(120);
          // defendendo: o peão salta, bate na defesa e quebra
          reset(); T.place(150, 250); T.run(2); hp = f.p2.hp;
          T.ctl.held.right = true;
          T.inp('special', true); T.run(1); T.inp('special', false); T.run(60 * 5);
          T.ctl.held.right = false;
          out.peao_defendido = [hp - f.p2.hp, pawns().length, EV.slice()];
          T.run(60);
          // um soco do adversário quebra o peão (ele pula para perto e bate)
          reset(); T.place(150, 230); T.run(2); hp = f.p2.hp;
          T.inp('special', true); T.run(1); T.inp('special', false); T.run(30);
          const pw0 = pawns()[0]; f.p2.placeAt(pw0.px + 16 - f.p2.w / 2, sc.floorY); f.p2.facing = -1; T.run(1);
          T.inp('down', false); T.ctl.held.down = true; T.ctl.presses.punch = true; T.run(30); T.ctl.held.down = false;
          out.peao_quebrado = [pawns().length, EV.slice()];
          T.run(60);
          // promoção: o adversário longe; 6 casas e vira dama, que avança nele
          reset(); T.place(60, 330); T.run(2); hp = f.p2.hp;
          T.inp('special', true); T.run(1); T.inp('special', false);
          for (let i = 0; i < 60 * 6; i++) { T.run(1); if (EV.includes('queenRush')) { if (!out.queenAt) out.queenAt = Math.round(pawns()[0] ? pawns()[0].px : -1); } }
          out.promocao = [hp - f.p2.hp, f.p2.state, EV.filter((e) => !e.startsWith('pawnStep')), EV.filter((e) => e === 'pawnStep').length];
          T.run(150);
          // Salto do Cavalo: por cima dele, pousa atrás e pisa
          reset(); T.place(160, 220); T.run(2); hp = f.p2.hp;
          const side0 = Math.sign(f.p2.cx - f.p1.cx);
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false);
          let maxH = 0; for (let i = 0; i < 90; i++) { T.run(1); maxH = Math.max(maxH, sc.floorY - f.p1.feet); }
          out.cavalo = [hp - f.p2.hp, f.p2.state, 'altura', Math.round(maxH), 'lado antes/depois', side0, Math.sign(f.p2.cx - f.p1.cx), f.p1.state, EV.slice()];
          T.run(150);
          // agachado defendendo: o pisão é de cima, entra
          reset(); T.place(160, 220); T.run(2); hp = f.p2.hp;
          T.ctl.held.right = true; T.ctl.held.down = true;
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false);
          // ela vai pousar do outro lado: ele precisa segurar para o outro lado para defender
          for (let i = 0; i < 90; i++) { T.run(1); }
          T.ctl.held.right = false; T.ctl.held.down = false;
          out.cavalo_agachado = [hp - f.p2.hp, EV.slice()];
          T.run(150);
          // em pé defendendo o lado certo (ela atravessa: segura para a direita depois que ela passa)
          reset(); T.place(160, 220); T.run(2); hp = f.p2.hp;
          T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false);
          for (let i = 0; i < 90; i++) { T.run(1); const side = Math.sign(f.p1.cx - f.p2.cx); T.ctl.held.right = side < 0; T.ctl.held.left = side > 0; }
          T.ctl.held = {};
          out.cavalo_defendido_em_pe = [hp - f.p2.hp, EV.slice()];
          T.run(150);
          // para trás: foge três casas
          reset(); T.place(200, 222); T.run(2); let x0 = f.p1.cx;
          T.inp('left', true); T.inp('down', true); T.run(1); T.inp('special', true); T.run(1); T.inp('special', false); T.inp('down', false);
          T.run(3); T.inp('left', false); T.run(90);
          out.cavalo_para_tras = [Math.round(f.p1.cx - x0), f.p1.state, EV.slice()];
          T.run(60);
          // Roque: agarra, troca de lugar e a torre cai
          reset(); T.place(200, 216); T.run(2); hp = f.p2.hp; const a0 = [Math.round(f.p1.cx), Math.round(f.p2.cx)];
          T.inp('right', true); T.inp('punch', true); T.run(1); T.inp('punch', false); T.run(40); T.inp('right', false);
          out.roque = [hp - f.p2.hp, a0, [Math.round(f.p1.cx), Math.round(f.p2.cx)], f.p2.state, EV.slice()];
          T.run(200);
          // XEQUE-MATE
          reset(); f.p1.meter = f.p1.maxMeter; T.place(160, 260); T.run(2); hp = f.p2.hp;
          T.inp('super', true); T.run(1); T.inp('super', false); T.run(60 * 4);
          out.super = [hp - f.p2.hp, f.p2.state, f.p1.state, EV.slice()];
          T.run(200);
          // XEQUE-MATE defendido: a fileira bate na defesa e para
          reset(); f.p1.meter = f.p1.maxMeter; T.place(160, 260); T.run(2); hp = f.p2.hp;
          T.ctl.held.right = true; T.inp('super', true); T.run(1); T.inp('super', false); T.run(60 * 3); T.ctl.held.right = false;
          out.super_defendido = [hp - f.p2.hp, f.p1.state, EV.slice()];
          T.run(150);
          // Tabuleiro Infinito: parado = Zugzwang; peão de duas casas; acerto garantido
          reset(); f.p1.meter = f.p1.maxMeter; T.place(150, 290); T.run(2); hp = f.p2.hp;
          T.inp('domain', true); T.run(1); T.inp('domain', false); T.run(150);
          f.p1.specialCooldown = 0; T.inp('special', true); T.run(1); T.inp('special', false); T.run(40);
          const pw = pawns()[0]; const st0 = pw ? pw.px : null; T.run(60); const st1 = pw ? pw.px : null;
          T.run(60 * 6);
          out.dominio = [hp - f.p2.hp, 'peão andou', st0 !== null ? Math.round(st1 - st0) : null, EV.filter((e) => !e.startsWith('pawnStep')), !!sc.domain];
          return out; }""")
        for k, v in r.items():
            print(k, json.dumps(v, ensure_ascii=False))
        print('ERROS', errors[:8])
        await b.close()

asyncio.run(main())
