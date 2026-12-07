/*
 * Configurações do jogador, salvas no navegador (se ele deixar; senão valem até fechar a página).
 *
 *   Game.Settings.get('musicVolume')          lê (com o valor padrão se nunca foi mudado)
 *   Game.Settings.set('musicVolume', 0.5)     muda, salva e avisa quem estiver ouvindo
 *   Game.Settings.on('musicVolume', fn)       fn(valor) a cada mudança (devolve a função que desliga)
 *   Game.Settings.on('*', fn)                 fn(chave, valor) para qualquer mudança
 *   Game.Settings.reset()                     volta tudo ao padrão
 *
 * Todos os sistemas (áudio, CPU, regras da luta, tela) leem daqui, e a tela de Configurações só
 * escreve aqui: assim nenhum botão de configuração fica sem efeito.
 */
window.Game = window.Game || {};

Game.Settings = (() => {
  const KEY = 'lutaPixel.settings';
  const DEFAULTS = {
    masterVolume: 0.9,   // 0–1
    musicVolume: 0.6,    // 0–1
    sfxVolume: 0.9,      // 0–1 (golpes, impactos, poderes)
    uiVolume: 0.8,       // 0–1 (menus)
    difficulty: 'normal', // nível da CPU: 'easy' | 'normal' | 'hard' (os modos podem oferecer mais)
    roundsToWin: 2,      // rounds para vencer a luta
    roundTime: 60,       // segundos por round (0 = sem tempo)
    screenShake: true,   // tremor de tela nos impactos
    flashes: true,       // clarões de tela (super, K.O.)
    hitboxes: false,     // mostra as caixas de golpe e de corpo (treino / depuração)
    // KUROZ: interface e fundo animado dos menus
    uiTheme: 'vermelho',          // vermelho | verde | roxo | marrom | azul
    scenery: 'inferno_vulcanico', // cenário escolhido (quando não está associado ao tema)
    linkScenery: true,            // o tema escolhe o cenário
    bgAnimated: null,             // null = segue as animações (abaixo)
    motion: true,                 // animações e transições completas; false = reduzidas (escolha do jogador:
                                  // a opção "menos movimento" do sistema não desliga mais as transições)
    bgParallax: true,
    bgParticles: true,
    muted: false,                 // som desligado
    musicOn: true,                // música ligada
  };
  let data = Object.assign({}, DEFAULTS);
  try {
    const raw = window.localStorage.getItem(KEY);
    if (raw) Object.assign(data, JSON.parse(raw));
  } catch (err) {
    // sem armazenamento: segue com os padrões
  }
  const subs = {};
  const save = () => {
    try {
      window.localStorage.setItem(KEY, JSON.stringify(data));
    } catch (err) {
      // sem armazenamento
    }
  };
  const notify = (key, value) => {
    for (const fn of subs[key] || []) fn(value);
    for (const fn of subs['*'] || []) fn(key, value);
  };
  return {
    DEFAULTS,
    get(key) {
      return key in data ? data[key] : DEFAULTS[key];
    },
    set(key, value) {
      if (data[key] === value) return;
      data[key] = value;
      save();
      notify(key, value);
    },
    on(key, fn) {
      (subs[key] = subs[key] || []).push(fn);
      return () => {
        subs[key] = (subs[key] || []).filter((f) => f !== fn);
      };
    },
    all() {
      return Object.assign({}, DEFAULTS, data);
    },
    reset() {
      data = Object.assign({}, DEFAULTS);
      save();
      for (const k of Object.keys(DEFAULTS)) notify(k, data[k]);
    },
  };
})();
