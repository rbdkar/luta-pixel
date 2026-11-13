import os
"""Fotos dos golpes novos (chute, rasteira, rastros, dash, CONTRA!) num instante exato:
o laço da página fica parado e os quadros são dados à mão."""
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = os.environ.get('LUTA_SHOTS', '/home/claude/work/review') + '/'
INIT = """() => {
  const app = Game.current.app;
  window.__orig = app.frame.bind(app);
  app.frame = (dt) => { if (!window.__hold) window.__orig(dt); };
  window.S = {};
  S.idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
  S.setup = (c1, c2, stage) => {
    window.__hold = true;
    app.menu.close();
    app.selection = {char: c1, mode: 'arcade', level: 'normal'};
    app.ladder = [{p2: c2, level: 'normal', stage}];
    app.stageIndex = 0;
    app.startStage(true);
    app.ui.setHint(null);
    const f = app.fight;
    S.ctl = { held: {}, presses: {}, axisX(){ return (this.held.right?1:0)-(this.held.left?1:0); }, isHeld(a){ return !!this.held[a]; }, consumePress(a){ const v = !!this.presses[a]; this.presses[a] = false; return v; }, update(){} };
    f.p2.controller = S.ctl;
    for (let i = 0; i < 400 && f.state !== 'fight'; i++) __orig(1/60);
    S.run(30);
  };
  S.go = () => { window.__hold = true; };
  S.run = (n) => { for (let i = 0; i < n; i++) __orig(1/60); };
  S.inp = (a, on) => Game.current.input.setVirtual(a, on);
  S.tap = (a) => { S.inp(a, true); S.run(1); S.inp(a, false); };
  S.place = (x1, x2) => { const f = app.fight; f.p1.placeAt(x1, app.scene.floorY); f.p2.placeAt(x2, app.scene.floorY); S.run(1); };
  S.until = (pred, max = 90) => { for (let i = 0; i < max && !pred(); i++) S.run(1); };
  return 'ok';
}"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(1200)
        await pg.evaluate(INIT)
        shot = lambda name: pg.screenshot(path=OUT + name)

        # 1) Garoto: soco, soco, CHUTE (arco do chute)
        await pg.evaluate("""() => { S.setup('kid', 'glasses', 'campo'); }""")
        await pg.wait_for_timeout(1700)
        await pg.evaluate("""() => { S.place(200, 224);
          S.tap('punch'); S.run(13); S.tap('punch'); S.run(14); S.tap('punch');
          S.until(() => { const a = Game.current.app.fight.p1.attack; return a && a.kind === 'kick' && a.trailed; }); S.run(3); }""")
        await shot('f_kid_kick.png')

        # 2) Encapuzado: rasteira em quem defende em pé (meia-lua no chão)
        await pg.evaluate("""() => { S.setup('hood', 'glasses', 'dojo'); }""")
        await pg.wait_for_timeout(1700)
        await pg.evaluate("""() => { S.place(200, 222); S.ctl.held.right = true; S.run(3);
          S.inp('down', true); S.run(2); S.tap('punch');
          S.until(() => { const a = Game.current.app.fight.p1.attack; return a && a.kind === 'sweep' && a.trailed; }); S.run(2); S.inp('down', false); }""")
        await shot('f_hood_sweep.png')

        # 3) Trovão: dash com fantasmas, já virando soco
        await pg.evaluate("""() => { S.setup('trovao', 'corvo', 'bambuzal'); }""")
        await pg.wait_for_timeout(1700)
        await pg.evaluate("""() => { S.place(120, 320);
          S.tap('right'); S.run(3); S.tap('right'); S.run(7); }""")
        await shot('f_trovao_dash.png')

        # 4) CONTRA!: a Gélida acerta o soco no começo do chute do Corvo
        await pg.evaluate("""() => { S.setup('gelida', 'corvo', 'cidade'); }""")
        await pg.wait_for_timeout(1700)
        await pg.evaluate("""() => { S.place(200, 224);
          Game.current.app.fight.p2.startAttack('kick'); S.tap('punch'); S.run(5); }""")
        await shot('f_contra.png')

        # 5) Corvo: chute que derruba e o quique no chão
        await pg.evaluate("""() => { S.setup('corvo', 'ampulheta', 'deserto'); }""")
        await pg.wait_for_timeout(1700)
        await pg.evaluate("""() => { S.place(200, 226);
          S.tap('punch'); S.run(13); S.tap('punch'); S.run(14); S.tap('punch');
          let bounced = false; const off = Game.events.on('bounce', () => { bounced = true; });
          S.until(() => bounced, 120); S.run(4); }""")
        await shot('f_corvo_bounce.png')

        # 6) Ampulheta: soco (riscos) no Órbita, no Observatório
        await pg.evaluate("""() => { S.setup('ampulheta', 'orbita', 'observatorio'); }""")
        await pg.wait_for_timeout(1700)
        await pg.evaluate("""() => { S.place(200, 223);
          S.tap('punch'); S.until(() => { const a = Game.current.app.fight.p1.attack; return a && a.trailed; }); S.run(1); }""")
        await shot('f_amp_jab.png')

        print('errors:', errors)
        await b.close()

if __name__ == "__main__":
    asyncio.run(main())
