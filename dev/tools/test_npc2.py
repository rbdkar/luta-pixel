import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
NPC = """() => { const s=Game.current.scene; return s.entities.filter(e=>e instanceof Game.Npc).map(e=>({x:+e.x.toFixed(1), y:+e.y.toFixed(1), st:e.state, anim:e.anim.name, fr:e.anim.frame, hp:e.hp, face:e.facing, g:e.onGround, ov:e.overlapsSolid(s.map)})); }"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
    page.wait_for_function('window.Game && Game.current'); time.sleep(0.3)
    page.mouse.click(640, 360)
    # susto + fuga: jogador entra pela direita, onde há espaço livre
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; n.x = 230; n.alertCooldown=0; n.enter('idle', 9); p.x = 300; p.y = n.y + n.h - p.h; p.facing=-1; })()")
    time.sleep(0.15)
    page.keyboard.down('KeyA'); seq = []
    for _ in range(40):
        n = page.evaluate(NPC)[0]; seq.append((n['st'], n['face'], n['x'])); time.sleep(0.04)
        if len(seq) == 12: page.screenshot(path=f'{OUT}/n08_alert.png')
    page.keyboard.up('KeyA')
    comp = [seq[0]]
    for s_ in seq[1:]:
        if s_[0] != comp[-1][0]: comp.append(s_)
    print('susto/fuga:', [(st, f) for st, f, _ in comp], '| x do NPC', seq[0][2], '->', seq[-1][2])
    # nocaute com voo mais alto: mede altura e distância
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; n.x = 240; n.alertCooldown=999; n.enter('idle', 99); n.hp=1; n.sinceHit=0; p.facing=1; p.x = n.x - p.w - 2; p.y = n.y + n.h - p.h; p.vx=0; })()")
    time.sleep(0.2)
    y0 = page.evaluate(NPC)[0]['y']; x0 = page.evaluate(NPC)[0]['x']
    page.keyboard.press('KeyJ'); ys = []; anims = []
    for i in range(40):
        n = page.evaluate(NPC)[0]; ys.append(n['y']); anims.append(n['anim'] + str(n['fr']))
        if i == 7: page.screenshot(path=f'{OUT}/n09_fly.png')
        time.sleep(0.02)
    n = page.evaluate(NPC)[0]
    seen = []
    for a in anims:
        if not seen or seen[-1] != a: seen.append(a)
    print('voo: altura', round(y0 - min(ys), 1), 'px; distância', round(n['x'] - x0, 1), 'px; quadros', seen[:14])
    # segundo NPC: passeia sem atravessar caixas/morro
    xs = []
    for _ in range(40):
        xs.append(page.evaluate(NPC)[1]['x']); time.sleep(0.1)
    print('NPC 2: x min/max', min(xs), max(xs), '(área livre ~1008..1282)')
    print('erros', errs)
    b.close()
