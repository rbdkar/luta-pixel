import os
import time
from playwright.sync_api import sync_playwright
from PIL import Image
import io
OUT = '/home/claude/work/shots'
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', headless=True)
    page = b.new_page(viewport={'width': 1920, 'height': 1080})
    page.goto('file://' + os.environ.get('LUTA_ROOT', os.environ.get('LUTA_ROOT', '/home/claude/game') + '') + '/index.html')
    page.wait_for_function('window.Game && Game.current')
    time.sleep(0.4)
    # leva o jogador um pouco à esquerda do início para ter espaço
    crops = []
    def grab(label):
        st = page.evaluate("(() => { const s=Game.current.scene,p=s.player,r=Game.current.renderer; return {px:(p.x - s.camera.x)*r.scale/(window.devicePixelRatio||1), py:(p.y - s.camera.y)*r.scale, frame:p.anim.frame, st:p.state, onGround:p.onGround}; })()")
        png = page.screenshot()
        im = Image.open(io.BytesIO(png))
        cx, cy = st['px'], st['py']
        box = (int(cx - 60), int(cy - 40), int(cx + 108), int(cy + 128))
        crops.append((im.crop(box), f"{label} f{st['frame']} {st['st']}"))
    grab('idle')
    page.keyboard.down('KeyD')
    for i in range(10):
        time.sleep(0.075); grab(f'w{i}')
    page.keyboard.up('KeyD'); time.sleep(0.5)
    page.keyboard.down('KeyA')
    for i in range(3):
        time.sleep(0.12); grab(f'L{i}')
    page.keyboard.up('KeyA'); time.sleep(0.4)
    page.keyboard.down('Space'); time.sleep(0.12); grab('jump'); time.sleep(0.3); grab('fall'); page.keyboard.up('Space')
    time.sleep(0.5); grab('land')
    b.close()
W = crops[0][0].width; H = crops[0][0].height
sheet = Image.new('RGB', (W * 8, (H + 18) * 2), (30, 30, 30))
from PIL import ImageDraw
d = ImageDraw.Draw(sheet)
for i, (c, lab) in enumerate(crops[:16]):
    x = (i % 8) * W; y = (i // 8) * (H + 18)
    sheet.paste(c, (x, y + 18)); d.text((x + 3, y + 3), lab, fill=(255, 255, 0))
sheet.save(f'{OUT}/walkcycle.png'); print(sheet.size, len(crops))
