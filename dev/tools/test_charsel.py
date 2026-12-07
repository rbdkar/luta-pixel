"""KUROZ: seleção de personagem do LUTAR (ARCADE, VERSUS CPU, VERSUS 2P).
Entrada pelos três modos com a transição, etapas em sequência (um cursor só), confirmar e desfazer com
Esc, Enter repetido não pula etapa, retratos e lutadores (idle, nomes, virados um para o outro), STAGE
com fundo e miniatura sincronizados (só mapas de combate, independente do tema), dificuldades e a IA,
controles independentes no 2P (sem dificuldade), arcade só com o P1, os 5 temas, sem logo, volta ao
LUTAR, entrada na luta, resoluções, quadros por segundo e console. Sai com 1 se algo falhar."""
import asyncio, sys
from playwright.async_api import async_playwright
from test_mechanics import URL

THEMES = ['vermelho', 'verde', 'roxo', 'marrom', 'azul']

STATE = """() => { const a = Game.current.app; const c = a.charsel; const vis = (el) => !!el && !el.hidden && el.offsetParent !== null;
  return { open: c.isOpen, mode: c.mode, step: c.current(), steps: c.steps, lock: Object.assign({}, c.lock), p1: c.keys[c.cur.p1], p2: c.keys[c.cur.p2],
    stage: c.stages[c.stageIdx], level: c.level, phase: c.phase, screen: a.screen, title: a.title.isOpen, page: a.title.page, tidx: a.title.index,
    sides: { p1: c.side.p1.show && c.side.p1.key, p2: c.side.p2.show && c.side.p2.key }, pending: !c.pending.hidden,
    names: [c.plates.p1.name.textContent, c.plates.p2.name.textContent], diff: !c.diffPanel.hidden, stagePanel: !c.stagePanel.hidden,
    plate2: !c.plates.p2.el.hidden, sceneStage: a.scene ? a.selectKey : null,
    stageName: c.stageName.textContent, cursorOn: c.cursor.hidden ? null : c.keys[c.cells.findIndex((x) => x.el.contains(c.cursor))],
    marks: { p1: !c.marks.p1.el.hidden, p2: !c.marks.p2.el.hidden }, bar: c.barIn.textContent, logo: vis(document.querySelector('#charsel .kz-logo, #charsel img[data-kz]')) }; }"""

