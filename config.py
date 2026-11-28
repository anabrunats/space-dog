"""Constantes globais de configuracao do Space Dogs.

Reune resolucao, cores, balanceamento, definicao dos niveis e os nomes
dos estados do jogo. Nao depende de nenhum outro modulo do projeto.
"""

import os

# --------------------------------------------------------------------------
# Janela e render
# --------------------------------------------------------------------------
LARGURA = 1280
ALTURA = 720
FPS = 60
SS = 4                       # fator de supersampling dos sprites

# --------------------------------------------------------------------------
# Cores (R, G, B)
# --------------------------------------------------------------------------
PRETO = (8, 9, 18)
AZUL_ESCURO = (18, 20, 40)
BRANCO = (238, 242, 250)
CIANO = (70, 220, 255)
AMARELO = (255, 214, 90)
VERMELHO = (240, 80, 90)
CINZA = (128, 132, 155)
LARANJA = (255, 150, 70)
ROXO = (175, 110, 240)
VERDE = (110, 225, 140)
MARROM = (186, 128, 78)
CREME = (245, 226, 196)
ROSA = (244, 168, 186)

# Tons dos aliens: corpo, pele doente, gosma e o verde acido do chefe
VERDE_ALIEN = (124, 208, 96)
VERDE_DOENTE = (96, 176, 108)
VERDE_LIMAO = (182, 236, 96)
GOSMA = (168, 226, 130)

# Rocha dos meteoros
ROCHA = (152, 142, 134)

# Veu que escurece os fundos: violeta, para nao acinzentar imagens coloridas
VIOLETA_NOITE = (34, 14, 52)

# --------------------------------------------------------------------------
# Planos de fundo das fases: nome sem extensao, lido de PASTA_SPRITES como
# .png ou .jpg. Sem o arquivo, a fase fica so com o fundo estrelado.
# --------------------------------------------------------------------------
PASTA_SPRITES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sprites")
FUNDO_1 = "fundo_1"          # niveis 1 e 2
FUNDO_2 = "fundo_2"          # nivel 3
FUNDO_4 = "fundo_4"          # nivel 4
FUNDO_BOSS = "fundo_boss"    # nivel 5, luta contra o chefe
FUNDO_MENU = "fundo_menu"    # tela inicial

# Sprite do chefe: pixel art com fundo transparente, ampliada sem borrar
SPRITE_BOSS = "boss.png"

# Nave do jogador
SPRITE_NAVE = "nave.png"

# Vaca que desce atirando no jogador
SPRITE_VACA = "vaca.png"

# Inimigo que cai nas fases e enfeita o menu: a vaca roxa
SPRITE_INIMIGO = "vaca_roxa.png"

# Logo do jogo, usada no titulo do menu
SPRITE_LOGO = "logo.png"

# --------------------------------------------------------------------------
# Audio: musica de fundo em loop. Sem o arquivo, o jogo roda em silencio.
# --------------------------------------------------------------------------
PASTA_SONS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sons")
MUSICA_FUNDO = "cyber_core.ogg"
VOLUME_MUSICA = 0.45

# Planetas que caem no lugar das rochas; cada um sorteia um destes
SPRITES_PLANETAS = ("planeta_1.png", "planeta_2.png",
                    "planeta_3.png", "planeta_4.png")

# --------------------------------------------------------------------------
# Balanceamento do jogador
# --------------------------------------------------------------------------
VELOCIDADE_NAVE = 8
VELOCIDADE_PROJETIL = 14
COOLDOWN_TIRO = 220          # milissegundos entre disparos
PONTOS_POR_INIMIGO = 10
PONTOS_POR_VACA = 25
PONTOS_POR_BOSS = 500

# Nome do chefe, usado no nivel 5 e nos textos de meta e vitoria
NOME_BOSS = "General AUAU"

# --------------------------------------------------------------------------
# Configuracao dos 5 niveis
#   spawn      -> intervalo em ms entre inimigos
#   vel_min/max-> faixa de velocidade dos inimigos
#   alvo       -> quantos inimigos abater para concluir o nivel
#   vacas      -> intervalo em ms entre discos voadores (None desliga)
#   max_vacas  -> quantos discos podem ficar na tela ao mesmo tempo
#   meteoros   -> intervalo em ms entre meteoros (None desliga)
#   boss       -> se True, o nivel e uma luta contra o chefe
#   fundo      -> imagem de fundo da fase (FUNDO_*), sobreposta pelas estrelas
#   escurecer  -> veu VIOLETA_NOITE sobre o fundo, 0 (imagem pura) a 255
# --------------------------------------------------------------------------
NIVEIS = [
    {"nome": "Fronteira Desconhecida",    "spawn": 900, "vel_min": 3, "vel_max": 5,
     "alvo": 10, "vacas": 5000, "max_vacas": 1,
     "meteoros": 3200, "boss": False, "cor": CIANO,
     "fundo": FUNDO_1, "escurecer": 95},
    {"nome": "Nebulosa", "spawn": 750, "vel_min": 4, "vel_max": 6,
     "alvo": 15, "vacas": 4200, "max_vacas": 2,
     "meteoros": 2800, "boss": False, "cor": VERDE,
     "fundo": FUNDO_1, "escurecer": 95},
    {"nome": "Corredor do Espaço Profundo",   "spawn": 600, "vel_min": 4, "vel_max": 7,
     "alvo": 20, "vacas": 3400, "max_vacas": 2,
     "meteoros": 2400, "boss": False, "cor": AMARELO,
     "fundo": FUNDO_2, "escurecer": 40},
    {"nome": "Vórtice Hiperespacial",  "spawn": 450, "vel_min": 5, "vel_max": 8,
     "alvo": 25, "vacas": 2600, "max_vacas": 3,
     "meteoros": 1900, "boss": False, "cor": LARANJA,
     "fundo": FUNDO_4, "escurecer": 25},
    {"nome": NOME_BOSS,         "spawn": 1200, "vel_min": 5, "vel_max": 8,
     "alvo": 0, "vacas": 3800, "max_vacas": 2,
     "meteoros": 2600, "boss": True, "cor": VERMELHO,
     "fundo": FUNDO_BOSS, "escurecer": 70},
]
TOTAL_NIVEIS = len(NIVEIS)

# --------------------------------------------------------------------------
# Estados
# --------------------------------------------------------------------------
MENU = "menu"
JOGANDO = "jogando"
TRANSICAO = "transicao"
GAME_OVER = "game_over"
VITORIA = "vitoria"
