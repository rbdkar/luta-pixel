import json, sys, time
from playwright.sync_api import sync_playwright

URL = sys.argv[1] if len(sys.argv) > 1 else 'file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html'
OUT = '/home/claude/work/shots'
import os; os.makedirs(OUT, exist_ok=True)

def state(page):
    return page.evaluate("""() => {
      const s = Game.current.scene, p = s.player, r = Game.current.renderer;
      return {x: +p.x.toFixed(2), y: +p.y.toFixed(2), vx: +p.vx.toFixed(1), vy: +p.vy.toFixed(1),
              onGround: p.onGround, state: p.state, frame: p.anim.frame, facing: p.facing,
              cam: [+s.camera.x.toFixed(1), +s.camera.y.toFixed(1)], scale: r.scale,
              view: [+r.view.w.toFixed(1), +r.view.h.toFixed(1)], canvas: [r.canvas.width, r.canvas.height]};
    }""")

def sample(page, seconds, every=0.03):
    out = []
    t0 = time.time()
    while time.time() - t0 < seconds:
        out.append(state(page)); time.sleep(every)
    return out

with sync_playwright() as p:
    browser = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True,
                                args=['--allow-file-access-from-files'])
    page = browser.new_page(viewport={'width': 1280, 'height': 720})
    logs = []
    page.on('console', lambda m: logs.append(f'{m.type}: {m.text}'))
    page.on('pageerror', lambda e: logs.append(f'PAGEERROR: {e}'))
    page.goto(URL)
    page.wait_for_function('window.Game && Game.current && Game.current.scene', timeout=10000)
    time.sleep(0.6)
    s0 = state(page); print('inicio', s0)
    print('focus hint hidden?', page.evaluate("document.getElementById('focus-hint').hidden"), 'hasFocus', page.evaluate('document.hasFocus()'))
    page.screenshot(path=f'{OUT}/01_start.png')
    page.mouse.click(640, 360)

    # andar para a direita com D
    page.keyboard.down('KeyD'); smp = sample(page, 0.9); page.screenshot(path=f'{OUT}/02_walk_right.png'); page.keyboard.up('KeyD')
    frames = sorted(set(s['frame'] for s in smp)); states = sorted(set(s['state'] for s in smp))
    print('andando D: x', smp[0]['x'], '->', smp[-1]['x'], 'vx max', max(s['vx'] for s in smp), 'estados', states, 'quadros', frames, 'facing', smp[-1]['facing'])
    time.sleep(0.6); s = state(page); print('parado apos soltar:', s['state'], 'x', s['x'], 'frame', s['frame'])

    # pulo completo (segurando)
    y0 = state(page)['y']
    page.keyboard.down('Space'); smp = sample(page, 0.25, 0.01); page.screenshot(path=f'{OUT}/03_jump.png'); smp += sample(page, 0.5, 0.01); page.keyboard.up('Space')
    ys = [s['y'] for s in smp]; print('pulo segurando: altura', round(y0 - min(ys), 1), 'px; estados', sorted(set(s['state'] for s in smp)), 'volta ao chao', smp[-1]['onGround'], 'y final', smp[-1]['y'])
    time.sleep(0.4)
    # pulo curto (toque)
    y0 = state(page)['y']
    page.keyboard.press('Space'); smp = sample(page, 0.6, 0.01)
    ys = [s['y'] for s in smp]; print('pulo curto: altura', round(y0 - min(ys), 1), 'px')
    time.sleep(0.3)

    # esquerda com seta e com A
    page.keyboard.down('ArrowLeft'); smp = sample(page, 0.5); page.keyboard.up('ArrowLeft')
    print('seta esq: x', smp[0]['x'], '->', smp[-1]['x'], 'facing', smp[-1]['facing'])
    page.screenshot(path=f'{OUT}/04_left.png')
    page.keyboard.down('KeyA'); smp = sample(page, 0.4); page.keyboard.up('KeyA')
    print('A: x', smp[0]['x'], '->', smp[-1]['x'], 'facing', smp[-1]['facing'])
    page.keyboard.down('ArrowRight'); smp = sample(page, 0.3); page.keyboard.up('ArrowRight')
    print('seta dir: x', smp[0]['x'], '->', smp[-1]['x'], 'facing', smp[-1]['facing'])
    time.sleep(0.5)

    # parede: degrau nas colunas 8-10 (topo na linha 13). Andar sem pular deve parar em x = 8*16-12 = 116
    page.keyboard.down('KeyD'); time.sleep(1.6); s = state(page); page.keyboard.up('KeyD')
    print('contra o degrau: x', s['x'], 'y', s['y'], 'state', s['state'], '(esperado x=116, y=198)')
    # subir no degrau
    page.keyboard.down('KeyD'); page.keyboard.down('Space'); time.sleep(0.35); page.keyboard.up('Space'); time.sleep(0.25); page.keyboard.up('KeyD'); time.sleep(0.5)
    s = state(page); print('em cima do degrau? y', s['y'], 'onGround', s['onGround'], 'x', s['x'], '(esperado y=182)')
    page.screenshot(path=f'{OUT}/05_step.png')
    # andar muito para a direita: plataforma/platô e câmera
    page.keyboard.down('KeyD'); smp = sample(page, 2.5, 0.05); page.keyboard.up('KeyD')
    print('andando longo: x', smp[-1]['x'], 'cam', smp[-1]['cam'], 'y', smp[-1]['y'])
    time.sleep(0.4)
    page.screenshot(path=f'{OUT}/06_further.png')
    # ficar parado 2s: idle alterna quadros 0 e 16 e não atravessa o chão
    smp = sample(page, 2.0, 0.05)
    print('idle: quadros', sorted(set(s['frame'] for s in smp)), 'y min/max', min(s['y'] for s in smp), max(s['y'] for s in smp), 'onGround sempre', all(s['onGround'] for s in smp))

    # redimensionar para janela não 16:9
    page.set_viewport_size({'width': 1000, 'height': 800}); time.sleep(0.3)
    box = page.evaluate("(() => { const r = document.getElementById('stage').getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; })()")
    print('janela 1000x800 -> palco', [round(v, 1) for v in box], 'aspecto', round(box[2] / box[3], 4), state(page)['scale'], state(page)['view'])
    page.screenshot(path=f'{OUT}/07_letterbox.png')
    page.set_viewport_size({'width': 1920, 'height': 1080}); time.sleep(0.3)
    print('1920x1080 ->', state(page)['scale'], state(page)['view'], state(page)['canvas'])
    page.screenshot(path=f'{OUT}/08_1080p.png')
    print('LOGS:', logs)
    browser.close()
