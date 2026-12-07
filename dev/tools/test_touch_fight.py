import os
import asyncio
from playwright.async_api import async_playwright
URL = os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')
OUT = '/home/claude/work/shots/'

STICK = """
([dx, dy, hold]) => new Promise((res) => {
  const el = document.getElementById('stick');
  const box = el.getBoundingClientRect();
  const x0 = box.left + box.width * 0.45, y0 = box.top + box.height * 0.6;
  const opts = (x, y) => ({pointerId: 7, pointerType: 'touch', clientX: x, clientY: y, bubbles: true, cancelable: true, isPrimary: true});
  el.dispatchEvent(new PointerEvent('pointerdown', opts(x0, y0)));
  el.dispatchEvent(new PointerEvent('pointermove', opts(x0 + dx, y0 + dy)));
  const held = Object.assign({}, Game.current.input.held);
  setTimeout(() => {
    el.dispatchEvent(new PointerEvent('pointerup', opts(x0 + dx, y0 + dy)));
    res({held, after: Object.assign({}, Game.current.input.held)});
  }, hold);
})
"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        for (w, h, tag) in [(844, 390, 'land'), (390, 844, 'port')]:
            ctx = await b.new_context(viewport={'width': w, 'height': h}, device_scale_factor=3, is_mobile=True, has_touch=True)
            pg = await ctx.new_page()
            errors = []
            pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
            await pg.goto(URL)
            await pg.wait_for_timeout(900)
            await pg.screenshot(path=OUT + f'touch_menu_{tag}.png')
            if tag == 'port':
                # em pé o jogo não roda: só o aviso de girar (e, numa luta, ela pausa)
                r = await pg.evaluate("() => ({ aviso: !document.getElementById('rotate').hidden, area: getComputedStyle(document.getElementById('app')).visibility })")
                print(tag, 'aviso de girar', r)
                if not (r['aviso'] and r['area'] == 'hidden'): errors.append('em pé sem o aviso de girar')
                await pg.evaluate("""() => { const a = Game.current.app; a.title.close(); a.scenery.setActive(false); a.begin({ mode: 'cpu', char: 'madara', p2: 'sombra', stage: 'dojo', level: 'normal' }); if (a.screen === 'vs') a.vs.finish(); for (let i = 0; i < 60; i++) a.frame(1/60); }""")
                paused = await pg.evaluate("() => Game.current.app.paused")
                print(tag, 'luta pausada', paused)
                if not paused: errors.append('em pé a luta não pausou')
                print('errors', errors)
                await ctx.close()
                if errors: raise SystemExit(1)
                continue
            await pg.tap('#title .kz-btn[aria-label="TORNEIO"]')   # menu principal → seleção do arcade
            await pg.wait_for_timeout(300)
            await pg.tap('#start-btn')
            await pg.wait_for_timeout(500)
            await pg.wait_for_function("() => !Game.current.app.transit")
            await pg.tap('#vs')
            await pg.wait_for_timeout(2300)
            info = await pg.evaluate("() => [Game.current.app.screen, document.body.classList.contains('touch-mode'), document.getElementById('touch').hidden, Game.current.renderer.view]")
            print(tag, 'fight', info)
            await pg.screenshot(path=OUT + f'touch_fight_{tag}.png')
            px = await pg.evaluate("""() => { const t = document.getElementById('touch'); const q = (s) => t.querySelector(s);
              const cs = getComputedStyle(q('.tbtn-punch')); const tpx = parseFloat(getComputedStyle(t).getPropertyValue('--tpx'));
              return { tpx, inteiro: Number.isInteger(tpx), largura: q('.tbtn-punch').getBoundingClientRect().width,
                img: cs.backgroundImage.includes('toque/btn_soco.png'), especial: t.dataset.special,
                super: q('.tbtn-super').hidden, dominio: q('.tbtn-domain').hidden, esp: !q('.tbtn-special').hidden }; }""")
            print(tag, 'botões pixel art', px)
            if not (px['inteiro'] and px['img'] and px['largura'] == 48 * px['tpx'] and px['especial'] == 'cuia'
                    and px['super'] and px['dominio'] and px['esp']):
                errors.append('botões de toque: ' + str(px))
            r = await pg.evaluate(STICK, [60, 0, 300])
            print(tag, 'stick right', {k: v for k, v in r['held'].items() if v}, '-> after', {k: v for k, v in r['after'].items() if v})
            r = await pg.evaluate(STICK, [0, -60, 100])
            print(tag, 'stick up', {k: v for k, v in r['held'].items() if v})
            r = await pg.evaluate(STICK, [-45, 45, 100])
            print(tag, 'stick down-left', {k: v for k, v in r['held'].items() if v})
            await pg.evaluate("() => { window.__sw = 0; Game.events.on('swing', () => window.__sw++); }")
            await pg.tap('.tbtn-punch')
            await pg.wait_for_timeout(300)
            print(tag, 'punch swings', await pg.evaluate("() => window.__sw"))
            await pg.tap('#pause-btn')
            await pg.wait_for_timeout(300)
            await pg.screenshot(path=OUT + f'touch_pause_{tag}.png')
            print(tag, 'paused', await pg.evaluate("() => [Game.current.app.paused, document.getElementById('touch').hidden]"))
            await pg.tap('[data-act=resume]')
            await pg.wait_for_timeout(200)
            print(tag, 'resumed', await pg.evaluate("() => [Game.current.app.paused, document.getElementById('touch').hidden]"))
            print('errors', errors)
            await ctx.close()
        await b.close()
asyncio.run(main())
