import asyncio, json
from playwright.async_api import async_playwright
exec(open('/home/claude/tools/test_mechanics.py').read().split('async def main')[0])
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path='/usr/bin/google-chrome')
        pg = await b.new_page(viewport={'width': 1280, 'height': 720})
        errors = []
        pg.on('pageerror', lambda e: errors.append('pageerror: ' + str(e)))
        await pg.goto(URL)
        await pg.wait_for_timeout(800)
        await pg.evaluate(HARNESS.replace("'timeup','perfect']", "'timeup','perfect','grab','toss','tech']"))
        r = await pg.evaluate("""() => { T.setup('kid','glasses');
          const f = Game.current.app.fight;
          const cpu = new Game.CpuController('hard'); f.p1.controller = cpu;
          const plans = {}; let grabPlans = 0, minDist = 999;
          const orig = cpu.think.bind(cpu);
          cpu.think = (...a) => { orig(...a); plans[cpu.plan.type] = (plans[cpu.plan.type]||0)+1; };
          const why = {};
          const oTry = f.p1.tryGrab.bind(f.p1);
          f.p1.tryGrab = (inp, scene) => { const o = f.p1.opponent; const k = [inp.axisX(), Math.round(Math.abs(o.cx - f.p1.cx)), o.state, f.p1.state, f.p1.attack && f.p1.attack.kind].join('|'); why[k] = (why[k]||0)+1; return oTry(inp, scene); };
          const oQ = f.p1.quarterCircle.bind(f.p1); let qc = 0;
          f.p1.quarterCircle = () => { const r = oQ(); if (r) qc++; return r; };
          window.__why = why; window.__qc = () => qc;
          for (let i = 0; i < 2400; i++) { T.run(1); minDist = Math.min(minDist, Math.abs(f.p1.cx - f.p2.cx)); if (cpu.plan.type === 'grab') grabPlans++; }
          return {why: window.__why, qc: window.__qc(), plans, grabPlans, minDist, ev: T.ev.filter(e => /grab|toss|tech/.test(e)), st: T.state()}; }""")
        print(r, errors)
        await b.close()
asyncio.run(main())
