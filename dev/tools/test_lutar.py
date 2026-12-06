"""KUROZ: submenu LUTAR (ARCADE, VERSUS CPU, VERSUS 2P).
Transição (duração, ida e volta, logo/moldura/barra parados, fundo sem reiniciar, quadros por segundo),
bloqueio de confirmações duplicadas, teclado/mouse, os 5 temas com os sprites certos, os três modos do
menu até a luta (e o resultado do Versus CPU), a volta da seleção para o submenu, Equipes e Fase livre
ainda acessíveis, movimento reduzido e erros no console. Sai com 1 se algo falhar."""
import asyncio, sys
from playwright.async_api import async_playwright
from test_mechanics import URL

THEMES = ['vermelho', 'verde', 'roxo', 'marrom', 'azul']

STATE = """() => { const a = Game.current.app; const t = a.title; return { open: t.isOpen, page: t.page, idx: t.index, busy: t.busy,
  menu: a.menu.isOpen, mode: a.menu.sel.mode, allowed: a.menu.allowed, screen: a.screen,
  sub: [...document.querySelectorAll('#title .kz-sub .kz-btn')].map((b) => b.getAttribute('aria-label')),
  subHidden: document.querySelector('#title .kz-sub').hidden, mainHidden: document.querySelector('#title .kz-list').hidden }; }"""

# mede a transição: duração, quadros, o fundo não reinicia e logo/barra/moldura não mexem
WATCH = """(trigger) => new Promise((done) => {
  const a = Game.current.app; const t = a.title; const sc = a.scenery;
  const rect = (sel) => { const r = document.querySelector(sel).getBoundingClientRect(); return [r.x, r.y, r.width, r.height].map((v) => Math.round(v * 10)); };
  const fixed = () => JSON.stringify([rect('#title .kz-logo'), rect('#title .kz-bar'), rect('#title .kz-frame')]);
  const before = { start: sc.start, fixed: fixed(), id: sc.id };
  let draws = 0; const orig = sc.draw.bind(sc); sc.draw = (n) => { draws++; orig(n); };
  let frames = 0; let moved = false; let maxGap = 0; let last = performance.now();
  const t0 = performance.now();
  const key = (code) => { for (const type of ['keydown', 'keyup']) document.dispatchEvent(new KeyboardEvent(type, { code, key: code, bubbles: true })); };
  if (trigger === 'enter') key('Enter');
  if (trigger === 'esc') key('Escape');
  const tick = (now) => {
    frames++; maxGap = Math.max(maxGap, now - last); last = now;
    if (fixed() !== before.fixed) moved = true;
    if (t.busy || performance.now() - t0 < 50) { requestAnimationFrame(tick); return; }
    sc.draw = orig;
    done({ ms: Math.round(performance.now() - t0), frames, maxGap: Math.round(maxGap), draws, moved,
      sameStart: sc.start === before.start, sameScenery: sc.id === before.id, active: sc.active });
  };
  requestAnimationFrame(tick);
})"""

