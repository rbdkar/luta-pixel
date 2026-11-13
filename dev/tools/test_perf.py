import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx = await b.new_context(viewport={'width': 1920, 'height': 1080}, device_scale_factor=2)
        pg = await ctx.new_page()
        await pg.goto(URL)
        await pg.wait_for_timeout(900)
        r = await pg.evaluate("""() => {
          const app = Game.current.app;
          app.menu.close();
          app.selection = {char: 'hood', mode: 'arcade', level: 'hard'};
          app.ladder = app.buildLadder(app.selection); app.stageIndex = 3; app.startStage(true);
          app.fight.p1.controller = new Game.CpuController('hard');
          const times = [];
          for (let i = 0; i < 900; i++) { const t0 = performance.now(); app.frame(1/60); times.push(performance.now() - t0); }
          times.sort((a,b)=>a-b);
          const avg = times.reduce((a,b)=>a+b,0)/times.length;
          return {avg: avg.toFixed(3), p50: times[450].toFixed(3), p95: times[855].toFixed(3), max: times[899].toFixed(3), canvas: [Game.current.renderer.canvas.width, Game.current.renderer.canvas.height], scale: Game.current.renderer.scale};
        }""")
        print('fight 4K-ish', r)
        r = await pg.evaluate("""() => {
          const app = Game.current.app;
          app.startTraining('hood');
          const times = [];
          for (let i = 0; i < 600; i++) { const t0 = performance.now(); app.frame(1/60); times.push(performance.now() - t0); }
          times.sort((a,b)=>a-b);
          return {avg: (times.reduce((a,b)=>a+b,0)/times.length).toFixed(3), p95: times[570].toFixed(3), max: times[599].toFixed(3)};
        }""")
        print('training', r)
        await b.close()
asyncio.run(main())
