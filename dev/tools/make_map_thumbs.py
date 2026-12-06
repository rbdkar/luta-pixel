"""Miniaturas dos mapas para a tela de seleção (assets/ui/mapas/<mapa>.png): cada arena desenhada
pelo próprio jogo, sem lutadores e sem HUD, na resolução nativa (pixels do jogo).

  python3 dev/tools/make_map_thumbs.py     (com o servidor local na porta 8765)
"""
import asyncio
import io
import os
from PIL import Image
from playwright.async_api import async_playwright
from test_mechanics import URL

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, 'assets', 'ui', 'mapas')


async def main():
    os.makedirs(OUT, exist_ok=True)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1138, 'height': 640})
        await pg.goto(URL); await pg.wait_for_timeout(900)
        keys = await pg.evaluate("() => Game.stageOrder")
        for key in keys:
            await pg.evaluate("""(key) => { const app = Game.current.app; app.menu.close();
              app.selection = { char: 'hood', mode: 'arcade', level: 'normal' };
              app.ladder = [{ p2: 'glasses', level: 'normal', stage: key }]; app.stageIndex = 0; app.startStage(true);
              for (let i = 0; i < 200; i++) app.frame(1 / 60);
              const f = app.fight; f.p1.hidden = true; f.p2.hidden = true;
              for (const id of ['hud', 'announce', 'touch', 'pause-btn', 'hint']) { const el = document.getElementById(id); if (el) el.style.visibility = 'hidden'; }
              document.querySelectorAll('.hits,.cutin').forEach((e) => e.style.visibility = 'hidden');
              app.frame(1 / 60); }""", key)
            await pg.wait_for_timeout(200)
            box = await pg.evaluate("() => { const r = document.getElementById('screen').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
            png = await pg.screenshot(clip={'x': box[0], 'y': box[1], 'width': box[2], 'height': box[3]})
            im = Image.open(io.BytesIO(png)).convert('RGB')
            k = round(im.height / 160)
            im = im.resize((im.width // k, im.height // k), Image.NEAREST)
            im.save(os.path.join(OUT, key + '.png'), optimize=True)
            print(key, im.size)
        await b.close()

asyncio.run(main())