async def main():
    fails = []
    def check(name, ok, info=''):
        print(('ok   ' if ok else 'FALHA'), name, info)
        if not ok: fails.append(name)
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        ctx = await b.new_context(viewport={'width': 1280, 'height': 720})
        pg = await ctx.new_page()
        errors = []
        pg.on('pageerror', lambda e: errors.append(str(e)))
        pg.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        await pg.evaluate("() => Game.Settings.set('uiTheme', 'vermelho')"); await pg.wait_for_timeout(300)
        await pg.mouse.move(5, 5)

        # ---- ida pelo teclado (Enter no LUTAR) com Enter/setas repetidos no meio
        await pg.evaluate("() => { const t = Game.current.app.title; t.index = 0; t.render(); }")
        w = asyncio.create_task(pg.evaluate(WATCH, 'enter'))
        await pg.wait_for_timeout(150)
        for k in ['Enter', 'Enter', 'ArrowDown', 'Enter']:
            await pg.keyboard.press(k); await pg.wait_for_timeout(40)
        r = await w
        s = await pg.evaluate(STATE)
        check('Enter no LUTAR → submenu com ARCADE selecionado', s['open'] and s['page'] == 'lutar' and s['idx'] == 0 and not s['menu'] and s['mainHidden'] and not s['subHidden'], s)
        check('ordem ARCADE, VERSUS CPU, VERSUS 2P', s['sub'] == ['ARCADE', 'VERSUS CPU', 'VERSUS 2P'], s['sub'])
        check('teclas durante a transição não valem (sem confirmação dupla)', not s['menu'] and s['idx'] == 0, s)
        check('logo, moldura e barra parados', not r['moved'], r)
        check('fundo continua (sem reiniciar) durante a transição', r['sameStart'] and r['sameScenery'] and r['active'] and r['draws'] >= r['frames'] * 0.7, r)

        # ---- volta (Esc) com LUTAR selecionado
        r = await pg.evaluate(WATCH, 'esc')
        s = await pg.evaluate(STATE)
        check('Esc no submenu → menu principal com LUTAR selecionado', s['page'] == 'main' and s['idx'] == 0 and s['subHidden'] and not s['mainHidden'], s)
        check('transição de volta entre 350 e 700 ms', 350 <= r['ms'] <= 700 and not r['moved'] and r['sameStart'], r)
        # ida de novo, sem teclas no meio: duração e fluidez (o Playwright apertando teclas atrapalha a medida)
        r = await pg.evaluate(WATCH, 'enter')
        check('transição de ida entre 400 e 700 ms', 400 <= r['ms'] <= 700 and not r['moved'] and r['sameStart'], r)
        check('fluidez: quadros sem engasgo', r['frames'] >= r['ms'] / 1000 * 40 and r['maxGap'] < 70, r)
        await pg.evaluate(WATCH, 'esc')

        # ---- mouse: dois cliques rápidos no LUTAR e um clique no meio da transição
        await pg.click('#title .kz-btn[aria-label="LUTAR"]')
        await pg.click('#title .kz-btn[aria-label="LUTAR"]', force=True)
        await pg.wait_for_timeout(330)
        await pg.mouse.click(640, 330)  # onde o VERSUS CPU vai chegar
        await pg.wait_for_timeout(500)
        s = await pg.evaluate(STATE)
        check('cliques repetidos durante a transição ignorados', s['page'] == 'lutar' and not s['menu'] and not s['busy'], s)
        # setas no submenu e hover
        for _ in range(3):
            await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(60)
        s = await pg.evaluate(STATE)
        check('setas circulam no submenu', s['idx'] == 0, s)
        box = await pg.locator('#title .kz-btn[aria-label="VERSUS 2P"]').bounding_box()
        await pg.mouse.move(box['x'] + box['width'] / 2, box['y'] + box['height'] / 2, steps=3)
        s = await pg.evaluate(STATE)
        check('mouse por cima seleciona', s['idx'] == 2, s)
        await pg.mouse.move(5, 5)

        # ---- voltar sem teclado: botão na tela (mouse/toque) e B do controle
        back = await pg.evaluate("() => !document.querySelector('#title .kz-back').hidden")
        await pg.click('#title .kz-back'); await pg.wait_for_timeout(700)
        s = await pg.evaluate(STATE)
        hiddenMain = await pg.evaluate("() => document.querySelector('#title .kz-back').hidden")
        check('botão Voltar na tela volta ao menu principal', back and s['page'] == 'main' and s['idx'] == 0 and hiddenMain, s)
        await pg.evaluate("() => Game.current.app.title.open(0, 'lutar')")
        await pg.evaluate("() => { const i = Game.current.input; i.setVirtual('back', true); }"); await pg.wait_for_timeout(50)
        await pg.evaluate("() => { const i = Game.current.input; i.setVirtual('back', false); }"); await pg.wait_for_timeout(700)
        s = await pg.evaluate(STATE)
        check('B do controle volta do submenu', s['page'] == 'main' and s['idx'] == 0, s)
        # Enter segurado com o foco (Tab) no LUTAR: entra no submenu e para ali
        await pg.focus('#title .kz-btn[aria-label="LUTAR"]')
        await pg.keyboard.down('Enter')
        for _ in range(25):
            await pg.wait_for_timeout(40); await pg.keyboard.down('Enter')
        await pg.keyboard.up('Enter'); await pg.wait_for_timeout(300)
        s = await pg.evaluate(STATE)
        check('Enter segurado não confirma duas vezes', s['page'] == 'lutar' and not s['menu'] and s['idx'] == 0, s)
        await pg.evaluate("() => document.activeElement && document.activeElement.blur()")

        # ---- os 5 temas: sprites do tema certo, carregados, em tamanho real
        themes = {}
        for th in THEMES:
            await pg.evaluate("(t) => Game.Settings.set('uiTheme', t)", th)
            await pg.wait_for_timeout(500)
            themes[th] = await pg.evaluate("""() => { const imgs = [...document.querySelectorAll('#title .kz-sub img'), document.querySelector('#title .kz-placa.is-lutar')];
              return { ok: imgs.every((im) => im.complete && im.naturalWidth > 0), files: imgs.map((im) => im.src.split('/').slice(-2).join('/')),
                btn: [...document.querySelectorAll('#title .kz-sub img')].map((im) => im.naturalWidth + 'x' + im.naturalHeight),
                cen: Game.current.app.scenery.id, start: Game.current.app.scenery.start }; }""")
        good = all(v['ok'] and all(f.startswith(k + '/') for f in v['files']) and set(v['btn']) == {'657x93'} for k, v in themes.items())
        check('5 temas: botões e placa LUTAR do tema, carregados, 657×93', good, {k: (v['ok'], v['files'][0], v['btn'][0]) for k, v in themes.items()})
        check('troca de tema mantém o relógio do fundo', len({v['start'] for v in themes.values()}) == 1, [v['cen'] for v in themes.values()])
        names = await pg.evaluate("() => [...document.querySelectorAll('#title .kz-sub img')].map((im) => im.dataset.kz)")
        check('sprites normal e selecionado de cada botão', names == ['botao_arcade_normal.png', 'botao_arcade_selecionado.png', 'botao_versus_cpu_normal.png',
              'botao_versus_cpu_selecionado.png', 'botao_versus_2p_normal.png', 'botao_versus_2p_selecionado.png'], names)
        await pg.evaluate("() => Game.Settings.set('uiTheme', 'vermelho')"); await pg.wait_for_timeout(300)

        # ---- ARCADE
        await pg.evaluate("() => { const t = Game.current.app.title; t.index = 0; t.render(); }")
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(80); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        s = await pg.evaluate(STATE)
        check('ARCADE → seleção do arcade (um Enter só vale)', s['menu'] and s['mode'] == 'arcade' and s['allowed'] == ['arcade'], s)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        s = await pg.evaluate(STATE)
        check('Esc na seleção volta ao submenu no ARCADE', s['open'] and s['page'] == 'lutar' and s['idx'] == 0 and not s['menu'], s)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("""() => { const a = Game.current.app; a.menu.start(); if (a.screen === 'vs') a.vs.finish();
          for (let i = 0; i < 30; i++) a.frame(1/60);
          return { screen: a.screen, ladder: a.ladder.length, cpu: a.fight.p2.controller instanceof Game.CpuController, mode: a.mode }; }""")
        check('ARCADE começa a sequência contra a CPU', r['screen'] == 'fight' and r['ladder'] == 4 and r['cpu'] and r['mode'] == 'arcade', r)

        # ---- VERSUS CPU (pela volta ao menu principal → LUTAR → 2º item)
        await pg.evaluate("() => Game.current.app.showMenu()"); await pg.wait_for_timeout(200)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(700)
        await pg.keyboard.press('ArrowDown'); await pg.wait_for_timeout(60); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        s = await pg.evaluate(STATE)
        rows = await pg.evaluate("() => Game.current.app.menu.rows()")
        check('VERSUS CPU → seleção com lutador, CPU, adversário e mapa', s['menu'] and s['mode'] == 'cpu' and s['allowed'] == ['cpu'] and rows == [0, 2, 3, 4, 5], rows)
        ui = await pg.evaluate("() => ({ name: document.getElementById('mode-name').textContent, p2: document.getElementById('p2-label').textContent, level: !document.getElementById('row-level').hidden, map: !document.getElementById('pn-map').classList.contains('is-off') })")
        check('painéis do Versus CPU', ui == {'name': 'Versus CPU', 'p2': 'CPU', 'level': True, 'map': True}, ui)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(200)
        s = await pg.evaluate(STATE)
        check('Esc volta ao submenu no VERSUS CPU', s['page'] == 'lutar' and s['idx'] == 1, s)
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(300)
        r = await pg.evaluate("""() => { const a = Game.current.app; const m = a.menu;
          m.sel.char = 'dama'; m.sel.p2 = 'pierre'; m.sel.stage = 'deserto'; m.sel.level = 'hard'; m.render(); m.start();
          const vs = a.screen; if (a.screen === 'vs') a.vs.finish(); for (let i = 0; i < 30; i++) a.frame(1/60);
          const f = a.fight; return { vs, screen: a.screen, p1: f.p1.charKey, p2: f.p2.charKey, stage: a.selection.stage, level: f.p2.controller.level || f.opts && f.opts.level,
            cpu: f.p2.controller instanceof Game.CpuController, p1human: !(f.p1.controller instanceof Game.CpuController) }; }""")
        check('VERSUS CPU começa com os lutadores, mapa e dificuldade escolhidos', r['vs'] == 'vs' and r['screen'] == 'fight' and r['p1'] == 'dama' and r['p2'] == 'pierre'
              and r['stage'] == 'deserto' and r['cpu'] and r['p1human'], r)
        r = await pg.evaluate("""() => { const app = Game.current.app;
          for (let round = 0; round < 3 && app.screen !== 'result'; round++) {
          const f = app.fight; for (let i = 0; i < 400 && f.state !== 'fight'; i++) app.frame(1/60);
          f.p2.hp = 1; f.p2.controller = { axisX(){return 0;}, isHeld(){return false;}, consumePress(){return false;}, update(){} };
          f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(220, app.scene.floorY);
          Game.current.input.setVirtual('punch', true); app.frame(1/60); Game.current.input.setVirtual('punch', false);
          for (let i = 0; i < 400 && app.screen !== 'result' && f.state === 'fight'; i++) app.frame(1/60);
          for (let i = 0; i < 400 && app.screen !== 'result' && f.state !== 'fight'; i++) app.frame(1/60);
          }
          return { screen: app.screen, title: document.getElementById('result-title').textContent,
            buttons: [...document.querySelectorAll('#result-actions button')].map((b) => b.textContent),
            stats: document.getElementById('result-stats').textContent }; }""")
        check('VERSUS CPU termina no resultado com revanche', r['screen'] == 'result' and r['buttons'][0] == 'Revanche' and 'Deserto' in r['stats'], r)
        r = await pg.evaluate("""() => { const a = Game.current.app; [...document.querySelectorAll('#result-actions button')][0].click();
          return { screen: a.screen, p2: a.fight.p2.charKey, cpu: a.fight.p2.controller instanceof Game.CpuController }; }""")
        check('revanche do VERSUS CPU', r['p2'] == 'pierre' and r['cpu'] and r['screen'] in ('fight', 'vs'), r)

        # ---- VERSUS 2P
        await pg.evaluate("() => Game.current.app.showMenu(0, 'lutar')"); await pg.wait_for_timeout(200)
        await pg.click('#title .kz-btn[aria-label="VERSUS 2P"]'); await pg.wait_for_timeout(300)
        s = await pg.evaluate(STATE)
        rows = await pg.evaluate("() => Game.current.app.menu.rows()")
        check('VERSUS 2P → seleção dos dois jogadores e do mapa', s['menu'] and s['mode'] == 'versus' and rows == [0, 3, 4, 5], rows)
        r = await pg.evaluate("""() => { const a = Game.current.app; a.menu.start(); if (a.screen === 'vs') a.vs.finish(); for (let i = 0; i < 30; i++) a.frame(1/60);
          const f = a.fight; return { screen: a.screen, p1: f.p1.controller === a.vsInputs.p1, p2: f.p2.controller === a.vsInputs.p2 }; }""")
        check('VERSUS 2P: cada lutador no controle de um jogador', r == {'screen': 'fight', 'p1': True, 'p2': True}, r)

        # ---- Equipes e Fase livre continuam no jogo
        await pg.evaluate("() => Game.current.app.showMenu()"); await pg.wait_for_timeout(200)
        g = {}
        for item in ['TORNEIO', 'TREINO']:
            await pg.click(f'#title .kz-btn[aria-label="{item}"]'); await pg.wait_for_timeout(150)
            g[item] = await pg.evaluate("() => Game.current.app.menu.allowed")
            await pg.click('#menu-back'); await pg.wait_for_timeout(150)
        check('Equipes no TORNEIO e Fase livre no TREINO', g == {'TORNEIO': ['arcade', 'team'], 'TREINO': ['training', 'free']}, g)

        # ---- movimento reduzido: só o piscar (~120 ms)
        await pg.emulate_media(reduced_motion='reduce')
        await pg.evaluate("() => { const t = Game.current.app.title; t.open(0); }")
        r = await pg.evaluate(WATCH, 'enter')
        s = await pg.evaluate(STATE)
        check('movimento reduzido: troca curta, sem deslizar', s['page'] == 'lutar' and r['ms'] < 250, r)
        await pg.emulate_media(reduced_motion='no-preference')

        check('sem erros no console', not errors, errors[:5])
        await b.close()
    print('FALHOU:', fails) if fails else print('OK')
    sys.exit(1 if fails else 0)

asyncio.run(main())
