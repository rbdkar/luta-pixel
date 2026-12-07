import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
JS = """
(kind) => {
  const app = Game.current.app;
  app.menu.close();
  app.selection = {char: 'madara', mode: 'arcade', level: 'normal'};
  app.ladder = [{p2: 'sombra', level: 'normal', stage: 'bambuzal'}];
  app.stageIndex = 0;
  app.startStage(true);
  const f = app.fight;
  const idle = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
  f.p2.controller = idle;
  for (let i = 0; i < 120 && f.state !== 'fight'; i++) app.frame(1/60);
  f.p1.placeAt(180, app.scene.floorY); f.p2.placeAt(250, app.scene.floorY);
  for (let i = 0; i < 30; i++) app.frame(1/60);   // histórico para o rebobinar
  f.p1.learnCopy(kind, app.scene);
  const hp0 = f.p2.hp;
  const ok = f.p1.trySpecial(app.scene, true);
  const seen = new Set();
  for (let i = 0; i < 150; i++) {
    app.frame(1/60);
    for (const e of app.scene.entities) seen.add(e.constructor.name + (e.kind && typeof e.kind === 'string' ? ':' + e.kind : e.kindName ? ':' + e.kindName : ''));
  }
  return { kind, ok, dmg: hp0 - f.p2.hp, p2: f.p2.state, p1: f.p1.state, armor: f.p1.armor ? Math.round(f.p1.armor.hp) : null, ents: [...seen].filter((n) => n !== 'Fighter') };
}
"""
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 960, 'height': 540})
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        kinds = ['energyBall', 'dash', 'book', 'rise', 'iceSpike', 'torch', 'teleport', 'bolt', 'gate', 'kunai', 'bubble', 'rewind', 'blackhole', 'antigrav', 'thread', 'tangle', 'bomb', 'timebomb', 'root', 'armor', 'pawn', 'knight', 'webBlade', 'webFists']
        for k in kinds:
            print(await pg.evaluate(JS, k))
        print('errors', errors)
        await b.close()
asyncio.run(main())
