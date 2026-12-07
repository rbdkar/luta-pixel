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
    """Mecânicas gerais com os lutadores do jogo (Madara e Sombra, só golpes básicos): defesa, dano,
    golpe aéreo (alto) contra defesa agachada/em pé, rasteira (baixo), combo, fim do tempo e canto."""
    fails = []
    def check(name, ok, info=''):
        print(('ok   ' if ok else 'FALHA'), name, info)
        if not ok: fails.append(name)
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
        tap = "(a) => { Game.current.input.setVirtual(a, true); T.run(2); Game.current.input.setVirtual(a, false); }"
        await pg.evaluate("() => { T.tap = " + tap + "; }")

        # 1) defesa: a Sombra (P2) soca, o Madara (P1) segura para trás
        await pg.evaluate("() => T.setup('madara','sombra')")
        await pg.evaluate("() => { T.place(200, 228); T.inp('left', true); T.run(2); T.ctl.presses.punch = true; T.run(20); T.ctl.presses.punch = true; T.run(30); T.inp('left', false); }")
        e, s = await ev(), await st()
        check('defesa segura o soco', any(x.startswith('block') for x in e) and s['p1']['hp'] == 100, (e, s['p1']))
        # 2) sem defender: apanha
        await pg.evaluate("() => { T.ev.length = 0; T.run(30); T.place(200, 228); T.ctl.presses.punch = true; T.run(40); }")
        e, s = await ev(), await st()
        check('sem defesa apanha', any(x.startswith('hit') for x in e) and s['p1']['hp'] < 100, (e, s['p1']))
        # 3) golpe aéreo não se defende agachado / 4) em pé defende
        for crouch, want in ((True, 'hit'), (False, 'block')):
            await pg.evaluate("() => T.setup('madara','sombra')")
            # em pé, segurar para trás longe do golpe é andar para trás: segura só quando o chute sai
            hold = "T.ctl.held.right = true; T.ctl.held.down = true; T.run(4);" if crouch else "T.run(4);"
            late = "" if crouch else "T.ctl.held.right = true;"
            await pg.evaluate("() => { T.ev.length = 0; T.place(196, 232); " + hold + " T.tap('jump'); T.run(14); " + late + " T.tap('punch'); T.run(40); }")
            e = await ev()
            check('chute aéreo contra defesa ' + ('agachada → acerta' if crouch else 'em pé → defendido'), any(x.startswith(want) for x in e), e)
        # 5) rasteira: baixo — passa pela defesa em pé, para na agachada
        for crouch, want in ((False, 'hit'), (True, 'block')):
            await pg.evaluate("() => T.setup('madara','sombra')")
            await pg.evaluate("() => { T.ev.length = 0; T.place(200, 228); T.ctl.held.right = true; T.ctl.held.down = " + ('true' if crouch else 'false') + "; T.run(4); T.inp('down', true); T.run(4); T.tap('punch'); T.run(30); T.inp('down', false); T.run(20); }")
            e = await ev()
            check('rasteira contra defesa ' + ('agachada → defendida' if crouch else 'em pé → acerta'), any(x.startswith(want) for x in e), e)
        # 6) combo jab, direto, chute
        await pg.evaluate("() => T.setup('madara','sombra')")
        await pg.evaluate("() => { T.ev.length = 0; T.place(200, 228); T.tap('punch'); T.run(10); T.tap('punch'); T.run(12); T.tap('punch'); T.run(60); }")
        e, s = await ev(), await st()
        check('combo de três golpes acerta três vezes', sum(1 for x in e if x.startswith('hit')) >= 3 and s['p2']['hp'] < 85, (e, s['p2']))
        # 7) fim do tempo
        await pg.evaluate("() => T.setup('sombra','madara')")
        await pg.evaluate("() => { T.place(200, 228); T.tap('punch'); T.run(30); Game.current.app.fight.time = 0.3; T.ev.length = 0; T.run(200); }")
        e = await ev()
        check('fim do tempo', 'timeup' in e, e)
        # 8) canto: quem bate de perto da parede é empurrado para trás
        await pg.evaluate("() => T.setup('sombra','madara')")
        await pg.evaluate("() => { T.place(60, 20); T.run(1); }")
        s0 = await st()
        await pg.evaluate("() => { T.ev.length = 0; T.tap('punch'); T.run(30); }")
        s1 = await st()
        check('no canto, o golpe empurra quem bate', s1['p1']['x'] >= s0['p1']['x'] and any(x.startswith('hit') or x.startswith('block') for x in await ev()), (s0['p1'], s1['p1']))
        check('sem erros', not errors, errors[:3])
        await b.close()
    print('FALHOU:', fails) if fails else print('OK')
    raise SystemExit(1 if fails else 0)

if __name__ == "__main__":
    asyncio.run(main())
