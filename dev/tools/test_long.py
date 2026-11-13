import os
import time, random
from playwright.sync_api import sync_playwright
JS = """() => { const s=Game.current.scene, p=s.player, m=s.map;
  let crates=0; for (let i=0;i<m.cells.length;i++) if (m.cells[i] && m.cells[i].breakable) crates++;
  return {x:p.x, y:p.y, ov:p.overlapsSolid(m), char:p.charKey, crates, ents:s.entities.length,
          npcOv: s.entities.filter(e=>e instanceof Game.Npc).some(n=>n.overlapsSolid(m))}; }"""
random.seed(4)
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html'); page.wait_for_function('window.Game && Game.current'); time.sleep(0.6)
    page.mouse.click(640, 360)
    s0 = page.evaluate(JS)
    page.keyboard.down('KeyD')
    smp = []; t0 = time.time(); last = {'j': 0, 'k': 0, 'jump': 0, 'q': 0}
    while time.time() - t0 < 30:
        now = time.time() - t0
        if now - last['jump'] > 0.6:
            page.keyboard.down('Space'); time.sleep(0.28); page.keyboard.up('Space'); last['jump'] = now
        if now - last['j'] > 0.35:
            page.keyboard.press('KeyJ'); last['j'] = now
        if now - last['k'] > 1.7:
            page.keyboard.down('KeyK'); time.sleep(random.choice([0.05, 0.6])); page.keyboard.up('KeyK'); last['k'] = now
        if now - last['q'] > 7:
            page.keyboard.press('KeyQ'); last['q'] = now
        smp.append(page.evaluate(JS)); time.sleep(0.03)
        if smp[-1]['x'] >= 1555.9: break
    page.keyboard.up('KeyD')
    e = page.evaluate(JS)
    print('percurso: x', round(s0['x']), '->', round(e['x']), 'em', round(time.time() - t0, 1), 's | caixas', s0['crates'], '->', e['crates'],
          '| personagens usados', sorted(set(s['char'] for s in smp)))
    print('jogador sobrepôs sólido?', any(s['ov'] for s in smp), '| NPC sobrepôs sólido?', any(s['npcOv'] for s in smp),
          '| entidades no fim', e['ents'], '(sem projéteis acumulados: esperado 3)')
    print('erros', errs)
    b.close()
