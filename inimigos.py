"""Inimigos: aliens que caem, discos das vacas e o chefe do nivel 5."""

import functools
import math
import random

import pygame

from config import (ALTURA, GOSMA, LARGURA, SPRITE_BOSS, SPRITE_INIMIGO,
                    SPRITE_VACA, VERDE, VERDE_ALIEN, VERDE_DOENTE,
                    VERDE_LIMAO)
from desenho import (ampliar_na_faixa, ampliar_pixel_art, criar_nave_da_vaca,
                     criar_sprite_alien, criar_sprite_boss_alien,
                     criar_sprite_vaca_nave, ler_sprite)
from projeteis import TiroInimigo


@functools.lru_cache(maxsize=None)
def _inimigo_nativo():
    """Pixel art do inimigo que cai, lida do disco uma unica vez."""
    return ler_sprite(SPRITE_INIMIGO)


@functools.lru_cache(maxsize=None)
def _vaca_nativa():
    """Pixel art da vaca que atira, lida do disco uma unica vez."""
    return ler_sprite(SPRITE_VACA)


class Inimigo(pygame.sprite.Sprite):
    """Vaca roxa que cai; sprite em arquivo ou alien desenhado em codigo."""

    CORES = ((VERDE_ALIEN, GOSMA), (VERDE_LIMAO, GOSMA), (VERDE_DOENTE, GOSMA),
             (VERDE, GOSMA), (GOSMA, VERDE_LIMAO), (VERDE_ALIEN, VERDE_LIMAO))
    PASSO_ANGULO = 6         # graus por quadro no cache de rotacao
    TAMANHO_MIN = 64
    TAMANHO_MAX = 100

    def __init__(self, vel_min, vel_max):
        super().__init__()
        nativo = _inimigo_nativo()
        if nativo is not None:
            base = ampliar_na_faixa(nativo, self.TAMANHO_MIN, self.TAMANHO_MAX)
            tamanho = max(base.get_size())
            # Bicho em pe: cai de pe, so balancando; girar deixaria de cabeca
            # para baixo o tempo todo
            em_pe = True
        else:
            tamanho = random.randint(self.TAMANHO_MIN, self.TAMANHO_MAX)
            corpo, detalhe = random.choice(self.CORES)
            base = criar_sprite_alien(tamanho, corpo, detalhe)
            em_pe = False
        if random.random() < 0.5:
            base = pygame.transform.flip(base, True, False)

        self.base = base
        self._cache = {}
        self.balanco = em_pe
        if em_pe:
            # Vai e volta num arco pequeno, como quem desce flutuando
            self.angulo = random.uniform(-10, 10)
            self.giro = random.choice((-1, 1)) * random.uniform(0.2, 0.5)
        else:
            self.angulo = random.uniform(0, 360)
            self.giro = random.choice((-1, 1)) * random.uniform(0.4, 1.6)

        meia = tamanho // 2
        x = random.randint(meia, LARGURA - meia)
        self.image, self.mask = self._quadro()
        self.rect = self.image.get_rect(center=(x, -tamanho))
        self.velocidade = random.randint(vel_min, vel_max)
        self.deriva = random.uniform(-1.2, 1.2)
        self._x = float(x)

    def _quadro(self):
        """Imagem e mascara do angulo atual, com cache por passo de 6 graus."""
        passos = 360 // self.PASSO_ANGULO
        chave = round(self.angulo / self.PASSO_ANGULO) % passos
        if chave not in self._cache:
            img = pygame.transform.rotate(self.base, chave * self.PASSO_ANGULO)
            self._cache[chave] = (img, pygame.mask.from_surface(img))
        return self._cache[chave]

    def update(self):
        if self.balanco:
            self.angulo += self.giro
            if abs(self.angulo) >= 12:
                self.giro *= -1
        else:
            self.angulo = (self.angulo + self.giro) % 360
        y = self.rect.centery
        self.image, self.mask = self._quadro()

        self._x += self.deriva
        self.rect = self.image.get_rect(center=(int(self._x), y + self.velocidade))

        if self.rect.top > ALTURA:
            self.kill()