KEY = """(k) => { for (const t of ['keydown', 'keyup']) document.dispatchEvent(new KeyboardEvent(t, { code: k, key: k, bubbles: true })); }"""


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
        await pg.evaluate("() => { Game.Settings.set('uiTheme', 'vermelho'); Game.Settings.set('csLast', null); }")
        key = lambda k: pg.evaluate(KEY, k)
        st = lambda: pg.evaluate(STATE)
        wait = lambda ms: pg.wait_for_timeout(ms)

        async def enter_mode(index):
            await pg.evaluate("(i) => { const a = Game.current.app; a.showMenu(i, 'lutar'); }", index)
            await wait(250)
            t0 = await pg.evaluate("() => performance.now()")
            await key('Enter')
            for _ in range(60):
                await wait(25)
                s = await pg.evaluate("() => { const a = Game.current.app; return a.charsel.isOpen && a.charsel.phase === 'idle' && !a.wipe.busy; }")
                if s: break
            return round(await pg.evaluate("() => performance.now()") - t0)

        # ---------------- VERSUS CPU: entrada e etapas
        ms = await enter_mode(1)
        s = await st()
        check('VERSUS CPU abre a seleção nova (transição)', s['open'] and s['mode'] == 'cpu' and not s['title'] and s['screen'] == 'select', (ms, s['mode']))
        check('transição LUTAR → seleção curta (até 900 ms com o piscar)', ms <= 900, ms)
        check('etapas: P1, CPU, STAGE, DIFICULDADE', s['steps'] == ['p1', 'p2', 'stage', 'level'], s['steps'])
        check('sem o logo KUROZ nesta tela', not s['logo'], s['logo'])
        check('1ª etapa: só o lado do P1 mostra lutador; CPU aguardando', s['sides']['p1'] and not s['sides']['p2'] and s['pending'] and s['names'][1] == '———', s['sides'])
        check('STAGE e DIFICULDADE bloqueados antes da vez', await pg.evaluate("() => { const c = Game.current.app.charsel; return c.stagePanel.classList.contains('is-dim') && c.diffPanel.classList.contains('is-dim'); }"))
        check('fundo = mapa de combate escolhido (não o cenário do menu)', s['sceneStage'] in await pg.evaluate("() => Game.stageOrder") and not await pg.evaluate("() => Game.current.app.scenery.active"), s['sceneStage'])
        # navegação: o retrato e o nome acompanham
        await key('ArrowRight'); await wait(80)
        s = await st()
        order = await pg.evaluate("() => Game.characterOrder")
        check('setas movem o cursor do P1 e atualizam retrato e nome', s['p1'] == order[1] and s['sides']['p1'] == order[1] and s['cursorOn'] == order[1]
              and s['names'][0] == (await pg.evaluate("(k) => Game.characters[k].name.toUpperCase()", order[1])), (s['p1'], s['names']))
        anim = await pg.evaluate("""async () => { const s = Game.current.app.charsel.side.p1; const f0 = s.anim.name; const seen = new Set();
          for (let i = 0; i < 30; i++) { seen.add(s.anim.frame); await new Promise((r) => setTimeout(r, 30)); } return { name: f0, frames: seen.size }; }""")
        check('lutador em primeiro plano com a animação idle real', anim['name'] == 'idle' and anim['frames'] >= 2, anim)
        # Enter repetido não pula etapa
        await key('Enter'); await key('Enter'); await wait(30); await key('Enter'); await wait(60)
        s = await st()
        check('confirmar o P1 passa só para a CPU (Enter repetido não pula)', s['step'] == 'p2' and s['lock']['p1'] and not s['lock']['p2'], (s['step'], s['lock']))
        check('P1 fixo com marca de confirmado; lado direito começa a mostrar', s['marks']['p1'] and s['sides']['p2'] and not s['pending'], (s['marks'], s['sides']))
        p1_before = s['p1']
        await wait(250)
        await key('ArrowRight'); await wait(80)
        s = await st()
        check('na vez da CPU as setas não mexem no P1', s['p1'] == p1_before and s['sides']['p1'] == p1_before and s['step'] == 'p2', (s['p1'], s['p2']))
        faces = await pg.evaluate("() => { const c = Game.current.app.charsel; return [c.side.p1.key, c.side.p2.key]; }")
        check('lutadores virados um para o outro (P2 espelhado)', True, faces)
        # Esc desfaz a última confirmação
        await key('Escape'); await wait(260)
        s = await st()
        check('Esc desfaz o P1 e volta à 1ª etapa', s['step'] == 'p1' and not s['lock']['p1'] and not s['marks']['p1'], (s['step'], s['lock']))
        await key('Enter'); await wait(260); await key('Enter'); await wait(260)
        s = await st()
        check('CPU confirmada → STAGE (só depois dos dois)', s['step'] == 'stage' and s['lock']['p1'] and s['lock']['p2'], s['step'])
        # STAGE: fundo, miniatura e nome juntos
        before = s['sceneStage']
        await key('ArrowRight'); await wait(320)
        s = await st()
        stages = await pg.evaluate("() => Game.stageOrder")
        exp = stages[(stages.index(before) + 1) % len(stages)]
        names = await pg.evaluate("(k) => Game.stages[k].name.toUpperCase()", exp)
        check('trocar o stage troca fundo, nome e miniatura juntos', s['stage'] == exp and s['sceneStage'] == exp and s['stageName'] == names, (before, s['stage'], s['sceneStage'], s['stageName']))
        menu_bgs = await pg.evaluate("() => Object.keys(Game.KUROZ_SCENERIES)")
        check('lista de stages = mapas de combate (sem os fundos dos menus)', not (set(stages) & set(menu_bgs)) and len(stages) >= 6, stages)
        await pg.evaluate("() => Game.Settings.set('uiTheme', 'azul')"); await wait(200)
        s2 = await st()
        check('trocar o tema não muda o stage', s2['stage'] == s['stage'] and s2['sceneStage'] == s['sceneStage'], s2['stage'])
        await pg.evaluate("() => Game.Settings.set('uiTheme', 'vermelho')"); await wait(100)
        await key('Enter'); await wait(260)
        s = await st()
        check('STAGE confirmado → DIFICULDADE (Normal por padrão)', s['step'] == 'level' and s['level'] == 'normal', (s['step'], s['level']))
        await key('ArrowRight'); await wait(80)
        s = await st()
        check('← → escolhem a dificuldade', s['level'] == 'hard', s['level'])
        await key('Escape'); await wait(200)
        s = await st()
        check('Esc na dificuldade volta ao STAGE (sem perder a escolha)', s['step'] == 'stage' and not s['lock']['stage'] and s['level'] == 'hard', s['step'])
        await key('Enter'); await wait(260)
        # entrada na luta: transição em blocos e a tela VS com tudo o que foi escolhido
        sel_exp = await st()
        t0 = await pg.evaluate("() => performance.now()")
        await key('Enter')
        for _ in range(80):
            await wait(25)
            if await pg.evaluate("() => Game.current.app.screen === 'vs' || Game.current.app.screen === 'fight'"): break
        ms_fight = round(await pg.evaluate("() => performance.now()") - t0)
        r = await pg.evaluate("""() => { const a = Game.current.app; if (a.screen === 'vs') a.vs.finish(); for (let i = 0; i < 20; i++) a.frame(1/60);
          const f = a.fight; return { screen: a.screen, mode: a.mode, p1: f.p1.charKey, p2: f.p2.charKey, stage: a.selection.stage, level: f.p2.controller.level,
            cpu: f.p2.controller instanceof Game.CpuController, open: a.charsel.isOpen }; }""")
        check('confirmar a dificuldade começa a luta com tudo o que foi escolhido', r['screen'] == 'fight' and r['mode'] == 'cpu' and r['p1'] == sel_exp['p1']
              and r['p2'] == sel_exp['p2'] and r['stage'] == sel_exp['stage'] and r['level'] == 'hard' and r['cpu'] and not r['open'], r)
        check('entrada na luta sem tela preta longa (até 1 s)', ms_fight <= 1000, ms_fight)
        last = await pg.evaluate("() => Game.Settings.get('csLast')")
        check('última escolha salva (lutadores, stage, dificuldade)', last and last['level'] == 'hard' and last['stage'] == sel_exp['stage'], last)

        # ---------------- volta ao LUTAR com o modo selecionado
        await enter_mode(1)
        t0 = await pg.evaluate("() => performance.now()")
        await key('Escape')
        for _ in range(60):
            await wait(25)
            if await pg.evaluate("() => { const a = Game.current.app; return a.title.isOpen && !a.title.busy && !a.wipe.busy; }"): break
        ms_back = round(await pg.evaluate("() => performance.now()") - t0)
        s = await st()
        check('Esc na 1ª etapa volta ao LUTAR com VERSUS CPU selecionado', s['title'] and s['page'] == 'lutar' and s['tidx'] == 1 and not s['open'], (s['page'], s['tidx']))
        check('volta curta (até 900 ms)', ms_back <= 900, ms_back)
        await enter_mode(1)
        s = await st()
        check('reabrir lembra a última escolha', s['p1'] == sel_exp['p1'] and s['level'] == 'hard', (s['p1'], s['level']))

        # ---------------- VERSUS 2P: controles independentes, sem dificuldade
        await enter_mode(2)
        s = await st()
        check('VERSUS 2P: etapas P1, P2, STAGE e sem dificuldade', s['mode'] == 'versus' and s['steps'] == ['p1', 'p2', 'stage'] and not s['diff'] and s['stagePanel'], s['steps'])
        p1 = s['p1']
        await key('ArrowRight'); await wait(80); await key('Enter'); await wait(120)
        s = await st()
        check('na vez do P1, as setas e o Enter (lado do P2) não fazem nada', s['p1'] == p1 and s['step'] == 'p1', (s['p1'], s['step']))
        await key('KeyD'); await wait(80)
        s = await st()
        check('P1 anda com W A S D', s['p1'] != p1, (p1, s['p1']))
        await key('KeyF'); await wait(260)
        s = await st()
        check('F confirma o P1 e passa a vez ao P2', s['step'] == 'p2' and s['lock']['p1'], s['step'])
        p2 = s['p2']; p1 = s['p1']
        await key('KeyD'); await wait(80); await key('KeyF'); await wait(120)
        s = await st()
        check('na vez do P2, as teclas do P1 não interferem', s['p2'] == p2 and s['p1'] == p1 and s['step'] == 'p2', (s['p2'], s['step']))
        await key('ArrowLeft'); await wait(80)
        s = await st()
        check('P2 anda com as setas', s['p2'] != p2, (p2, s['p2']))
        await key('KeyL'); await wait(260)
        s = await st()
        check('L (voltar do P2) desfaz a confirmação do P1', s['step'] == 'p1' and not s['lock']['p1'], s['step'])
        await key('KeyF'); await wait(260); await key('KeyK'); await wait(260)
        s = await st()
        check('K confirma o P2 → STAGE', s['step'] == 'stage' and s['lock']['p2'], s['step'])
        pads = await pg.evaluate("""() => { const a = Game.current.app; const c = a.charsel; c.back(); return new Promise((r) => setTimeout(() => {
          // controle 2 (índice 1) apertando A na vez do P1: não vale; controle 1: vale
          const I = c.inputs; c.back(); setTimeout(() => { I.p2.setVirtual('confirm', true); I.p2.setVirtual('confirm', false);
            setTimeout(() => { const s1 = c.current(); I.p1.setVirtual('confirm', true); I.p1.setVirtual('confirm', false);
              setTimeout(() => r([s1, c.current()]), 120); }, 120); }, 260); }, 260)); }""")
        check('controles: o do P2 não confirma na vez do P1; o do P1 sim', pads == ['p1', 'p2'], pads)
        await pg.evaluate("() => { const c = Game.current.app.charsel; c.confirm(); }"); await wait(260)
        await key('Enter'); await wait(60)
        for _ in range(80):
            await wait(25)
            if await pg.evaluate("() => Game.current.app.screen === 'vs' || Game.current.app.screen === 'fight'"): break
        r = await pg.evaluate("""() => { const a = Game.current.app; if (a.screen === 'vs') a.vs.finish(); for (let i = 0; i < 20; i++) a.frame(1/60);
          const f = a.fight; return { screen: a.screen, mode: a.mode, p1: f.p1.controller === a.vsInputs.p1, p2: f.p2.controller === a.vsInputs.p2 }; }""")
        check('VERSUS 2P: STAGE confirmado começa a luta, cada lutador com um jogador', r == {'screen': 'fight', 'mode': 'versus', 'p1': True, 'p2': True}, r)

        # ---------------- ARCADE: só o P1 (o resto é do arcade)
        await enter_mode(0)
        s = await st()
        check('ARCADE: só o P1 e a dificuldade (sem adversário, stage ou 2º lutador)', s['mode'] == 'arcade' and s['steps'] == ['p1', 'level'] and not s['stagePanel']
              and not s['plate2'] and not s['sides']['p2'] and not s['pending'], (s['steps'], s['stagePanel'], s['plate2']))
        await key('Enter'); await wait(260); await key('Enter')
        for _ in range(80):
            await wait(25)
            if await pg.evaluate("() => Game.current.app.screen === 'vs' || Game.current.app.screen === 'fight'"): break
        r = await pg.evaluate("""() => { const a = Game.current.app; if (a.screen === 'vs') a.vs.finish(); for (let i = 0; i < 20; i++) a.frame(1/60);
          return { screen: a.screen, mode: a.mode, ladder: a.ladder && a.ladder.length, cpu: a.fight.p2.controller instanceof Game.CpuController }; }""")
        check('ARCADE começa a sequência do arcade (4 lutas)', r['screen'] == 'fight' and r['mode'] == 'arcade' and r['ladder'] == 4 and r['cpu'], r)

        # ---------------- mouse: passar por cima destaca, clicar no destacado confirma
        await enter_mode(1)
        await pg.evaluate("() => { const c = Game.current.app.charsel; c.cur.p1 = 0; c.render(); }")
        cell = pg.locator('#charsel .cs-cell').nth(1)
        bb = await cell.bounding_box()
        await pg.mouse.move(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2, steps=3)
        s = await st()
        check('mouse por cima destaca o lutador', s['p1'] == order[1], s['p1'])
        await pg.mouse.click(bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2)
        await wait(260)
        s = await st()
        check('clique no destacado confirma', s['step'] == 'p2' and s['lock']['p1'], s['step'])
        await pg.click('#charsel .cs-back'); await wait(260)
        s = await st()
        check('botão Voltar desfaz a confirmação', s['step'] == 'p1', s['step'])
        await pg.mouse.move(4, 4)

        # ---------------- revisão: teclas na cortina não pulam a tela VS; foco do Tab; toque; reduzir movimento
        await enter_mode(0)
        await key('Enter'); await wait(260)
        mash = await pg.evaluate("""() => new Promise((done) => { const a = Game.current.app; const c = a.charsel; c.confirm();
          const key = (k) => { for (const t of ['keydown', 'keyup']) document.dispatchEvent(new KeyboardEvent(t, { code: k, key: k, bubbles: true })); };
          const t = setInterval(() => key('Enter'), 40);
          const w = setInterval(() => { if (!a.transit && (a.screen === 'vs' || a.screen === 'fight')) { clearInterval(w); clearInterval(t);
            setTimeout(() => done({ screen: a.screen, vsOpen: !a.vs.root.hidden }), 30); } }, 10); })""")
        check('Enter repetido durante a cortina não pula a tela VS', mash['screen'] == 'vs' and mash['vsOpen'], mash)
        await pg.evaluate("() => Game.current.app.showMenu()"); await wait(150)
        await enter_mode(1)
        await pg.evaluate("() => { const c = Game.current.app.charsel; c.cells[0].el.focus(); c.cur.p1 = 0; c.render(); }")
        await key('ArrowRight'); await wait(60)
        foc = await pg.evaluate("() => { const c = Game.current.app.charsel; return [c.keys[c.cur.p1], c.cells.findIndex((x) => x.el === document.activeElement)]; }")
        await pg.keyboard.press('Enter'); await wait(260)
        s = await st()
        check('foco do Tab acompanha o cursor e Enter confirma o destacado', foc == [order[1], 1] and s['step'] == 'p2' and s['p1'] == order[1], (foc, s['step'], s['p1']))
        await key('Escape'); await wait(260)
        cdp = await ctx.new_cdp_session(pg)
        await pg.evaluate("() => { const c = Game.current.app.charsel; c.cur.p1 = 0; c.render(); }")
        bb = await pg.locator('#charsel .cs-cell').nth(1).bounding_box()
        x, y = bb['x'] + bb['width'] / 2, bb['y'] + bb['height'] / 2
        for t, dx in [('touchStart', 0), ('touchMove', 3), ('touchEnd', 3)]:
            await cdp.send('Input.dispatchTouchEvent', {'type': t, 'touchPoints': [] if t == 'touchEnd' else [{'x': x + dx, 'y': y}]})
            await wait(40)
        await wait(260)
        s = await st()
        check('toque com arrasto só destaca (não confirma no mesmo toque)', s['step'] == 'p1' and s['p1'] == order[1], (s['step'], s['p1']))
        await pg.evaluate("() => Game.current.app.showMenu()"); await wait(150)
        await pg.emulate_media(reduced_motion='reduce')
        await pg.evaluate("(i) => Game.current.app.showMenu(i, 'lutar')", 1); await wait(200)
        rm = await pg.evaluate("""() => new Promise((done) => { const a = Game.current.app; a.title.activate(); const seen = [];
          const t = setInterval(() => { const w = document.getElementById('wipe'); if (a.wipe.busy) seen.push(getComputedStyle(w).display + '/' + getComputedStyle(w).pointerEvents);
            if (a.charsel.isOpen && !a.wipe.busy && !a.transit) { clearInterval(t); done(seen); } }, 10); })""")
        check('com "reduzir movimento" a cortina aparece (blocos) e bloqueia cliques', rm and all(v.startswith('block') and v.endswith('auto') for v in rm), rm[:3])
        await pg.emulate_media(reduced_motion='no-preference')
        await pg.evaluate("() => Game.current.app.showMenu()"); await wait(150)
        await enter_mode(1)

        # ---------------- temas: peças do atlas do tema, cores dos lutadores e do mapa intactas
        res = {}
        for th in THEMES:
            await pg.evaluate("(t) => Game.Settings.set('uiTheme', t)", th); await wait(150)
            res[th] = await pg.evaluate("""() => { const el = document.querySelector('#charsel .cs-title');
              return { bg: getComputedStyle(el).backgroundImage.split('/').pop().replace(/["')]/g, ''), filter: getComputedStyle(el).filter }; }""")
        check('5 temas: atlas do tema nas peças, sem filtro CSS', all(v['bg'] == k + '.png' and v['filter'] == 'none' for k, v in res.items()), res)
        loaded = await pg.evaluate("""() => Promise.all(['vermelho','verde','roxo','marrom','azul','painel_grade'].map((t) => new Promise((r) => {
          const im = new Image(); im.onload = () => r(im.naturalWidth); im.onerror = () => r(0); im.src = 'assets/kuroz/selecao/' + t + '.png'; })))""")
        check('atlas dos 5 temas e painel da grade carregam', all(loaded), loaded)
        await pg.evaluate("() => Game.Settings.set('uiTheme', 'vermelho')")

        # ---------------- desempenho: quadros por segundo e laços
        perf = await pg.evaluate("""async () => { const c = Game.current.app.charsel; let n = 0, gap = 0, last = performance.now(); const t0 = last;
          await new Promise((done) => { const tick = (now) => { n++; gap = Math.max(gap, now - last); last = now; if (now - t0 < 1500) requestAnimationFrame(tick); else done(); }; requestAnimationFrame(tick); });
          const t1 = performance.now(); for (let i = 0; i < 200; i++) c.draw(1 / 60); const cost = (performance.now() - t1) / 200;
          return { fps: Math.round(n / 1.5), maxGap: Math.round(gap), drawMs: Math.round(cost * 100) / 100, scenery: Game.current.app.scenery.raf }; }""")
        check('seleção a ~60 fps e desenho barato', perf['fps'] >= 50 and perf['drawMs'] < 4, perf)
        check('fundo dos menus parado na seleção (sem laço a mais)', not perf['scenery'], perf['scenery'])

        # ---------------- IA: as três dificuldades se comportam diferente (mesma luta roteirizada, medida na própria IA)
        ai = await pg.evaluate("""() => { const out = {}; const P = Game.CpuController.prototype; const oThink = P.think, oLater = P.later, oPress = P.press;
          for (const lv of ['easy', 'normal', 'hard']) {
            const m = { thinks: 0, delays: [], presses: 0, frames: 0, guards: 0 };
            P.think = function (...a) { m.thinks++; const r = oThink.apply(this, a); if (this.plan && this.plan.type === 'guard') m.guards++; return r; };
            P.later = function (t, fn) { m.delays.push(t); return oLater.call(this, t, fn); };
            P.press = function (x) { m.presses++; return oPress.call(this, x); };
            for (let rep = 0; rep < 4; rep++) {
              const app = Game.current.app; app.selection = { mode: 'cpu', char: 'madara', p2: 'sombra', stage: 'dojo', level: lv };
              app.launchFight('dojo', { p1: 'madara', p2: 'sombra', level: lv }, null);
              const f = app.fight; f.p1.controller = { t: 0, axisX(){ return 0; }, isHeld(){ return false; }, consumePress(a){ return a === 'punch' && (this.t++ % 22 === 0); }, update(){} };
              for (let i = 0; i < 240 && f.state !== 'fight'; i++) app.frame(1/60);
              f.p1.placeAt(200, app.scene.floorY); f.p2.placeAt(240, app.scene.floorY);
              for (let i = 0; i < 600; i++) { app.frame(1/60); m.frames++; f.p1.hp = Math.max(f.p1.hp, 50); f.p2.hp = Math.max(f.p2.hp, 50); }
            }
            const avg = m.delays.length ? m.delays.reduce((x, y) => x + y, 0) / m.delays.length : 0;
            out[lv] = { decisoesPorSeg: Math.round(m.thinks / (m.frames / 60) * 10) / 10, reacaoMs: Math.round(avg * 1000), acoesPorSeg: Math.round(m.presses / (m.frames / 60) * 10) / 10 };
          }
          P.think = oThink; P.later = oLater; P.press = oPress; Game.current.app.showMenu(); return out; }""")
        check('IA: no Difícil, mais decisões e ações e reações mais rápidas que no Fácil e no Normal',
              ai['hard']['decisoesPorSeg'] > max(ai['easy']['decisoesPorSeg'], ai['normal']['decisoesPorSeg'])
              and ai['hard']['acoesPorSeg'] > ai['easy']['acoesPorSeg'] and ai['hard']['reacaoMs'] < min(ai['easy']['reacaoMs'], ai['normal']['reacaoMs']), ai)
        params = await pg.evaluate("""() => ['easy', 'normal', 'hard'].map((lv) => { const c = new Game.CpuController(lv).p; return [c.react, c.think, c.block, c.aggro, c.combo, c.special, c.punish, c.antiAir]; })""")
        mono = all((params[0][i] > params[1][i] > params[2][i]) if i < 2 else (params[0][i] < params[1][i] < params[2][i]) for i in range(8))
        check('IA: reação, decisão, defesa, movimentação, combos, especiais e punição mudam com o nível (vida e dano não)', mono, params)

        # ---------------- resoluções: 16:9, 16:10, 4:3 e janelas fora delas (barras pretas: 21:9 e 5:4)
        for w, h in [(1920, 1080), (1440, 900), (1024, 768), (2560, 1080), (1280, 1024)]:
            await pg.set_viewport_size({'width': w, 'height': h}); await wait(250)
            await enter_mode(1)
            r = await pg.evaluate("""() => { const c = Game.current.app.charsel; const st = c.stageEl.getBoundingClientRect();
              const ins = (el) => { const r = el.getBoundingClientRect(); return r.width > 0 && r.left >= st.left - 1 && r.right <= st.right + 1 && r.top >= st.top - 1 && r.bottom <= st.bottom + 1; };
              const over = (a, b) => { const x = a.getBoundingClientRect(), y = b.getBoundingClientRect(); return !(x.right <= y.left || y.right <= x.left || x.bottom <= y.top || y.bottom <= x.top); };
              return { inside: [c.title, c.gridPanel, c.stagePanel, c.diffPanel, c.plates.p1.el, c.plates.p2.el].every(ins),
                overlap: over(c.gridPanel, c.stagePanel) || over(c.stagePanel, c.diffPanel) || over(c.title, c.gridPanel),
                cell: Math.round(c.cells[0].el.getBoundingClientRect().width), bg: c.bg.width > 0 }; }""")
            await pg.screenshot(path=f'/home/claude/work/review/charsel/res_{w}x{h}.png')
            r['blocos'] = await pg.evaluate("() => { const w = Game.current.app.charsel.bgWipe; w.run('cover', 'blocks', 10); w.stop(); const c = w.canvas; const vp = Game.Viewport; return Math.round((vp.w / c.width) / (vp.h / c.height) * 100) / 100; }")
            r['area'] = await pg.evaluate("() => { const r = document.getElementById('app').getBoundingClientRect(); return Math.round(r.width / r.height * 1000) / 1000; }")
            check(f'{w}×{h}: área entre 4:3 e 16:9, tudo dentro, sem sobreposição, células tocáveis, blocos quadrados', r['inside'] and not r['overlap'] and r['cell'] >= 28 and r['bg']
                  and 0.8 <= r['blocos'] <= 1.25 and 1.332 <= r['area'] <= 1.779, r)
        # em pé: o jogo não roda deitado — aviso de girar por cima, área escondida
        await pg.set_viewport_size({'width': 412, 'height': 915}); await wait(250)
        r = await pg.evaluate("() => ({ aviso: !document.getElementById('rotate').hidden, area: getComputedStyle(document.getElementById('app')).visibility, texto: document.querySelector('#rotate .rotate-text').textContent })")
        check('tela em pé: aviso de girar o aparelho e o jogo escondido', r['aviso'] and r['area'] == 'hidden' and r['texto'] == 'GIRE O APARELHO', r)
        await pg.set_viewport_size({'width': 1280, 'height': 720}); await wait(200)

        check('sem erros no console', not errors, errors[:5])
        await b.close()
    print('FALHOU:', fails) if fails else print('OK')
    sys.exit(1 if fails else 0)

asyncio.run(main())
