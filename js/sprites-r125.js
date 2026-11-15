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
// --- gelida ---
Game.REPAGINADOS.gelida = {"image": "gelidaR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20.0, "y": 36}};
Object.assign(Game.sprites.gelida, Game.REPAGINADOS.gelida);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'gelida') ch.portrait = {"frame": 0, "x": 11, "y": 2, "size": 18};
// --- fim gelida ---
// --- trovao ---
Game.REPAGINADOS.trovao = {"image": "trovaoR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20.0, "y": 36}};
Object.assign(Game.sprites.trovao, Game.REPAGINADOS.trovao);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'trovao') ch.portrait = {"frame": 0, "x": 11, "y": 0, "size": 18};
// --- fim trovao ---
// --- ampulheta ---
Game.REPAGINADOS.ampulheta = {"image": "ampulhetaR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20.0, "y": 36}};
Object.assign(Game.sprites.ampulheta, Game.REPAGINADOS.ampulheta);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'ampulheta') ch.portrait = {"frame": 0, "x": 11, "y": 1, "size": 18};
// --- fim ampulheta ---
// --- orbita ---
Game.REPAGINADOS.orbita = {"image": "orbitaR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20.0, "y": 36}};
Object.assign(Game.sprites.orbita, Game.REPAGINADOS.orbita);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'orbita') ch.portrait = {"frame": 0, "x": 11, "y": 0, "size": 18};
// --- fim orbita ---
// --- marionete ---
Game.REPAGINADOS.marionete = {"image": "marioneteR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20.0, "y": 36}};
Object.assign(Game.sprites.marionete, Game.REPAGINADOS.marionete);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'marionete') ch.portrait = {"frame": 0, "x": 13, "y": 0, "size": 18};
// --- fim marionete ---
// --- pavio ---
Game.REPAGINADOS.pavio = {"image": "pavioR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20.0, "y": 36}};
Object.assign(Game.sprites.pavio, Game.REPAGINADOS.pavio);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'pavio') ch.portrait = {"frame": 0, "x": 14, "y": 2, "size": 18};
// --- fim pavio ---
// --- brasa ---
Game.REPAGINADOS.brasa = {"image": "brasaR", "density": 1.25, "frameWidth": 40, "anchor": {"x": 20, "y": 36}};
Object.assign(Game.sprites.brasa, Game.REPAGINADOS.brasa);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'brasa') ch.portrait = {"frame": 0, "x": 11, "y": 2, "size": 20};
// --- fim brasa ---
// --- npc ---
Game.REPAGINADOS.npc = {"image": "npcR", "density": 1.25, "frameWidth": 52, "frameHeight": 44, "anchor": {"x": 26, "y": 44}};
Object.assign(Game.sprites.npc, Game.REPAGINADOS.npc);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'npc') ch.portrait = {"frame": 0, "x": 20, "y": 7, "size": 18};
// --- fim npc ---
// --- welder ---
Game.REPAGINADOS.welder = {"image": "welderR", "density": 1.25, "frameWidth": 52, "frameHeight": 44, "anchor": {"x": 26, "y": 44}};
Object.assign(Game.sprites.welder, Game.REPAGINADOS.welder);
for (const ch of Object.values(Game.characters)) if (ch.sprite === 'welder') ch.portrait = {"frame": 0, "x": 20, "y": 7, "size": 18};
// --- fim welder ---
// --- corvo ---
Game.REPAGINADOS.corvo = {"image": "corvoR", "density": 1.25};
Object.assign(Game.sprites.corvo, Game.REPAGINADOS.corvo);
// --- fim corvo ---
