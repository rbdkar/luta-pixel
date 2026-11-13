import os
import time
from playwright.sync_api import sync_playwright
JS = """() => { const s=Game.current.scene, p=s.player, m=s.map;
  let crates = 0; for (let i=0;i<m.cells.length;i++) if (m.cells[i] && m.cells[i].breakable) crates++;
  return {x:p.x, y:p.y, g:p.onGround, ov:p.overlapsSolid(m), crates}; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
    page.wait_for_function('window.Game && Game.current'); time.sleep(0.3)
    page.mouse.click(640, 360)
    c0 = page.evaluate(JS)['crates']
    # 1) ida só pulando (sem socar): caixas não podem prender o jogador
    page.keyboard.down('KeyD'); t0 = time.time(); last = 0; smp = []
    while time.time() - t0 < 26:
        now = time.time() - t0
        if now - last > 0.55:
            page.keyboard.down('Space'); time.sleep(0.3); page.keyboard.up('Space'); last = now
        smp.append(page.evaluate(JS)); time.sleep(0.04)
        if smp[-1]['x'] >= 1555.9: break
    page.keyboard.up('KeyD')
    print('ida pulando: x final', round(smp[-1]['x'], 1), 'em', round(time.time() - t0, 1), 's | sobrepôs sólido?', any(s['ov'] for s in smp))
    # 2) volta socando sem parar e pulando
    page.keyboard.down('KeyA'); t1 = time.time(); last = 0; lastp = 0; back = []
    while time.time() - t1 < 30:
        now = time.time() - t1
        if now - lastp > 0.25:
            page.keyboard.press('KeyJ'); lastp = now
        if now - last > 0.9:
            page.keyboard.down('Space'); time.sleep(0.3); page.keyboard.up('Space'); last = now
        back.append(page.evaluate(JS)); time.sleep(0.04)
        if back[-1]['x'] <= 32.1: break
    page.keyboard.up('KeyA')
    s = page.evaluate(JS)
    print('volta socando: x final', round(s['x'], 1), 'em', round(time.time() - t1, 1), 's | caixas', c0, '->', s['crates'], '| sobrepôs sólido?', any(v['ov'] for v in back))
    print('erros', errs)
    b.close()
