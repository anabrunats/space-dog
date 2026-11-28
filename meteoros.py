"""Meteoros: obstaculos indestrutiveis que so podem ser desviados.

Na tela aparecem como planetas em pixel art (SPRITES_PLANETAS); sem os
arquivos, voltam a ser rochas desenhadas em codigo. Ficam num grupo
separado dos inimigos: tiro nao machuca, nao vale ponto e nao conta para o
alvo da fase. Encostar neles e game over.
"""

import functools
import math
import random

import pygame

from config import ALTURA, AMARELO, LARANJA, LARGURA, SPRITES_PLANETAS
from desenho import ampliar_pixel_art, criar_sprite_meteoro, ler_sprite


@functools.lru_cache(maxsize=None)
def _planetas():
    """Planetas em resolucao nativa, lidos do disco uma unica vez."""
    return tuple(img for img in map(ler_sprite, SPRITES_PLANETAS)
                 if img is not None)


class Meteoro(pygame.sprite.Sprite):
    """Planeta que despenca na diagonal; o tiro do jogador ricocheteia.

    Cada um sorteia planeta, tamanho e deriva, entao dois nunca caem igual.
    Some sozinho ao sair pela parte de baixo da tela.
    """

    PASSO_ANGULO = 8         # graus por quadro no cache de rotacao
    TAMANHO_MIN = 46
    TAMANHO_MAX = 92

    def __init__(self, vel_min, vel_max):
        super().__init__()
        planetas = _planetas()
        if planetas:
            # Fator inteiro: pixels quadrados e nitidos antes de girar
            nativo = random.choice(planetas)
            lado = max(nativo.get_size())
            fatores = [f for f in range(1, 9)
                       if self.TAMANHO_MIN <= lado * f <= self.TAMANHO_MAX]
            fator = random.choice(fatores or [max(1, round(self.TAMANHO_MAX / lado))])
            self.base = ampliar_pixel_art(nativo, fator)
            tamanho = max(self.base.get_size())
        else:
            tamanho = random.randint(self.TAMANHO_MIN, self.TAMANHO_MAX)
            self.base = criar_sprite_meteoro(tamanho)

        self._cache = {}
        self.angulo = random.uniform(0, 360)
        # Grande gira devagar, pequeno gira rapido
        peso = tamanho / self.TAMANHO_MAX
        self.giro = random.choice((-1, 1)) * random.uniform(0.5, 2.2) / peso

        meia = tamanho // 2
        x = random.randint(meia, LARGURA - meia)
        self.image, self.mask = self._quadro()
        self.rect = self.image.get_rect(center=(x, -tamanho))

        # Meteoro cai mais rapido que os aliens da mesma fase
        self.velocidade = random.uniform(vel_min + 1.5, vel_max + 3.0)
        self.deriva = random.uniform(-2.0, 2.0)
        self._x = float(x)
        self._y = float(-tamanho)

    def _quadro(self):
        """Imagem e mascara do angulo atual, com cache por passo de 8 graus."""
        passos = 360 // self.PASSO_ANGULO
        chave = int(self.angulo / self.PASSO_ANGULO) % passos
        if chave not in self._cache:
            img = pygame.transform.rotate(self.base, chave * self.PASSO_ANGULO)
            self._cache[chave] = (img, pygame.mask.from_surface(img))
        return self._cache[chave]

    def update(self):
        self.angulo = (self.angulo + self.giro) % 360
        self.image, self.mask = self._quadro()

        self._x += self.deriva
        self._y += self.velocidade

        # Bate na lateral e volta, em vez de sumir pela borda
        meia = self.rect.width // 2
        if self._x <= meia or self._x >= LARGURA - meia:
            self.deriva *= -1
            self._x = min(max(self._x, meia), LARGURA - meia)

        self.rect = self.image.get_rect(center=(int(self._x), int(self._y)))

        if self.rect.top > ALTURA:
            self.kill()


class Faisca(pygame.sprite.Sprite):
    """Estalo curto onde o tiro bateu no planeta.

    Serve de aviso visual: o tiro sumiu, mas o planeta continua inteiro.
    """

    DURACAO = 10

    def __init__(self, x, y):
        super().__init__()
        self.t = 0
        self.pos = (x, y)
        self._desenhar()

    def _desenhar(self):
        raio = 6 + self.t * 2
        d = raio * 2 + 4
        alpha = max(0, 230 - self.t * 23)
        self.image = pygame.Surface((d, d), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (*LARANJA, alpha), (d // 2, d // 2), raio, 2)
        pygame.draw.circle(self.image, (*AMARELO, alpha), (d // 2, d // 2),
                           max(1, raio // 2), 2)
        self.rect = self.image.get_rect(center=self.pos)

    def update(self):
        self.t += 1
        if self.t >= self.DURACAO:
            self.kill()
            return
        self._desenhar()
