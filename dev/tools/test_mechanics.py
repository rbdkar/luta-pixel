import os
import asyncio, json
from playwright.async_api import async_playwright

URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')

HARNESS = """
() => {
  window.T = {};
  const app = Game.current.app;
  T.ev = [];
  for (const n of ['hit','block','ko','dizzy','fire','fireBig','throw','dash','jump','knockdown','clash','timeup','perfect']) {
    Game.events.on(n, (d) => T.ev.push(n + (d && d.attacker ? ':' + d.attacker.team : '') + (d && d.target && d.target.team ? '>' + d.target.team : '')));
  }
  T.Script = class { constructor(){ this.held={}; this.presses={}; } axisX(){ return (this.held.right?1:0)-(this.held.left?1:0); } isHeld(a){ return !!this.held[a]; } consumePress(a){ const v=!!this.presses[a]; this.presses[a]=false; return v; } update(){} reset(){} };
  T.setup = (c1, c2) => {
    app.menu.close();
    app.selection = {char: c1, mode: 'arcade', level: 'normal'};
    app.ladder = [{p2: c2, level: 'normal', stage: 'campo'}];
    app.stageIndex = 0;
    app.startStage(true);
    const f = app.fight;
    T.ctl = new T.Script();
    f.p2.controller = T.ctl;
    // pula a apresentação do round
    for (let i = 0; i < 120 && f.state !== 'fight'; i++) app.frame(1/60);
    T.ev.length = 0;
    return f.state;
  };
  T.run = (frames) => { for (let i = 0; i < frames; i++) app.frame(1/60); };
  T.inp = (a, on) => Game.current.input.setVirtual(a, on);
  T.place = (x1, x2) => { const f = app.fight; f.p1.placeAt(x1, app.scene.floorY); f.p2.placeAt(x2, app.scene.floorY); };
  T.state = () => { const f = app.fight; return {p1: {x: Math.round(f.p1.cx), hp: f.p1.hp, st: f.p1.state, h: f.p1.h, face: f.p1.facing, stun: Math.round(f.p1.stun)}, p2: {x: Math.round(f.p2.cx), hp: f.p2.hp, st: f.p2.state, face: f.p2.facing, stun: Math.round(f.p2.stun)}, fs: f.state, time: Math.round(f.time*10)/10, wins: f.wins}; };
  return 'ok';
}
"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate(HARNESS)
        ev = lambda: pg.evaluate("() => T.ev.slice()")
        st = lambda: pg.evaluate("() => T.state()")

        # 1) defesa: P2 (garoto) soca, P1 segura para trás (esquerda)
        await pg.evaluate("() => T.setup('hood','trovao')")
        await pg.evaluate("() => { T.place(8, 30); T.inp('left', true); T.run(2); }")
        await pg.evaluate("() => { T.ctl.presses.punch = true; T.run(20); T.ctl.presses.punch = true; T.run(30); }")
        print('1 block:', await ev(), await st())
        await pg.evaluate("() => T.inp('left', false)")

        # 2) sem defender: apanha
        await pg.evaluate("() => { T.ev.length = 0; T.place(200, 222); T.ctl.presses.punch = true; T.run(40); }")
        print('2 hit:', await ev(), await st())

        # 3) agachado: bola pequena passa por cima
        await pg.evaluate("() => T.setup('trovao','hood')")
        await pg.evaluate("() => { T.place(150, 260); T.inp('down', true); T.run(5); T.ctl.presses.special = true; T.run(90); }")
        print('3 crouch vs small ball:', await ev(), await st())
        await pg.evaluate("() => T.inp('down', false)")
        # 3b) em pé leva a bola
        await pg.evaluate("() => { T.ev.length = 0; T.run(40); T.place(150, 260); T.run(2); T.ctl.presses.special = true; T.run(90); }")
        print('3b standing vs small ball:', await ev(), await st())

        # 4) comando ↓ ↘ → + soco (P1 encapuzado virado para a direita)
        await pg.evaluate("() => T.setup('hood','trovao')")
        await pg.evaluate("""() => { T.place(150, 300);
          T.inp('down', true); T.run(3); T.inp('right', true); T.run(3); T.inp('down', false); T.run(3);
          Game.current.input.setVirtual('punch', true); T.run(2); Game.current.input.setVirtual('punch', false); T.inp('right', false); T.run(60); }""")
        print('4 motion input:', await ev(), await st())

        # 5) dash: dois toques para frente
        await pg.evaluate("() => { T.ev.length = 0; T.place(150, 300); T.run(30); }")
        x0 = (await st())['p1']['x']
        await pg.evaluate("""() => { T.inp('right', true); T.run(2); T.inp('right', false); T.run(4); T.inp('right', true); T.run(2); T.inp('right', false); T.run(20); }""")
        s5 = await st()
        print('5 dash:', await ev(), 'moved', s5['p1']['x'] - x0)

        # 6) golpe aéreo não se defende agachado
        await pg.evaluate("() => T.setup('hood','trovao')")
        await pg.evaluate("""() => { T.ev.length = 0; T.place(462, 504);
          T.ctl.held.right = true; T.ctl.held.down = true; // P2 (à direita) agachado defendendo (para trás = direita)
          T.inp('right', true); Game.current.input.setVirtual('jump', true); T.run(2); Game.current.input.setVirtual('jump', false); T.inp('right', false);
          T.run(18); Game.current.input.setVirtual("punch", true); T.run(2); Game.current.input.setVirtual("punch", false); T.run(40); }""")
        print('6 overhead vs crouch-block:', await ev(), await st())

        # 7) em pé defende o golpe aéreo
        await pg.evaluate("() => T.setup('hood','trovao')")
        await pg.evaluate("""() => { T.ev.length = 0; T.place(462, 504);
          T.ctl.held.right = true;
          T.inp('right', true); Game.current.input.setVirtual('jump', true); T.run(2); Game.current.input.setVirtual('jump', false); T.inp('right', false);
          T.run(18); Game.current.input.setVirtual("punch", true); T.run(2); Game.current.input.setVirtual("punch", false); T.run(40); }""")
        print('7 overhead vs stand-block:', await ev(), await st())

        # 8) combo completo do encapuzado + tontura
        await pg.evaluate("() => T.setup('hood','glasses')")
        await pg.evaluate("""() => { T.ev.length = 0; T.place(200, 220);
          for (let k = 0; k < 3; k++) { Game.current.input.setVirtual('punch', true); T.run(2); Game.current.input.setVirtual('punch', false); T.run(14); } T.run(60); }""")
        print('8 combo:', await ev(), await st())

        # 9) fim do tempo
        await pg.evaluate("() => T.setup('trovao','glasses')")
        await pg.evaluate("() => { T.place(200, 220); Game.current.input.setVirtual('punch', true); T.run(2); Game.current.input.setVirtual('punch', false); T.run(30); Game.current.app.fight.time = 0.3; T.ev.length=0; T.run(200); }")
        print('9 timeup:', await ev(), await st())

        # 10) canto: quem bate é empurrado
        await pg.evaluate("() => T.setup('trovao','glasses')")
        await pg.evaluate("() => { T.place(30, 8); T.run(1); }")
        s0 = await st()
        await pg.evaluate("() => { T.ev.length = 0; Game.current.input.setVirtual('punch', true); T.run(2); Game.current.input.setVirtual('punch', false); T.run(30); }")
        s1 = await st()
        print('10 corner: before', s0['p1'], s0['p2'], 'after', s1['p1'], s1['p2'], await ev())
        print('errors', errors)
        await b.close()

if __name__ == "__main__":
    asyncio.run(main())
