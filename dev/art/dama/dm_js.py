import os
"""Escreve o bloco da Dama em js/sprites.js a partir de dm_anims.json (quadros e caixas medidos)."""
import json

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'dm_anims.json')))['anims']

HITS = {
    'jab': "damage: 5, knockback: 70",
    'cross': "damage: 7, knockback: 120, heavy: true",
    'kick': "damage: 10, knockback: 160, heavy: true, launch: true",
    'airKick': "damage: 8, knockback: 120, heavy: true",
    'sweep': "damage: 8, knockback: 110, heavy: true, launch: true, trip: true, low: true",
}
# alcance mínimo (ponta da caixa à frente do centro): o punho/pé desenhado mais um pouco de folga
REACH = {'jab': 21, 'cross': 22, 'kick': 23, 'airKick': 21, 'sweep': 23}
EXTRA = {'cross': "lunge: 50", 'kick': "lunge: 100"}
ONESHOT = {'jab', 'cross', 'kick', 'airKick', 'grab', 'sweep', 'pawnCast', 'knightJump', 'knightDrop', 'knightLand',
           'getup', 'intro', 'jump', 'fall', 'hurt', 'mateHit1', 'mateHit2', 'mateHit3'}
NOTES = {
    'jab': 'soco reto da mão da frente',
    'cross': 'direto de trás (o ombro gira e o braço de trás passa pela frente)',
    'kick': 'chute alto com a perna da frente',
    'airKick': 'voadora',
    'sweep': 'rasteira rente ao chão',
    'pawnCast': 'Peão em Marcha: ergue o peão e crava no chão à frente',
    'knightJump': 'Salto do Cavalo: agacha, salta encolhida com o cavalo brilhando (o L é feito no código)',
    'knightDrop': 'desce pisando',
    'knightLand': 'pisão na casa marcada',
    'superPose': 'XEQUE-MATE: aponta a dama brilhando',
    'mateCall': 'chama a dama gigante',
    'domain': 'Tabuleiro Infinito: o cavalo erguido brilhando',
    'intro': 'joga o cavalo para cima, pega e entra na guarda',
    'win': 'ergue a dama brilhando',
}


def fmt(v):
    return ', '.join(('%g' % x) for x in v)


def anim_js(name, a):
    parts = ['frames: [%s]' % fmt(a['frames'])]
    if name == 'walk':
        parts.append('fps: %g' % round(1 / a['durations'][0], 2))
    else:
        parts.append('durations: [%s]' % fmt(a['durations']))
    if name in ONESHOT:
        parts.append('loop: false')
    if name in EXTRA:
        parts.append(EXTRA[name])
    if 'release' in a:
        parts.append('release: %d' % a['release'])
    if name == 'pawnCast':
        parts.append('pawn: true, muzzle: { x: 18, y: -2 }')
    if name == 'knightJump':
        parts.append('knight: true')
    s = '{ ' + ', '.join(parts)
    hb = a.get('hitbox')
    if hb:
        w = max(hb['w'], REACH[name] - hb['x'])
        # no chão o golpe confere um quadro só (como os outros: o combo emenda logo depois); no ar fica
        # ativo enquanto o pé está esticado
        multi = 'lastFrame: %d, sweep: true, ' % hb['lastFrame'] if name == 'airKick' else ''
        s += ',\n        hit: { frame: %d, %sx: %d, y: %d, w: %d, h: %d, %s }' % (
            hb['frame'], multi, hb['x'] - 2, hb['y'], w + 2, hb['h'], HITS[name])
    s += ' }'
    note = NOTES.get(name)
    return ('      // %s\n' % note if note else '') + '      %s: %s,' % (name, s)


js = '''/*
 * Dama (xadrez): desenhada pose a pose no mesmo rig de pixel art do Ademoir (work/dama: dm_forms.py,
 * dm_poses.py, dm_build.py). Cabelo cacheado volumoso com franja, moletom rosa largo com um
 * tabuleirinho estampado, calça jeans escura e tênis. Os golpes são socos e chutes; as peças de
 * xadrez na mão (peão, cavalo, dama) estão desenhadas nos quadros. Quadros 96×64, pés na linha de
 * baixo, corpo centrado em x = 48. As caixas dos golpes foram medidas no desenho (punho / pé).
 */
(function () {
  Game.sprites.dama = {
    image: 'dama',
    frameWidth: 96,
    frameHeight: 64,
    anchor: { x: 48, y: 64 },
    headY: 22,
    animations: {
%s
    },
  };
})();
''' % '\n'.join(anim_js(n, a) for n, a in T.items())

p = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/js/sprites.js'
s = open(p).read()
i = s.find('/*\n * Dama (xadrez)')
if i >= 0:
    s = s[:i] + js
else:
    s = s.rstrip('\n') + '\n\n' + js
open(p, 'w').write(s)
print(js)
