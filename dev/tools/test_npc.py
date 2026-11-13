import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
NPC = """() => { const s=Game.current.scene; const n=s.entities.filter(e=>e instanceof Game.Npc);
  return n.map(e=>({x:+e.x.toFixed(1), y:+e.y.toFixed(1), st:e.state, anim:e.anim.name, fr:e.anim.frame, hp:e.hp, face:e.facing, g:e.onGround, ov:e.overlapsSolid(s.map)})); }"""
PL = "(() => { const p=Game.current.scene.player; return {x:+p.x.toFixed(1), y:p.y, st:p.state, face:p.facing}; })()"
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
    page.wait_for_function('window.Game && Game.current'); time.sleep(0.3)
    page.mouse.click(640, 360)
    print('NPCs no início:', page.evaluate(NPC))
    page.screenshot(path=f'{OUT}/n01_start.png')
    # 1) IA solta por 5s, jogador parado longe: deve passear entre o degrau e o platô (x ~176..306)
    xs, sts = [], set()
    for _ in range(50):
        n = page.evaluate(NPC)[0]; xs.append(n['x']); sts.add(n['st']); time.sleep(0.1)
    print('passeio 5s: x min/max', min(xs), max(xs), 'estados', sts, '| dentro da área?', 176 <= min(xs) and max(xs) <= 306)
    # 2) jogador chega perto: susto e fuga
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; n.alertCooldown=0; n.enter('idle', 5); p.x = n.x - 70; p.y = n.y + n.h - p.h; })()")
    time.sleep(0.2)
    page.keyboard.down('KeyD'); seq = []
    for _ in range(14):
        n = page.evaluate(NPC)[0]; seq.append(n['st']); time.sleep(0.06)
    page.keyboard.up('KeyD')
    page.screenshot(path=f'{OUT}/n02_alert.png')
    compact = [s for i, s in enumerate(seq) if i == 0 or s != seq[i - 1]]
    print('aproximação: estados', compact)
    time.sleep(2.5)
    # 3) socos: fixa o NPC parado (sem susto) e coloca o jogador colado nele
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; n.alertCooldown=999; n.enter('idle', 99); n.vx=0; n.hp=n.cfg.maxHp; n.sinceHit=99; p.facing=1; p.x = n.x - p.w - 2; p.y = n.y + n.h - p.h; p.vx=0; })()")
    time.sleep(0.3)
    print('antes dos socos:', page.evaluate(NPC)[0], page.evaluate(PL))
    page.keyboard.press('KeyJ'); time.sleep(0.13)
    n = page.evaluate(NPC)[0]; print('jab →', n['st'], n['anim'], 'hp', n['hp'], 'virado p/', n['face'])
    page.screenshot(path=f'{OUT}/n03_jab.png')
    page.keyboard.press('KeyJ'); time.sleep(0.15)
    n = page.evaluate(NPC)[0]; print('direto →', n['st'], n['anim'], 'hp', n['hp'], 'x', n['x'])
    page.screenshot(path=f'{OUT}/n04_cross.png')
    # aproxima de novo (o empurrão afastou) e dá o 3º soco
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; p.x = n.x - p.w - 2; })()")
    page.keyboard.press('KeyJ'); time.sleep(0.25)
    n = page.evaluate(NPC)[0]; print('3º soco →', n['st'], n['anim'], 'hp', n['hp'], 'no chão?', n['g'])
    page.screenshot(path=f'{OUT}/n05_fly.png')
    tl = []
    t0 = time.time()
    while time.time() - t0 < 3.2:
        n = page.evaluate(NPC)[0]; tl.append((round(time.time() - t0, 2), n['st'], n['anim'], n['hp']))
        if n['anim'] == 'lie' and not any(a == 'lie' for _, _, a, _ in tl[:-1]):
            page.screenshot(path=f'{OUT}/n06_lie.png')
            hp_before = n['hp']
            # soco com ele no chão não deve valer
            page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; p.facing = n.x > p.x ? 1 : -1; p.x = n.x + (p.facing>0 ? -p.w-2 : n.w+2); })()")
            page.keyboard.press('KeyJ'); time.sleep(0.15)
            print('soco no chão: hp', hp_before, '->', page.evaluate(NPC)[0]['hp'], '(deve ficar igual)')
        if n['anim'] == 'getup' and not any(a == 'getup' for _, _, a, _ in tl[:-1]):
            time.sleep(0.25); page.screenshot(path=f'{OUT}/n07_getup.png')
        time.sleep(0.05)
    compact = []
    for t, st, an, hp in tl:
        if not compact or compact[-1][1:3] != (st, an): compact.append((t, st, an, hp))
    print('linha do tempo do nocaute:', compact)
    print('sobreposição com sólidos?', any(n['ov'] for n in page.evaluate(NPC)))
    print('erros', errs)
    b.close()
