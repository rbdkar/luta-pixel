"""Bateria de regressão do Luta Pixel.

Roda os testes de navegador (Playwright + Chrome) contra o jogo servido em LUTA_URL e diz, para cada
um, PASSOU ou FALHOU (código de saída, exceções, erros de página/console, listas de falhas).

  python3 suite.py                 bateria rápida (~10 min)
  python3 suite.py completa        bateria completa (inclui desafios de todos e o .zip)
  python3 suite.py test_dama ...   só os testes nomeados

Variáveis: LUTA_URL (padrão http://127.0.0.1:8765/index.html), LUTA_ROOT (pasta do jogo, padrão
/home/claude/game), LUTA_SHOTS (pasta das fotos). Sai com código 1 se algo falhar.
Erros de rede do sandbox (net::ERR_TUNNEL_CONNECTION_FAILED / NAME_NOT_RESOLVED) não contam:
o jogo precisa funcionar sem internet, então o que importa é não haver outros erros.
"""
import os
import re
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
QUICK = ['test_mechanics', 'test_flow_new', 'test_modes3', 'test_pause_new', 'test_touch_fight',
         'check_file_new', 'test_kuroz', 'test_lutar', 'test_charsel', 'test_madara']
# (test_dama, test_ademoir, test_pierre, test_dama_dom, test_new4 e test_copy_all (poder do Corvo) foram com os lutadores para dev/arquivo/lutadores/testes)
FULL = QUICK + ['test_trials_all', 'check_zip']
NET = re.compile(r'net::ERR_(TUNNEL_CONNECTION_FAILED|NAME_NOT_RESOLVED|INTERNET_DISCONNECTED|PROXY_CONNECTION_FAILED)')
BAD = [
    re.compile(r'Traceback \(most recent call last\)'),
    re.compile(r'pageerror'),
    re.compile(r'Uncaught'),
    re.compile(r'\b(errors|ERROS|erros)\s*:?\s*\[(?!\])'),
    re.compile(r'falhas: \[(?!\])'),
]


def judge(out, code):
    if code != 0:
        return 'saída %d' % code
    for line in out.splitlines():
        clean = NET.sub('', line)
        if NET.search(line):
            # a linha só tinha erros de rede do sandbox? então ignora
            rest = re.sub(r"'console: Failed to load resource: '", '', clean)
            if not re.search(r"\[\s*'(?!console: Failed to load resource)", rest):
                continue
        for b in BAD:
            if b.search(clean):
                return line.strip()[:160]
    return None


def main():
    args = sys.argv[1:]
    names = FULL if args[:1] == ['completa'] else (args if args else QUICK)
    env = dict(os.environ)
    fails = []
    t0 = time.time()
    for n in names:
        t = time.time()
        try:
            p = subprocess.run([sys.executable, os.path.join(HERE, n + '.py')], cwd=HERE, env=env,
                               capture_output=True, text=True, timeout=600)
            out, code = p.stdout + p.stderr, p.returncode
        except subprocess.TimeoutExpired:
            out, code = 'tempo esgotado', 99
        why = judge(out, code)
        print('%-18s %s  (%ds)%s' % (n, 'FALHOU' if why else 'passou', time.time() - t, ('  ← ' + why) if why else ''),
              flush=True)
        if why:
            fails.append(n)
            with open(os.path.join(os.environ.get('LUTA_LOGS', '/tmp'), 'suite_%s.log' % n), 'w') as f:
                f.write(out)
    print('---\n%d de %d passaram em %ds%s' % (len(names) - len(fails), len(names), time.time() - t0,
                                             ('; logs das falhas em /tmp/suite_<nome>.log' if fails else '')))
    sys.exit(1 if fails else 0)


if __name__ == '__main__':
    main()
