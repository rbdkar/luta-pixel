import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
P = """(() => { const s=Game.current.scene, p=s.player; return {char:p.charKey, st:p.state, atk:p.attack?p.attack.kind:null, x:+p.x.toFixed(1)}; })()"""
N = """(() => { const n=Game.current.scene.entities[0]; return {st:n.state, hp:n.hp, anim:n.anim.name, x:+n.x.toFixed(1)}; })()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html'); page.wait_for_function('window.Game && Game.current'); time.sleep(0.8)
    page.mouse.click(640, 360)
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; n.alertCooldown=999; n.enter('idle',99); n.vx=0; p.facing=1; p.x=n.x-p.w-3; p.y=n.y+n.h-p.h; p.vx=0; })()")
    time.sleep(0.2)
    # três apertos no ritmo de um jogador (a cada 0.15s), seguindo o NPC empurrado
    kinds = []
    t0 = time.time()
    for i in range(3):
        page.keyboard.press('KeyJ'); time.sleep(0.15)
        page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; if (n.state==='hurt') p.x=n.x-p.w-3; })()")
    for _ in range(12):
        a = page.evaluate(P)['atk']
        if a and (not kinds or kinds[-1] != a): kinds.append(a)
        if a == 'kick': page.screenshot(path=f'{OUT}/h03_kick.png')
        time.sleep(0.04)
    time.sleep(0.15)
    print('golpes do combo:', kinds, '| NPC:', page.evaluate(N), '| anúncio:', page.evaluate("document.getElementById('announce').hidden ? '-' : document.getElementById('announce').textContent"))
    page.screenshot(path=f'{OUT}/h04_after_kick.png')
    time.sleep(2.8)
    # bola pequena contra a caixa no chão
    page.evaluate("(() => { const p=Game.current.scene.player; p.x=40; p.y=198; p.facing=1; p.vx=0; })()"); time.sleep(0.25)
    hp6 = "(() => { const m=Game.current.scene.map; return m.hp[13*m.width+6]; })()"
    page.keyboard.press('KeyK'); time.sleep(0.04); page.screenshot(path=f'{OUT}/h05_ball.png'); time.sleep(0.4)
    print('caixa após bola pequena:', page.evaluate(hp6), '(2 → 1 esperado)')
    print('erros', errs)
    b.close()
