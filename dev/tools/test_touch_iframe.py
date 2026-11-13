import os
import time
from playwright.sync_api import sync_playwright
OUT = '/home/claude/work/shots'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    # 1) celular em paisagem com toque
    ctx = b.new_context(viewport={'width': 844, 'height': 390}, device_scale_factor=3, is_mobile=True, has_touch=True)
    page = ctx.new_page(); logs = []
    page.on('pageerror', lambda e: logs.append(str(e)))
    page.goto(os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html'))
    page.wait_for_function('window.Game && Game.current'); time.sleep(0.4)
    vis = page.evaluate("[document.getElementById('touch').hidden, document.getElementById('hint').hidden, document.getElementById('focus-hint').hidden]")
    print('mobile: touch hidden?', vis[0], 'hint hidden?', vis[1], 'focus hidden?', vis[2])
    st = lambda: page.evaluate("(() => { const p=Game.current.scene.player; return [Math.round(p.x*10)/10, Math.round(p.y*10)/10, p.state, p.facing, Game.current.renderer.scale, Game.current.renderer.view.h]; })()")
    print('inicio', st())
    # segurar botão direita via eventos de ponteiro de toque
    box = page.locator('#pad-right').bounding_box()
    cdp = ctx.new_cdp_session(page)
    def touch(type_, pts):
        cdp.send('Input.dispatchTouchEvent', {'type': type_, 'touchPoints': pts})
    rx, ry = box['x'] + box['width'] / 2, box['y'] + box['height'] / 2
    touch('touchStart', [{'x': rx, 'y': ry, 'id': 1}]); time.sleep(0.5)
    print('segurando direita', st(), 'classe', page.evaluate("document.getElementById('pad-right').className"))
    jb = page.locator('#pad-jump').bounding_box(); jx, jy = jb['x'] + jb['width'] / 2, jb['y'] + jb['height'] / 2
    touch('touchStart', [{'x': rx, 'y': ry, 'id': 1}, {'x': jx, 'y': jy, 'id': 2}]); time.sleep(0.15)
    print('direita + pulo', st())
    page.screenshot(path=f'{OUT}/09_mobile.png')
    touch('touchEnd', []); time.sleep(0.6)
    print('soltou', st())
    print('erros', logs)
    ctx.close()
    # 2) retrato
    ctx = b.new_context(viewport={'width': 390, 'height': 844}, device_scale_factor=3, is_mobile=True, has_touch=True)
    page = ctx.new_page(); page.goto(os.environ.get('LUTA_URL', 'http://127.0.0.1:8765/index.html')); page.wait_for_function('window.Game && Game.current'); time.sleep(0.3)
    page.screenshot(path=f'{OUT}/10_portrait.png'); ctx.close()
    # 3) dentro de iframe (como no visualizador)
    page = b.new_page(viewport={'width': 900, 'height': 520})
    page.goto('http://127.0.0.1:8766/host.html'); time.sleep(1.0)
    page.click('#other')  # foco fora do jogo
    time.sleep(0.2)
    frame = page.frame_locator('#f')
    fr = page.frames[1]
    print('iframe: focus hint visivel?', not fr.evaluate("document.getElementById('focus-hint').hidden"))
    page.screenshot(path=f'{OUT}/11_iframe_unfocused.png')
    x0 = fr.evaluate('Game.current.scene.player.x')
    page.keyboard.down('KeyD'); time.sleep(0.3); page.keyboard.up('KeyD')
    print('tecla sem foco moveu?', fr.evaluate('Game.current.scene.player.x') != x0)
    page.mouse.click(400, 300); time.sleep(0.2)
    print('apos clique: focus hint visivel?', not fr.evaluate("document.getElementById('focus-hint').hidden"))
    x0 = fr.evaluate('Game.current.scene.player.x')
    page.keyboard.down('KeyD'); time.sleep(0.3); page.keyboard.up('KeyD')
    print('tecla com foco moveu?', fr.evaluate('Game.current.scene.player.x') != x0)
    b.close()
