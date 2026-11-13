import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
P = """(() => { const s=Game.current.scene, p=s.player; return {char:p.charKey, st:p.state, fr:p.anim.frame, x:+p.x.toFixed(1), y:p.y, g:p.onGround, atk:p.attack?p.attack.kind:null, chg:!!p.charging, face:p.facing}; })()"""
N = """(() => { const s=Game.current.scene; return s.entities.filter(e=>e instanceof Game.Npc).map(n=>({x:+n.x.toFixed(1), st:n.state, hp:n.hp, anim:n.anim.name})); })()"""
B = """(() => Game.current.scene.entities.filter(e=>e instanceof Game.EnergyBall).map(b=>({x:+b.x.toFixed(1), big:b.big})))()"""
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True, args=['--autoplay-policy=no-user-gesture-required'])
    page = b.new_page(viewport={'width': 1280, 'height': 720})
    errs = []
    page.on('pageerror', lambda e: errs.append(str(e)))
    page.on('console', lambda m: errs.append(m.text) if m.type == 'error' and 'Failed to load resource' not in m.text else None)
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
    page.wait_for_function('window.Game && Game.current'); time.sleep(0.12)
    print('início:', page.evaluate(P)); page.screenshot(path=f'{OUT}/h01_intro.png')
    time.sleep(0.6); print('depois da aura:', page.evaluate(P)['st'])
    page.mouse.click(640, 360)
    print('áudio ativo?', page.evaluate("!!(Game.Sound.ctx)"), page.evaluate("Game.Sound.ctx && Game.Sound.ctx.state"))
    # andar
    page.keyboard.down('KeyD'); fr = set()
    for _ in range(12): fr.add(page.evaluate(P)['fr']); time.sleep(0.05)
    page.screenshot(path=f'{OUT}/h02_walk.png'); page.keyboard.up('KeyD'); time.sleep(0.4)
    print('andar: quadros', sorted(fr), 'estado depois', page.evaluate(P)['st'])
    # combo de 3 encostado no NPC 1
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; n.alertCooldown=999; n.enter('idle',99); n.vx=0; p.facing=1; p.x=n.x-p.w-3; p.y=n.y+n.h-p.h; p.vx=0; })()")
    time.sleep(0.2)
    seq = []
    for i in range(3):
        page.keyboard.press('KeyJ'); time.sleep(0.13); seq.append((page.evaluate(P)['atk'], page.evaluate(N)[0]['st'], page.evaluate(N)[0]['hp']))
        if i == 2: page.screenshot(path=f'{OUT}/h03_kick.png')
        page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; if (n.state==='hurt') { p.x=n.x-p.w-3; } })()")
    print('combo:', seq, '| combo HUD:', page.evaluate("[!document.getElementById('combo').hidden, document.getElementById('combo-count').textContent]"),
          '| anúncio:', page.evaluate("document.getElementById('announce').textContent"))
    time.sleep(0.15); page.screenshot(path=f'{OUT}/h04_after_kick.png')
    time.sleep(2.6)
    # bola pequena contra a caixa (col 6): coloca o jogador à esquerda olhando p/ direita
    page.evaluate("(() => { const p=Game.current.scene.player; p.x=40; p.y=198; p.facing=1; p.vx=0; })()"); time.sleep(0.2)
    hp6 = "(() => { const m=Game.current.scene.map; return m.hp[13*m.width+6]; })()"
    print('caixa antes', page.evaluate(hp6))
    page.keyboard.press('KeyK'); time.sleep(0.05); print('bolas no ar:', page.evaluate(B))
    page.screenshot(path=f'{OUT}/h05_ball.png'); time.sleep(0.5)
    print('caixa após bola pequena', page.evaluate(hp6), '| bolas', page.evaluate(B))
    time.sleep(0.4)
    # bola grande: segura K 0.6s
    page.keyboard.down('KeyK'); time.sleep(0.3); print('carregando:', page.evaluate(P)['st']); time.sleep(0.3)
    print('carga cheia:', page.evaluate(P)['st']); page.screenshot(path=f'{OUT}/h06_charged.png')
    page.keyboard.up('KeyK'); time.sleep(0.05); print('bola grande:', page.evaluate(B)); page.screenshot(path=f'{OUT}/h07_bigball.png')
    time.sleep(0.5); print('caixa após bola grande', page.evaluate(hp6))
    # chute aéreo
    page.keyboard.down('Space'); time.sleep(0.12); page.keyboard.press('KeyJ'); time.sleep(0.05); a = page.evaluate(P); page.keyboard.up('Space')
    print('no ar + J:', a['atk'], 'no chão?', a['g']); page.screenshot(path=f'{OUT}/h08_airkick.png'); time.sleep(0.8)
    # troca com Q
    page.keyboard.press('KeyQ'); time.sleep(0.1)
    print('após Q:', page.evaluate(P)['char'], '| selo:', page.evaluate("document.getElementById('badge-name').textContent"), '| dica:', page.evaluate("document.getElementById('toast').textContent"))
    page.screenshot(path=f'{OUT}/h09_switch_kid.png')
    # investida do garoto contra o NPC
    time.sleep(0.5)
    page.evaluate("(() => { const s=Game.current.scene, n=s.entities[0], p=s.player; n.alertCooldown=999; n.enter('idle',99); n.hp=3; n.sinceHit=99; n.vx=0; p.facing=1; p.x=n.x-40; p.y=n.y+n.h-p.h; p.vx=0; })()")
    time.sleep(0.2); x0 = page.evaluate(P)['x']
    page.keyboard.press('KeyK'); time.sleep(0.22); d = page.evaluate(P); n = page.evaluate(N)[0]
    print('investida: andou', round(d['x'] - x0, 1), 'px | NPC', n['st'], n['anim'])
    time.sleep(0.6)
    # troca clicando no selo
    page.click('#badge'); time.sleep(0.1); print('clique no selo →', page.evaluate(P)['char'], page.evaluate(P)['atk'])
    # mudo
    page.keyboard.press('KeyM'); time.sleep(0.05); print('M →', page.evaluate("Game.Sound.muted"), page.evaluate("document.getElementById('toast').textContent"))
    page.keyboard.press('KeyM')
    print('erros', errs)
    b.close()
