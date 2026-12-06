"""Gera css/fonts.css com as fontes de assets/fonts embutidas em base64.

Por que embutir: abrindo o index.html direto do disco (file://), alguns navegadores bloqueiam
fontes em outra pasta. Em base64 dentro do CSS a fonte sempre carrega, sem internet.
Fontes (licença SIL OFL 1.1, textos em assets/fonts/OFL-*.txt), baixadas dos pacotes npm
@fontsource/jersey-10, @fontsource/pixelify-sans e @fontsource/jacquard-24 (subconjunto latin: tem ç ã õ é ê í ó ú à).

  python3 dev/tools/fonts_embed.py
"""
import base64
import os

ROOT = os.environ.get('LUTA_ROOT') or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FACES = [
    ('Jersey 10', 400, 'jersey-10-latin-400-normal.woff2'),
    ('Pixelify Sans', 400, 'pixelify-sans-latin-400-normal.woff2'),
    ('Pixelify Sans', 600, 'pixelify-sans-latin-600-normal.woff2'),
    # títulos góticos da interface (nome do jogo e dos lutadores): @fontsource/jacquard-24, OFL 1.1
    ('Jacquard 24', 400, 'jacquard-24-latin-400-normal.woff2'),
    # textos do menu KUROZ sobre os botões sem texto (mesma letra dos botões prontos): @fontsource/cinzel, OFL 1.1
    ('Cinzel', 700, 'cinzel-latin-700-normal.woff2'),
]
out = ['/* GERADO por dev/tools/fonts_embed.py — não edite à mão. Fontes OFL 1.1 (assets/fonts/OFL-*.txt). */']
for family, weight, name in FACES:
    data = base64.b64encode(open(os.path.join(ROOT, 'assets', 'fonts', name), 'rb').read()).decode()
    out.append('@font-face{font-family:"%s";font-style:normal;font-weight:%d;font-display:block;'
               'src:url(data:font/woff2;base64,%s) format("woff2")}' % (family, weight, data))
open(os.path.join(ROOT, 'css', 'fonts.css'), 'w').write('\n'.join(out) + '\n')
print('css/fonts.css', sum(len(x) for x in out), 'bytes')
