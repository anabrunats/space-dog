"""Tiros do jogo: projetil da nave e tiro do boss."""

import pygame

from config import ALTURA, AMARELO, BRANCO, ROXO, SS, VELOCIDADE_PROJETIL


class Projetil(pygame.sprite.Sprite):
    """Tiro do jogador: sobe na tela e some ao sair."""

    def __init__(self, x, y):
        super().__init__()
        base = pygame.Surface((6 * SS, 20 * SS), pygame.SRCALPHA)
        pygame.draw.ellipse(base, AMARELO, base.get_rect())
        pygame.draw.ellipse(base, BRANCO, base.get_rect().inflate(-4 * SS, -10 * SS))
        self.image = pygame.transform.smoothscale(base, (6, 20))
        self.rect = self.image.get_rect(center=(x, y))
        self.velocidade = VELOCIDADE_PROJETIL

    def update(self):
        self.rect.y -= self.velocidade
        # Libera memoria: sprite se remove de todos os grupos
        if self.rect.bottom < 0:
            self.kill()


class TiroInimigo(pygame.sprite.Sprite):
    """Tiro que desce na tela: roxo no boss, verde nos discos das vacas."""

    def __init__(self, x, y, velocidade=7, cor=ROXO):
        super().__init__()
        # Nucleo claro derivado da cor externa, para o tiro brilhar no centro
        nucleo = tuple(min(255, int(c + (255 - c) * 0.7)) for c in cor)
        base = pygame.Surface((14 * SS, 22 * SS), pygame.SRCALPHA)
        pygame.draw.ellipse(base, cor, base.get_rect())
        pygame.draw.ellipse(base, nucleo,
                            base.get_rect().inflate(-8 * SS, -12 * SS))
        self.image = pygame.transform.smoothscale(base, (14, 22))
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.velocidade = velocidade

    def update(self):
        self.rect.y += self.velocidade
        if self.rect.top > ALTURA:
            self.kill()
