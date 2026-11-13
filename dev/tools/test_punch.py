import os
import time, io
from playwright.sync_api import sync_playwright
from PIL import Image
OUT = '/home/claude/work/shots'
ST = """() => { const s=Game.current.scene, p=s.player, m=s.map;
  const crate = (c, r) => { const t = m.typeAt(c, r); return t ? (t.breakable ? 'C' + m.hp[r*m.width+c] : '#') : '.'; };
  return {x:+p.x.toFixed(2), y:+p.y.toFixed(2), vx:+p.vx.toFixed(1), g:p.onGround, st:p.state, fr:p.anim.frame, face:p.facing,
          atk: p.attack ? p.attack.kind : null, c6: crate(6, 13), c28a: crate(28, 13), c28b: crate(28, 12),
          parts: s.effects.particles.length, freeze: +s.effects.freezeLeft.toFixed(3), ov: p.overlapsSolid(m)}; }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'ERR_TUNNEL' not in m.text and 'Failed to load resource' not in m.text else None)
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
    page.wait_for_function('window.Game && Game.current'); time.sleep(0.4)
    page.mouse.click(640, 360)
    st = lambda: page.evaluate(ST)
    s = st(); print('inicio', s)
    page.screenshot(path=f'{OUT}/p01_start.png')
    # 1. soco no ar livre (sem alvo): anima e volta ao idle
    page.keyboard.press('KeyJ'); seq = []
    for _ in range(14): seq.append((st()['st'], st()['fr'])); time.sleep(0.02)
    print('jab no vazio:', seq[:8], '... depois', st()['st'])
    time.sleep(0.5)
    # 2. andar até a caixa (col 6): deve parar encostado nela (x = 6*16-12 = 84)
    page.keyboard.down('KeyD'); time.sleep(0.6); page.keyboard.up('KeyD'); time.sleep(0.3)
    s = st(); print('encostado na caixa? x', s['x'], 'caixa', s['c6'])
    # 3. jab: racha a caixa
    page.keyboard.press('KeyJ'); time.sleep(0.12)
    page.screenshot(path=f'{OUT}/p02_jab_hit.png')
    time.sleep(0.25); s = st(); print('após 1 soco: caixa', s['c6'], 'particulas', s['parts'])
    # 4. segundo soco dentro da janela de combo = direto, quebra a caixa
    page.keyboard.press('KeyX'); time.sleep(0.11); s = st(); print('2º soco tipo', s['atk'], 'quadro', s['fr'])
    page.screenshot(path=f'{OUT}/p03_cross_break.png')
    time.sleep(0.4); s = st(); print('após 2 socos: caixa', s['c6'], '| x', s['x'])
    # 5. agora consegue passar pelo lugar da caixa
    page.keyboard.down('KeyD'); time.sleep(0.35); page.keyboard.up('KeyD'); time.sleep(0.2)
    s = st(); print('passou do lugar da caixa? x', s['x'], '> 96:', s['x'] > 96)
    # 6. combo rápido: apertar 3 vezes seguidas
    kinds = []
    for i in range(3):
        page.keyboard.press('KeyJ'); time.sleep(0.12); kinds.append(st()['atk'])
    time.sleep(0.5); print('combo de 3 apertos:', kinds, '-> estado final', st()['st'])
    # 7. socar andando para a esquerda: vira e não anda durante o soco no chão
    page.keyboard.down('ArrowLeft'); time.sleep(0.25)
    page.keyboard.press('KeyJ'); time.sleep(0.03); a = st(); time.sleep(0.12); bb = st()
    page.keyboard.up('ArrowLeft')
    print('soco andando p/ esquerda: facing', a['face'], 'vx durante', a['vx'], '->', bb['vx'], 'estado', bb['st'])
    page.screenshot(path=f'{OUT}/p04_punch_left.png')
    time.sleep(0.4)
    # 8. soco no ar
    page.keyboard.down('Space'); time.sleep(0.12); page.keyboard.press('KeyJ'); time.sleep(0.06); s = st(); page.keyboard.up('Space')
    print('soco no ar: estado', s['st'], 'no chão?', s['g'])
    time.sleep(0.8)
    # 9. pilha de 2 (col 28): soco no chão acerta a de baixo; pulo+soco acerta a de cima
    page.keyboard.down('KeyD')
    for _ in range(60):
        s = st()
        if s['x'] >= 28 * 16 - 12 - 0.5 or s['x'] > 300 and s['g'] and abs(s['vx']) < 1: break
        if s['g'] and 300 < s['x'] < 420 and False: pass
        time.sleep(0.05)
    page.keyboard.up('KeyD')
    print('perto da pilha: x', st()['x'], 'pilha', st()['c28a'], st()['c28b'])
    print('erros', errs)
    b.close()
