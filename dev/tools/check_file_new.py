"""Aberto do disco (file://, cópia em /tmp/luta-pixel): CPU contra CPU em três cenários diferentes, com
os dois lutadores do jogo, até o resultado, sem erros."""
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errs = []
        pg.on('pageerror', lambda e: errs.append(str(e)))
        await pg.goto('file:///tmp/luta-pixel/index.html')
        await pg.wait_for_timeout(1200)
        out = []
        for c1, c2, st in (('madara', 'sombra', 'bambuzal'), ('sombra', 'madara', 'observatorio'), ('madara', 'madara', 'deserto')):
            r = await pg.evaluate("""(a) => { const app = Game.current.app; app.menu.close();
              app.selection = {char: a[0], mode: 'arcade', level: 'normal'};
              app.ladder = [{p2: a[1], level: 'hard', stage: a[2]}]; app.stageIndex = 0; app.startStage(true);
              const f = app.fight; f.p1.controller = new Game.CpuController('hard');
              for (let i = 0; i < 60 * 40 && app.screen !== 'result'; i++) app.frame(1/60);
              return [a.join('/'), f.p1.hp, f.p2.hp, f.round, app.screen]; }""", [c1, c2, st])
            out.append(r)
        print(out, errs)
        await b.close()
        bad = errs or any(r[1] == 100 and r[2] == 100 and r[3] == 1 for r in out)  # vida cheia só é problema se ninguém fechou o 1º round
        raise SystemExit(1 if bad else 0)
asyncio.run(main())
