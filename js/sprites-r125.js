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
// --- npc ---
Game.REPAGINADOS.npc = {"image": "npcR", "density": 1.25, "frameWidth": 52, "frameHeight": 44, "anchor": {"x": 26, "y": 44}};
Object.assign(Game.sprites.npc, Game.REPAGINADOS.npc);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'npc') ch.portrait = {"frame": 0, "x": 18, "y": 5, "size": 20};
// --- fim npc ---
