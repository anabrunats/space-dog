"""Nave do jogador."""

import math

import pygame

from config import (AMARELO, COOLDOWN_TIRO, LARANJA, LARGURA, SPRITE_NAVE,
                    VELOCIDADE_NAVE)
from desenho import ampliar_na_faixa, criar_sprite_nave_cachorro, ler_sprite
from projeteis import Projetil


class Nave(pygame.sprite.Sprite):
    """Nave do jogador: sprite em arquivo, move na horizontal e atira."""

    LARGURA_SPRITE = 84
    TAMANHO_MIN = 88            # faixa de tamanho da nave em pixel art
    TAMANHO_MAX = 108

    def __init__(self, x, y):
        super().__init__()
        sprite = ler_sprite(SPRITE_NAVE)
        if sprite is not None:
            self.image = ampliar_na_faixa(sprite, self.TAMANHO_MIN,
                                          self.TAMANHO_MAX, sorteia=False)
        else:
            self.image = criar_sprite_nave_cachorro(self.LARGURA_SPRITE)
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.velocidade = VELOCIDADE_NAVE
        self.ultimo_tiro = 0

    def update(self, teclas):
        dx = 0
        if teclas[pygame.K_LEFT] or teclas[pygame.K_a]:
            dx -= self.velocidade
        if teclas[pygame.K_RIGHT] or teclas[pygame.K_d]:
            dx += self.velocidade

        self.rect.x += dx
        self.rect.left = max(self.rect.left, 0)
        self.rect.right = min(self.rect.right, LARGURA)

    def pode_atirar(self, agora):
        return agora - self.ultimo_tiro >= COOLDOWN_TIRO

    def atirar(self, agora):
        self.ultimo_tiro = agora
        return Projetil(self.rect.centerx, self.rect.top)

    def desenhar_propulsor(self, tela, t):
        """Chama pulsante sob a nave, desenhada antes dos sprites."""
        altura_chama = 14 + int(math.sin(t * 0.4) * 5)
        x, y = self.rect.centerx, self.rect.bottom - 6
        pygame.draw.polygon(tela, LARANJA, [
            (x - 8, y), (x + 8, y), (x, y + altura_chama),
        ])
        pygame.draw.polygon(tela, AMARELO, [
            (x - 4, y), (x + 4, y), (x, y + altura_chama - 6),
        ])
