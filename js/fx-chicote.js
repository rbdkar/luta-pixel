/*
 * Chicote Escaldante (Madara): água fervente com vapor desenhada quadro a quadro.
 * GERADO por dev/art/chicote/efeito.py exportar — não edite à mão.
 * frames: [x, y, largura, altura, dx, dy] — recorte no atlas e posição (pixels da arte) a partir do canto
 * de cima à esquerda da célula do lutador; divida por density para pixels do jogo.
 * (Game.SKILL_FX: Game.FX já é a tabela de faíscas de js/effects.js)
 */
window.Game = window.Game || {};
Game.SKILL_FX = Game.SKILL_FX || {};
Game.SKILL_FX.chicote = {"density": 1.9, "images": {"madara": "chicoteFx", "sombra": "chicoteFxSombra"}, "frames": [[0, 0, 32, 38, 38, 33], [33, 0, 72, 59, -3, 32], [106, 0, 124, 39, -49, 28], [231, 0, 107, 99, -32, -39], [339, 0, 185, 59, -32, -3], [525, 0, 151, 72, 24, -9], [677, 0, 136, 81, 66, -15], [814, 0, 106, 64, 118, 5], [0, 100, 108, 41, 137, 29], [109, 100, 143, 59, 138, 27], [253, 100, 136, 48, 137, 35], [390, 100, 136, 50, 141, 40], [527, 100, 141, 68, 140, 32]]};
