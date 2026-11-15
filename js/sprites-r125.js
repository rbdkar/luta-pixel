/*
 * Lutadores repaginados: o mesmo desenho e as mesmas poses, com 25% a mais de resolução
 * (densidade 1,25: cada pixel do jogo tem 1,25 pixel de arte).
 * GERADO por dev/art/r125/build_r125.py — não edite à mão.
 *
 * A folha nova usa os mesmos índices de quadro da original, então animações, tempos, caixas
 * de golpe e retratos de sprites.js/characters.js continuam valendo; aqui só se troca a imagem
 * (e, se o quadro mudou de tamanho, o quadro, a âncora e o retrato). Carregado depois de characters.js.
 * Para voltar ao desenho antigo de um lutador, apague o bloco dele.
 */
window.Game = window.Game || {};
Game.REPAGINADOS = Game.REPAGINADOS || {};
// --- dama ---
Game.REPAGINADOS.dama = {"image": "damaR", "density": 1.25};
Object.assign(Game.sprites.dama, Game.REPAGINADOS.dama);
// --- fim dama ---
// --- hood ---
Game.REPAGINADOS.hood = {"image": "hoodR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20, "y": 36}};
Object.assign(Game.sprites.hood, Game.REPAGINADOS.hood);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'hood') ch.portrait = {"frame": 0, "x": 11, "y": 2, "size": 20};
// --- fim hood ---
// --- ademoir ---
Game.REPAGINADOS.ademoir = {"image": "ademoirR", "armorImages": ["ademoirArmor1R", "ademoirArmor2R", "ademoirArmor3R"], "density": 1.25};
Object.assign(Game.sprites.ademoir, Game.REPAGINADOS.ademoir);
// --- fim ademoir ---