class VacaNave(pygame.sprite.Sprite):
    """Vaca espacial que desce, flutua de lado e atira no jogador.

    Diferente dos aliens, nao sai da tela sozinha: fica na faixa superior
    metralhando o jogador ate levar VIDA_MAX tiros. Vale mais pontos.
    """

    VIDA_MAX = 3
    COOLDOWN_TIRO_VACA = 1500
    LARGURA_MIN = 96
    LARGURA_MAX = 140

    def __init__(self):
        super().__init__()
        nativa = _vaca_nativa()
        if nativa is not None:
            # Vaca dentro do disco, tudo no mesmo tamanho de pixel
            self.image_base = ampliar_na_faixa(criar_nave_da_vaca(nativa),
                                               self.LARGURA_MIN,
                                               self.LARGURA_MAX, sorteia=False)
        else:
            self.image_base = criar_sprite_vaca_nave(
                random.randint(self.LARGURA_MIN, self.LARGURA_MAX))
        largura = self.image_base.get_width()

        # Copia clareada, exibida por alguns quadros quando o disco leva tiro
        self.image_dano = self.image_base.copy()
        self.image_dano.fill((90, 90, 90, 0), special_flags=pygame.BLEND_RGBA_ADD)

        self.image = self.image_base
        self.mask = pygame.mask.from_surface(self.image)

        meia = largura // 2
        self._x = float(random.randint(meia, LARGURA - meia))
        self._y = float(-largura)
        self.rect = self.image.get_rect(center=(int(self._x), int(self._y)))

        # Altura em que o disco para de descer e passa a patrulhar de lado
        self.altura_voo = random.randint(130, 300)
        self.vel_descida = random.uniform(1.6, 2.6)
        self.vel_lateral = random.choice((-1, 1)) * random.uniform(1.4, 2.8)

        self.vida = self.VIDA_MAX
        self.flash = 0
        self.t = random.uniform(0, math.tau)
        # Espalha o primeiro disparo para os discos nao atirarem em bloco
        self.ultimo_tiro = pygame.time.get_ticks() + random.randint(0, 900)

    def update(self):
        self.t += 0.05

        descendo = self._y < self.altura_voo
        if descendo:
            self._y = min(self.altura_voo, self._y + self.vel_descida)

        self._x += self.vel_lateral
        meia = self.rect.width // 2
        if self._x <= meia or self._x >= LARGURA - meia:
            self.vel_lateral *= -1
            self._x = min(max(self._x, meia), LARGURA - meia)

        balanco = 0 if descendo else int(math.sin(self.t) * 12)
        self.rect.center = (int(self._x), int(self._y) + balanco)

        if self.flash:
            self.flash -= 1
            if not self.flash:
                self.image = self.image_base

    def pode_atirar(self, agora):
        """So atira depois de entrar na tela, respeitando o cooldown."""
        return (self.rect.top > 0
                and agora - self.ultimo_tiro >= self.COOLDOWN_TIRO_VACA)

    def atirar(self, agora):
        """Par de tiros verdes saindo das laterais do prato."""
        self.ultimo_tiro = agora
        y = self.rect.bottom - self.rect.height // 8
        lado = self.rect.width // 4
        return [
            TiroInimigo(self.rect.centerx - lado, y, 6, VERDE),
            TiroInimigo(self.rect.centerx + lado, y, 6, VERDE),
        ]

    def levar_dano(self, dano=1):
        """Aplica dano e devolve True se o disco foi destruido."""
        self.vida -= dano
        self.flash = 6
        self.image = self.image_dano
        if self.vida <= 0:
            self.vida = 0
            self.kill()
            return True
        return False


class Boss(pygame.sprite.Sprite):
    """Chefe do nivel 5 (NOME_BOSS): anda de lado, balanca e atira."""

    VIDA_MAX = 60
    COOLDOWN_TIRO_BOSS = 700

    def __init__(self):
        super().__init__()
        # Sprite em arquivo, no maior fator inteiro que cabe em 360x320;
        # sem ele, o alien inchado desenhado em codigo
        img = ler_sprite(SPRITE_BOSS)
        if img is not None:
            w, h = img.get_size()
            self.image = ampliar_pixel_art(img, max(1, min(360 // w, 320 // h)))
        else:
            self.image = criar_sprite_boss_alien(360)
        self.mask = pygame.mask.from_surface(self.image)

        # Topo logo abaixo da barra de vida (y 66-88), ja contando o balanco de 20
        self.rect = self.image.get_rect(midtop=(LARGURA // 2, 112))
        self.velocidade = 3
        self.vida = self.VIDA_MAX
        self.ultimo_tiro = 0
        self.t = 0
        self.base_y = self.rect.centery

    def update(self):
        self.t += 1
        self.rect.x += self.velocidade
        if self.rect.right >= LARGURA or self.rect.left <= 0:
            self.velocidade *= -1
            self.rect.left = max(self.rect.left, 0)
            self.rect.right = min(self.rect.right, LARGURA)

        # Balanco vertical suave
        self.rect.centery = self.base_y + int(math.sin(self.t * 0.03) * 20)

    def pode_atirar(self, agora):
        return agora - self.ultimo_tiro >= self.COOLDOWN_TIRO_BOSS

    def atirar(self, agora):
        """Rajada tripla saindo da base do chefe."""
        self.ultimo_tiro = agora
        y = self.rect.bottom - 20
        return [
            TiroInimigo(self.rect.centerx - 80, y),
            TiroInimigo(self.rect.centerx, y, 9),
            TiroInimigo(self.rect.centerx + 80, y),
        ]

    def levar_dano(self, dano=1):
        self.vida -= dano
        if self.vida <= 0:
            self.vida = 0
            self.kill()
            return True
        return False
