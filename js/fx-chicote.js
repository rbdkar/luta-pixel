/*
 * Chicote Escaldante (Madara): água fervente com vapor desenhada quadro a quadro.
 * GERADO por dev/art/chicote/efeito.py exportar — não edite à mão.
 * frames: [x, y, largura, altura, dx, dy] — recorte no atlas e posição (pixels da arte) a partir do canto
 * de cima à esquerda da célula do lutador; divida por density para pixels do jogo.
 * (Game.SKILL_FX: Game.FX já é a tabela de faíscas de js/effects.js)
 */
window.Game = window.Game || {};
Game.SKILL_FX = Game.SKILL_FX || {};
Game.SKILL_FX.chicote = {"density": 1.9, "images": {"madara": "chicoteFx", "sombra": "chicoteFxSombra"}, "frames": [[0, 0, 10, 27, 58, 27], [11, 0, 31, 56, 37, -4], [43, 0, 47, 83, 28, -38], [91, 0, 71, 98, 72, -43], [163, 0, 67, 86, 134, -31], [231, 0, 67, 46, 137, 14], [299, 0, 88, 64, 137, -7], [388, 0, 109, 42, 138, 19], [498, 0, 142, 71, 138, -8], [641, 0, 119, 79, 137, -6], [761, 0, 90, 94, 150, -5]]};
