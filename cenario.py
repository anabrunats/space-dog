"""Elementos decorativos de fundo: estrelas, imagem das fases e aliens do menu."""

import functools
import math
import os
import random

import pygame

from config import (ALTURA, GOSMA, LARGURA, PASTA_SPRITES, VERDE,
                    VERDE_ALIEN, VERDE_DOENTE, VERDE_LIMAO, VIOLETA_NOITE)
from desenho import ampliar_na_faixa, criar_sprite_alien, ler_sprite

EXTENSOES_FUNDO = (".png", ".jpg", ".jpeg")


@functools.lru_cache(maxsize=None)
def carregar_fundo(nome, escurecer=0):
    """Imagem de fundo da fase cobrindo a tela inteira, cortada no centro.

    Procura `nome` com cada extensao de EXTENSOES_FUNDO em PASTA_SPRITES.
    `escurecer` (0-255) pinta um veu escuro por cima, para os sprites e o
    HUD continuarem legiveis em imagens claras. Le o arquivo uma unica vez;
    devolve None se nao encontrar.
    """
    for ext in EXTENSOES_FUNDO:
        caminho = os.path.join(PASTA_SPRITES, nome + ext)
        if os.path.isfile(caminho):
            break
    else:
        print(f"[fundos] {nome} nao encontrado em {PASTA_SPRITES}, "
              "usando so as estrelas")
        return None

    img = pygame.image.load(caminho).convert()
    w, h = img.get_size()
    # Escala para cobrir a tela sem distorcer; a sobra e cortada no centro.
    # scale (vizinho mais proximo) em vez de smoothscale: pixel art nitida.
    escala = max(LARGURA / w, ALTURA / h)
    img = pygame.transform.scale(
        img, (max(LARGURA, round(w * escala)), max(ALTURA, round(h * escala))))
    fundo = pygame.Surface((LARGURA, ALTURA)).convert()
    fundo.blit(img, ((LARGURA - img.get_width()) // 2,
                     (ALTURA - img.get_height()) // 2))

    if escurecer:
        veu = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        veu.fill((*VIOLETA_NOITE, escurecer))
        fundo.blit(veu, (0, 0))
    return fundo


class Estrelas:
    """Fundo estrelado com tres camadas de parallax e brilho pulsante."""

    def __init__(self, quantidade=190):
        self.estrelas = []
        for _ in range(quantidade):
            camada = random.choice((1, 2, 3))
            self.estrelas.append({
                "x": random.randrange(LARGURA),
                "y": random.randrange(ALTURA),
                "vel": camada * 0.35,
                "raio": 1 if camada < 3 else 2,
                "brilho": 70 + camada * 45,
                "fase": random.uniform(0, math.tau),
            })
        self.t = 0

    def update(self):
        self.t += 1
        for e in self.estrelas:
            e["y"] += e["vel"]
            if e["y"] > ALTURA:
                e["y"] = -2
                e["x"] = random.randrange(LARGURA)

    def desenhar(self, tela):
        for e in self.estrelas:
            pulso = math.sin(self.t * 0.02 + e["fase"]) * 25
            v = max(40, min(255, int(e["brilho"] + pulso)))
            pygame.draw.circle(tela, (v, v, min(255, v + 20)),
                               (int(e["x"]), int(e["y"])), e["raio"])


class AlienDeco:
    """Alien decorativo do menu: atravessa a tela flutuando em onda."""

    CORES = ((VERDE_ALIEN, GOSMA), (VERDE_LIMAO, GOSMA), (VERDE_DOENTE, GOSMA),
             (VERDE, GOSMA), (GOSMA, VERDE_LIMAO), (VERDE_ALIEN, VERDE_LIMAO))

    def __init__(self):
        self.reiniciar(inicial=True)

    def reiniciar(self, inicial=False):
        from inimigos import _inimigo_nativo

        nativo = _inimigo_nativo()
        if nativo is not None:
            base = ampliar_na_faixa(nativo, 70, 140)
        else:
            tamanho = random.randint(70, 140)
            corpo, detalhe = random.choice(self.CORES)
            base = criar_sprite_alien(tamanho, corpo, detalhe)

        self.direita = random.choice((True, False))
        self.image = base if self.direita else pygame.transform.flip(base, True, False)
        # Inclinacao leve: parece que flutua a deriva
        self.image = pygame.transform.rotate(self.image, random.uniform(-14, 14))

        self.vel = random.uniform(0.7, 2.2) * (1 if self.direita else -1)
        largura_img = self.image.get_width()
        if inicial:
            self.x = random.randrange(-100, LARGURA)
        else:
            self.x = -largura_img - 10 if self.direita else LARGURA + 10
        self.base_y = random.randrange(60, ALTURA - 150)
        self.y = self.base_y

        self.amplitude = random.uniform(8, 26)
        self.fase = random.uniform(0, math.tau)
        self.freq = random.uniform(0.008, 0.025)
        self.t = 0

    def update(self):
        self.x += self.vel
        self.t += 1
        self.y = self.base_y + math.sin(self.t * self.freq + self.fase) * self.amplitude

        fora_dir = self.vel > 0 and self.x > LARGURA + 20
        fora_esq = self.vel < 0 and self.x < -self.image.get_width() - 20
        if fora_dir or fora_esq:
            self.reiniciar()

    def desenhar(self, tela):
        tela.blit(self.image, (int(self.x), int(self.y)))
