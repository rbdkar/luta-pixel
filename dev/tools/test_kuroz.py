"""KUROZ: menu principal, configurações e fundo animado.
Navegação (setas/Enter/Esc), modos abertos por cada item, um laço só de animação, fundo parado na luta,
tema e cenário (independentes e associados) salvos, fundo animado/parallax/partículas, movimento
reduzido, reserva quando uma camada falha e a volta da partida para o menu. Sai com 1 se algo falhar."""
import asyncio, json, sys
from playwright.async_api import async_playwright
from test_mechanics import URL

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
        await pg.add_init_script("""(() => { let pend = 0; const r = window.requestAnimationFrame, c = window.cancelAnimationFrame;
          window.__rafStats = { max: 0 };
          window.requestAnimationFrame = (fn) => r((t) => fn(t)); })()""")
        await pg.goto(URL); await pg.wait_for_timeout(1500)
        s = await pg.evaluate("() => ({ title: !document.getElementById('title').hidden, menu: !document.getElementById('menu').hidden, sc: !document.getElementById('scenery').hidden, tema: document.documentElement.dataset.theme, cen: Game.current.app.scenery.id })")
        check('abre no menu principal com fundo vermelho', s['title'] and not s['menu'] and s['sc'] and s['tema'] == 'vermelho' and s['cen'] == 'inferno_vulcanico', s)
        # setas + Enter: 2º item (TORNEIO) abre a seleção do Arcade (Equipes escondido enquanto há 2 lutadores)
        await pg.keyboard.press('ArrowDown'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        r = await pg.evaluate("() => { const m = Game.current.app.menu; return { open: m.isOpen, allowed: m.allowed, mode: m.sel.mode, rows: m.rows() }; }")
        check('TORNEIO → seleção do Arcade (sem Equipes por enquanto)', r['open'] and r['allowed'] == ['arcade'] and r['mode'] == 'arcade' and 1 not in r['rows'], r)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        r = await pg.evaluate("() => ({ title: Game.current.app.title.isOpen, menu: Game.current.app.menu.isOpen })")
        check('Esc na seleção volta ao menu principal', r['title'] and not r['menu'], r)
        groups = {}
        for item in ['TORNEIO', 'SOBREVIVÊNCIA', 'CAOS', 'DESAFIOS', 'TREINO']:
            await pg.click(f'#title .kz-btn[aria-label="{item}"]'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
            groups[item] = await pg.evaluate("() => Game.current.app.menu.allowed")
            await pg.click('#menu-back'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        check('cada item abre os modos certos', groups == {'TORNEIO': ['arcade'], 'SOBREVIVÊNCIA': ['survival'], 'CAOS': ['chaos'], 'DESAFIOS': ['trials'], 'TREINO': ['training', 'free']}, groups)
        # configurações: Enter abre, ← → mudam, Esc volta para o botão de configurações
        await pg.click('#title .kz-btn[aria-label="CONFIGURAÇÕES"]'); await pg.mouse.move(4, 4); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        await pg.evaluate("() => { const s = Game.current.app.settingsMenu; s.index = 0; s.render(); }")
        await pg.keyboard.press('ArrowRight'); await pg.wait_for_timeout(1200)   # TEMA → verde
        r = await pg.evaluate("() => ({ tema: Game.Settings.get('uiTheme'), cen: Game.current.app.scenery.id, logo: document.querySelector('#title .kz-logo').src.split('/').slice(-2).join('/') })")
        check('trocar o tema troca sprites e cenário associado', r['tema'] == 'verde' and r['cen'] == 'floresta_ancestral' and r['logo'] == 'verde/logo_kuroz.png', r)
        for k in ['ArrowDown', 'ArrowRight', 'ArrowRight']:   # CENÁRIO → +2 (uma tecla por quadro)
            await pg.keyboard.press(k); await pg.wait_for_timeout(120)
        await pg.wait_for_timeout(700)
        r = await pg.evaluate("() => ({ tema: Game.Settings.get('uiTheme'), link: Game.Settings.get('linkScenery'), cen: Game.current.app.scenery.id })")
        check('cenário independente do tema', r['tema'] == 'verde' and r['link'] is False and r['cen'] == 'terras_aridas', r)
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(50); await pg.wait_for_function("() => !Game.current.app.transit")
        r = await pg.evaluate("() => ({ title: Game.current.app.title.isOpen, idx: Game.current.app.title.index })")
        check('Esc nas configurações volta com CONFIGURAÇÕES marcado', r['title'] and r['idx'] == 6, r)
        # persistência
        await pg.reload(); await pg.wait_for_timeout(1500)
        r = await pg.evaluate("() => ({ tema: document.documentElement.dataset.theme, cen: Game.current.app.scenery.id })")
        check('tema e cenário salvos depois de recarregar', r == {'tema': 'verde', 'cen': 'terras_aridas'}, r)
        # associação de volta: cada tema com o seu cenário
        assoc = await pg.evaluate("""async () => { const out = {}; Game.Settings.set('linkScenery', true);
          for (const t of ['vermelho', 'verde', 'roxo', 'marrom', 'azul']) { Game.Settings.set('uiTheme', t); out[t] = Game.current.app.scenery.id; } return out; }""")
        check('associação automática', assoc == {'vermelho': 'inferno_vulcanico', 'verde': 'floresta_ancestral', 'roxo': 'tempestade_arcana', 'marrom': 'terras_aridas', 'azul': 'reino_glacial'}, assoc)
        # todos os cenários carregam sem reserva
        loads = await pg.evaluate("""async () => { const sc = Game.current.app.scenery; const out = {};
          for (const id of Object.keys(Game.KUROZ_SCENERIES)) { sc.use(id); await sc.cache[id].promise; out[id] = sc.cache[id].ready; }
          sc.use(Game.Kuroz.sceneryId()); return out; }""")
        check('os 5 cenários carregam todas as camadas', all(loads.values()), loads)
        # animação: o quadro muda com o tempo; desligada, fica no 01 sem deslocamento
        anim = await pg.evaluate("""async () => { const sc = Game.current.app.scenery; await sc.cache[sc.id].promise;
          const px = () => sc.ctx.getImageData(0, 0, 480, 270).data; const diff = (a, b) => { let n = 0; for (let i = 0; i < a.length; i += 16) if (a[i] !== b[i]) n++; return n; };
          const a = px(); await new Promise((r) => setTimeout(r, 700)); const b = px();
          Game.Settings.set('bgAnimated', false); await new Promise((r) => setTimeout(r, 120)); const c = px(); await new Promise((r) => setTimeout(r, 700)); const d = px();
          Game.Settings.set('bgAnimated', null);
          return { anda: diff(a, b), parado: diff(c, d), px: sc.px, py: sc.py }; }""")
        check('fundo anima e congela quando desligado', anim['anda'] > 50 and anim['parado'] == 0, anim)
        # um laço só, mesmo indo e voltando várias vezes; parado durante a luta
        loops = await pg.evaluate("""async () => { const app = Game.current.app; const sc = app.scenery; let calls = 0; const orig = sc.frame.bind(sc);
          const settle = () => new Promise((r) => { const t = setInterval(() => { if (!app.transit) { clearInterval(t); r(); } }, 10); });
          sc.frame = (t) => { calls++; orig(t); };
          for (let i = 0; i < 6; i++) { app.chooseTitle('configuracoes'); await settle(); app.settingsMenu.back(); await settle(); app.chooseTitle('torneio'); await settle(); app.menu.back(); await settle(); }
          calls = 0; await new Promise((r) => setTimeout(r, 1000)); const perSec = calls;
          app.chooseTitle('torneio'); await settle(); app.menu.start(); await new Promise((r) => setTimeout(r, 300)); await settle(); app.vs.finish();
          calls = 0; await new Promise((r) => setTimeout(r, 600)); const inFight = calls;
          const hidden = document.getElementById('scenery').hidden;
          app.setPaused(true); document.querySelector('#pause [data-act=menu]').click(); await new Promise((r) => setTimeout(r, 50)); await settle();
          calls = 0; await new Promise((r) => setTimeout(r, 500)); const back = calls;
          sc.frame = orig;
          return { perSec, inFight, hidden, back, title: app.title.isOpen, active: sc.active }; }""")
        check('um laço por quadro (sem multiplicar)', 30 <= loops['perSec'] <= 75, loops)
        check('fundo parado e escondido na luta', loops['inFight'] == 0 and loops['hidden'], loops)
        check('pausa → Menu principal volta ao menu com fundo', loops['title'] and loops['active'] and loops['back'] > 10, loops)
        # parado: o laço dorme (nada redesenha); Start do controle (pausa+confirmar) confirma na seleção
        extra = await pg.evaluate("""async () => { const app = Game.current.app; const sc = app.scenery; let calls = 0; const orig = sc.draw.bind(sc);
          sc.draw = (t) => { calls++; orig(t); }; Game.Settings.set('bgAnimated', false); await new Promise((r) => setTimeout(r, 200));
          calls = 0; await new Promise((r) => setTimeout(r, 600)); const still = calls; Game.Settings.set('bgAnimated', null); sc.draw = orig;
          const settle = () => new Promise((r) => { const t = setInterval(() => { if (!app.transit) { clearInterval(t); r(); } }, 10); });
          app.chooseTitle('torneio'); await settle(); const inp = Game.current.input; inp.presses = inp.presses || {};
          const press = (a) => { if (inp.press) inp.press(a); else inp.presses[a] = true; };
          press('pause'); press('confirm'); await new Promise((r) => setTimeout(r, 200)); await settle();
          const started = app.screen; app.vs.finish && app.vs.finish(); app.showMenu();
          app.chooseTitle('configuracoes'); await settle(); app.settingsMenu.showControls(true);
          const ctl = document.querySelectorAll('#settings .kz-controls dt').length; app.settingsMenu.showControls(false); app.settingsMenu.back(); await settle();
          const z = getComputedStyle(document.querySelector('.toast') || document.body).zIndex;
          return { still, started, ctl, z }; }""")
        check('fundo parado não redesenha', extra['still'] == 0, extra)
        check('painel de controles com as teclas', extra['ctl'] >= 10, extra)
        # custo de desenho
        cost = await pg.evaluate("() => { const sc = Game.current.app.scenery; const t0 = performance.now(); for (let i = 0; i < 200; i++) sc.draw(performance.now()); return (performance.now() - t0) / 200; }")
        check('desenho do fundo barato', cost < 4, '%.2f ms por quadro' % cost)
        # camada que falha: usa o frame completo 01 sem erro
        fb = await pg.evaluate("""async () => { const sc = Game.current.app.scenery; const id = 'tempestade_arcana';
          const m = Game.KUROZ_SCENERIES[id]; const keep = m.layers[2].files[0]; m.layers[2].files[0] = 'assets/kuroz/nao-existe.png';
          delete sc.cache[id]; sc.id = null; sc.use(id); await sc.cache[id].promise; await new Promise((r) => setTimeout(r, 200));
          const r = { failed: sc.cache[id].failed, fallback: !!sc.cache[id].fallback };
          m.layers[2].files[0] = keep; delete sc.cache[id]; sc.id = null; sc.use(Game.Kuroz.sceneryId()); return r; }""")
        check('camada com erro → fundo estático de reserva', fb['failed'] and fb['fallback'], fb)
        await ctx.close()
        # "menos movimento" do sistema não decide mais (sumia com as transições no Linux): quem decide é a
        # opção ANIMAÇÕES do jogo; reduzidas → fundo parado
        ctx = await b.new_context(viewport={'width': 1280, 'height': 720}, reduced_motion='reduce')
        pg = await ctx.new_page(); await pg.goto(URL); await pg.wait_for_timeout(1200)
        r = await pg.evaluate("() => { const a = Game.Kuroz.animated(); Game.Settings.set('motion', false); const b = Game.Kuroz.animated(); const cls = document.documentElement.classList.contains('reduce-motion'); Game.Settings.set('motion', true); return [a, b, cls]; }")
        check('animações: sistema não corta; opção do jogo reduz', r == [True, False, True], r)
        await ctx.close()
        await b.close()
        errors = [e for e in errors if '404' not in e]   # o 404 de propósito do teste da reserva
        check('sem erros no console', not errors, errors[:4])
    print('OK' if not fails else 'FALHOU: ' + ', '.join(fails))
    sys.exit(1 if fails else 0)

asyncio.run(main())
