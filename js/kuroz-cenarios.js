/* Gerado por dev/art/kuroz/build_kuroz.py a partir dos manifestos do pacote KUROZ (não edite à mão). */
window.Game = window.Game || {};
Game.KUROZ_SCENERIES = {
 "inferno_vulcanico": {
  "id": "vulcao",
  "name": "Inferno Vulcânico",
  "theme": "vermelho",
  "nativeWidth": 480,
  "nativeHeight": 270,
  "frameCount": 12,
  "fps": 10,
  "frameDurationMs": 100,
  "loopDurationMs": 1200,
  "overscan": 1.05,
  "maxParallaxNativePx": {
   "x": 8,
   "y": 4
  },
  "folder": "inferno_vulcanico",
  "layers": [
   {
    "id": "ceu",
    "animated": false,
    "parallax": 0.04,
    "files": [
     "assets/kuroz/cenarios/inferno_vulcanico/camadas/01_ceu.png"
    ]
   },
   {
    "id": "nuvens",
    "animated": false,
    "parallax": 0.16,
    "driftAmplitudePx": 7,
    "driftPeriodMs": 18000,
    "files": [
     "assets/kuroz/cenarios/inferno_vulcanico/camadas/02_nuvens.png"
    ]
   },
   {
    "id": "vulcao",
    "animated": true,
    "parallax": 0.27,
    "files": [
     "assets/kuroz/cenarios/inferno_vulcanico/camadas/03_vulcao.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "fumaca",
    "animated": true,
    "parallax": 0.27,
    "files": [
     "assets/kuroz/cenarios/inferno_vulcanico/camadas/04_fumaca.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "lava",
    "animated": true,
    "parallax": 0.53,
    "files": [
     "assets/kuroz/cenarios/inferno_vulcanico/camadas/05_lava.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "primeiro_plano",
    "animated": false,
    "parallax": 1,
    "files": [
     "assets/kuroz/cenarios/inferno_vulcanico/camadas/06_primeiro_plano.png"
    ]
   },
   {
    "id": "brasas",
    "animated": true,
    "parallax": 0.7,
    "files": [
     "assets/kuroz/cenarios/inferno_vulcanico/camadas/07_brasas.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   }
  ],
  "fallback": "assets/kuroz/cenarios/inferno_vulcanico/frames_completos/01.png"
 },
 "floresta_ancestral": {
  "id": "floresta",
  "name": "Floresta Ancestral",
  "theme": "verde",
  "nativeWidth": 480,
  "nativeHeight": 270,
  "frameCount": 12,
  "fps": 10,
  "frameDurationMs": 100,
  "loopDurationMs": 1200,
  "overscan": 1.05,
  "maxParallaxNativePx": {
   "x": 8,
   "y": 4
  },
  "folder": "floresta_ancestral",
  "layers": [
   {
    "id": "luz_distante",
    "animated": false,
    "parallax": 0.04,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/01_luz_distante.png"
    ]
   },
   {
    "id": "floresta_distante",
    "animated": false,
    "parallax": 0.2,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/02_floresta_distante.png"
    ]
   },
   {
    "id": "rochas_e_rio",
    "animated": false,
    "parallax": 0.48,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/03_rochas_e_rio.png"
    ]
   },
   {
    "id": "cachoeira",
    "animated": true,
    "parallax": 0.48,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/04_cachoeira.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "reflexos_agua",
    "animated": true,
    "parallax": 0.48,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/05_reflexos_agua.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "primeiro_plano",
    "animated": false,
    "parallax": 0.83,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/06_primeiro_plano.png"
    ]
   },
   {
    "id": "vagalumes",
    "animated": true,
    "parallax": 0.65,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/07_vagalumes.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "folhas",
    "animated": true,
    "parallax": 0.83,
    "files": [
     "assets/kuroz/cenarios/floresta_ancestral/camadas/08_folhas.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   }
  ],
  "fallback": "assets/kuroz/cenarios/floresta_ancestral/frames_completos/01.png"
 },
 "tempestade_arcana": {
  "id": "tempestade",
  "name": "Tempestade Arcana",
  "theme": "roxo",
  "nativeWidth": 480,
  "nativeHeight": 270,
  "frameCount": 12,
  "fps": 2.5,
  "frameDurationMs": 400,
  "loopDurationMs": 4800,
  "overscan": 1.05,
  "maxParallaxNativePx": {
   "x": 5,
   "y": 2
  },
  "folder": "tempestade_arcana",
  "layers": [
   {
    "id": "ceu_nuvens",
    "animated": false,
    "parallax": 0.04,
    "driftAmplitudePx": 2,
    "driftPeriodMs": 14000,
    "files": [
     "assets/kuroz/cenarios/tempestade_arcana/camadas/01_ceu_nuvens.png"
    ]
   },
   {
    "id": "relampagos",
    "animated": true,
    "parallax": 0.04,
    "driftAmplitudePx": 2,
    "driftPeriodMs": 14000,
    "files": [
     "assets/kuroz/cenarios/tempestade_arcana/camadas/02_relampagos.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "montanhas",
    "animated": false,
    "parallax": 0.18,
    "files": [
     "assets/kuroz/cenarios/tempestade_arcana/camadas/03_montanhas.png"
    ]
   },
   {
    "id": "colinas",
    "animated": false,
    "parallax": 0.4,
    "files": [
     "assets/kuroz/cenarios/tempestade_arcana/camadas/04_colinas.png"
    ]
   },
   {
    "id": "arbustos",
    "animated": false,
    "parallax": 0.8,
    "files": [
     "assets/kuroz/cenarios/tempestade_arcana/camadas/05_arbustos.png"
    ]
   }
  ],
  "fallback": "assets/kuroz/cenarios/tempestade_arcana/frames_completos/01.png"
 },
 "terras_aridas": {
  "id": "terras_aridas",
  "name": "Terras Áridas",
  "theme": "marrom",
  "nativeWidth": 480,
  "nativeHeight": 270,
  "frameCount": 12,
  "fps": 10,
  "frameDurationMs": 100,
  "loopDurationMs": 1200,
  "overscan": 1.05,
  "maxParallaxNativePx": {
   "x": 4,
   "y": 2
  },
  "revision": 2,
  "folder": "terras_aridas",
  "layers": [
   {
    "id": "ceu_nuvens",
    "animated": false,
    "parallax": 0.04,
    "driftAmplitudePx": 8,
    "driftPeriodMs": 6000,
    "files": [
     "assets/kuroz/cenarios/terras_aridas/camadas/01_ceu_nuvens.png"
    ]
   },
   {
    "id": "montanhas",
    "animated": false,
    "parallax": 0.16,
    "files": [
     "assets/kuroz/cenarios/terras_aridas/camadas/02_montanhas.png"
    ]
   },
   {
    "id": "vale_rochas",
    "animated": false,
    "parallax": 0.38,
    "files": [
     "assets/kuroz/cenarios/terras_aridas/camadas/03_vale_rochas.png"
    ]
   },
   {
    "id": "primeiro_plano",
    "animated": false,
    "parallax": 0.8,
    "files": [
     "assets/kuroz/cenarios/terras_aridas/camadas/04_primeiro_plano.png"
    ]
   },
   {
    "id": "poeira",
    "animated": true,
    "parallax": 0.55,
    "particleLayer": true,
    "files": [
     "assets/kuroz/cenarios/terras_aridas/camadas/05_poeira.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   }
  ],
  "fallback": "assets/kuroz/cenarios/terras_aridas/frames_completos/01.png"
 },
 "reino_glacial": {
  "id": "reino_glacial",
  "name": "Reino Glacial",
  "theme": "azul",
  "nativeWidth": 480,
  "nativeHeight": 270,
  "frameCount": 12,
  "fps": 4,
  "frameDurationMs": 250,
  "loopDurationMs": 3000,
  "overscan": 1.03,
  "maxParallaxNativePx": {
   "x": 2,
   "y": 1
  },
  "folder": "reino_glacial",
  "layers": [
   {
    "id": "ceu_aurora",
    "animated": true,
    "parallax": 0.04,
    "files": [
     "assets/kuroz/cenarios/reino_glacial/camadas/01_ceu_aurora.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   },
   {
    "id": "montanhas_lago",
    "animated": false,
    "parallax": 0.14,
    "files": [
     "assets/kuroz/cenarios/reino_glacial/camadas/02_montanhas_lago.png"
    ]
   },
   {
    "id": "rochas_neve",
    "animated": false,
    "parallax": 0.42,
    "files": [
     "assets/kuroz/cenarios/reino_glacial/camadas/03_rochas_neve.png"
    ]
   },
   {
    "id": "vento",
    "animated": true,
    "parallax": 0.0,
    "particleLayer": true,
    "files": [
     "assets/kuroz/cenarios/reino_glacial/camadas/04_vento.png"
    ],
    "sheet": {
     "frames": 12,
     "cols": 4,
     "w": 480,
     "h": 270
    }
   }
  ],
  "fallback": "assets/kuroz/cenarios/reino_glacial/frames_completos/01.png"
 }
};
Game.KUROZ_MENU = {"temas": ["vermelho", "verde", "roxo", "marrom", "azul"], "ordem": [{"id": "lutar", "texto": "LUTAR", "normal": "botao_lutar_normal.png", "selecionado": "botao_lutar_selecionado.png"}, {"id": "torneio", "texto": "TORNEIO", "normal": "botao_torneio_normal.png", "selecionado": "botao_torneio_selecionado.png"}, {"id": "sobrevivencia", "texto": "SOBREVIVÊNCIA", "normal": "botao_sobrevivencia_normal.png", "selecionado": "botao_sobrevivencia_selecionado.png"}, {"id": "caos", "texto": "CAOS", "normal": "botao_caos_normal.png", "selecionado": "botao_caos_selecionado.png"}, {"id": "desafios", "texto": "DESAFIOS", "normal": "botao_desafios_normal.png", "selecionado": "botao_desafios_selecionado.png"}, {"id": "treino", "texto": "TREINO", "normal": "botao_treino_normal.png", "selecionado": "botao_treino_selecionado.png"}, {"id": "configuracoes", "texto": "CONFIGURAÇÕES", "normal": "botao_configuracoes_normal.png", "selecionado": "botao_configuracoes_selecionado.png"}, {"id": "sair", "texto": "SAIR", "normal": "botao_sair_normal.png", "selecionado": "botao_sair_selecionado.png"}], "arquivos": {"barra_comandos.png": [916, 66], "barra_comandos_sem_texto.png": [916, 66], "botao_caos_normal.png": [657, 93], "botao_caos_selecionado.png": [657, 93], "botao_configuracoes_normal.png": [657, 93], "botao_configuracoes_selecionado.png": [657, 93], "botao_desafios_normal.png": [657, 93], "botao_desafios_selecionado.png": [657, 93], "botao_lutar_normal.png": [657, 93], "botao_lutar_selecionado.png": [657, 93], "botao_normal_sem_texto.png": [657, 93], "botao_sair_normal.png": [657, 93], "botao_sair_selecionado.png": [657, 93], "botao_selecionado_sem_texto.png": [657, 93], "botao_sobrevivencia_normal.png": [657, 93], "botao_sobrevivencia_selecionado.png": [657, 93], "botao_torneio_normal.png": [657, 93], "botao_torneio_selecionado.png": [657, 93], "botao_treino_normal.png": [657, 93], "botao_treino_selecionado.png": [657, 93], "filete_decorativo.png": [100, 8], "logo_kuroz.png": [762, 309], "moldura_externa.png": [1446, 1088], "placa_menu_principal.png": [370, 55], "placa_titulo_sem_texto.png": [370, 55], "tecla_baixo.png": [73, 69], "tecla_cima.png": [72, 69], "tecla_enter.png": [152, 59], "tecla_esc.png": [152, 60]}, "padrao": "vermelho", "associacoes": {"vermelho": "inferno_vulcanico", "verde": "floresta_ancestral", "roxo": "tempestade_arcana", "marrom": "terras_aridas", "azul": "reino_glacial"}};
