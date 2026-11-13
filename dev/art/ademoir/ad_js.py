import os
"""Escreve o bloco do Ademoir em js/sprites.js a partir de ad_anims.json (quadros e caixas medidos)."""
import json

T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ad_anims.json')))

# o que cada golpe faz (dano, empurrão...) continua o mesmo de antes; quadros e caixa vêm do desenho
HITS = {
    'jab': "damage: 5, knockback: 70",
    'cross': "damage: 7, knockback: 120, heavy: true",
    'kick': "damage: 10, knockback: 160, heavy: true, launch: true",
    'airKick': "damage: 8, knockback: 120, heavy: true",
    'sweep': "damage: 8, knockback: 110, heavy: true, launch: true, trip: true, low: true",
}
EXTRA = {
    'cross': "lunge: 50, ",
    'kick': "lunge: 90, ",
}
ONESHOT = {'jab', 'cross', 'kick', 'airKick', 'grab', 'sweep', 'rootCast', 'armorCast', 'getup', 'intro', 'jump', 'fall', 'hurt'}
NOTES = {
    'jab': 'estocada (recolhe, estoca, segura, volta)',
    'cross': 'golpe de lado (por cima do ombro até a altura do peito)',
    'kick': 'pancada de cima que crava no chão à frente',
    'airKick': 'cajado de cima para baixo no ar',
    'sweep': 'rasteira com o cajado rente ao chão',
    'rootCast': 'Raiz de Corte: ergue e crava o cajado',
    'armorCast': 'Armadura de Carvalho Sagrado: o cajado brilha, vira raízes que sobem pelo corpo e viram a armadura',
}
NOTES_A = {
    'jab': 'soco reto de manopla',
    'cross': 'gancho largo',
    'kick': 'martelo das manoplas no chão',
    'airKick': 'martelo das manoplas no ar',
    'sweep': 'soco baixo rente ao chão',
    'rootCast': 'Raiz de Corte: soco no chão',
    'armorCast': 'acabou de vestir: pousa firme',
}


def fmt(v):
    return ', '.join(('%g' % x) for x in v)


def anim_js(name, a, notes):
    parts = ['frames: [%s]' % fmt(a['frames'])]
    if len(set(a['durations'])) == 1 and name in ('walk',):
        parts.append('fps: %g' % round(1 / a['durations'][0], 2))
    else:
        parts.append('durations: [%s]' % fmt(a['durations']))
    if name in ONESHOT:
        parts.append('loop: false')
    s = '{ ' + ', '.join(parts)
    if name in EXTRA:
        s += ', ' + EXTRA[name].rstrip(', ')
    if 'release' in a:
        s += ', release: %d' % a['release']
    if name == 'rootCast':
        s += ', root: true'
    if name == 'armorCast' and notes is NOTES:
        s += ', release: %d, armor: true' % (len(a['frames']) - 2)
    hb = a.get('hitbox')
    if hb:
        s += ',\n        hit: { frame: %d, x: %d, y: %d, w: %d, h: %d, %s }' % (
            hb['frame'], hb['x'], hb['y'], hb['w'], hb['h'], HITS[name])
    s += ' }'
    note = notes.get(name)
    return ('      // %s\n' % note if note else '') + '      %s: %s,' % (name, s)


def table_js(t, notes):
    return '\n'.join(anim_js(n, a, notes) for n, a in t.items())


js = '''/*
 * Ademoir (cajado e raízes): desenhado pose a pose num rig de pixel art (ad_rig2.py, ad_forms.py,
 * ad_poses.py, ad_build2.py). A cabeça é a da arte enviada (cabelo vermelho e barba); o corpo, o casaco
 * comprido, os tênis e o cajado de forquilha são do rig, para cada golpe ter vários quadros (preparação,
 * golpe, segura e volta) sem rastro. Quadros 96×64, pés na linha de baixo, corpo centrado em x = 48.
 *
 * A forma de Armadura de Carvalho Sagrado tem folha própria (ademoir_armor3/2/1.png: inteira, rachada
 * e quase quebrando) e animações próprias (armorAnimations): o cajado vira a armadura do corpo todo
 * (elmo com coroa de galhos, viseira com olhos de seiva, ombreiras de casca, peitoral de cerne com a
 * folha sagrada, manoplas, saiote de placas, caneleiras, botas e capa de folhas), ele fica maior e os
 * golpes são com as manoplas. A transformação (armorCast) está na folha base: oito quadros.
 * As caixas dos golpes foram medidas no desenho (ponta do cajado / manopla).
 */
(function () {
  Game.sprites.ademoir = {
    image: 'ademoir',
    armorImages: ['ademoirArmor1', 'ademoirArmor2', 'ademoirArmor3'],
    frameWidth: 96,
    frameHeight: 64,
    anchor: { x: 48, y: 64 },
    headY: 23,
    armorHeadY: 14,
    animations: {
%s
    },
    // forma de armadura: mesmas animações, quadros da folha da armadura
    armorAnimations: {
%s
    },
  };
})();
''' % (table_js(T['base'], NOTES), table_js(T['armor'], NOTES_A))

p = os.environ.get('LUTA_ROOT', '/home/claude/game') + '/js/sprites.js'
s = open(p).read()
i = s.index('/*\n * Ademoir (cajado e raízes)')
j = s.find('/*\n * Dama (xadrez)')
s = s[:i] + js + (('\n' + s[j:]) if j >= 0 else '')
open(p, 'w').write(s)
print(js[:3000])
