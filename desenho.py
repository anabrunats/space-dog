"""Funcoes de desenho compartilhadas por todos os modulos.

Nada aqui guarda estado: sao helpers puros que devolvem Surfaces ou
pintam diretamente numa tela recebida por parametro.
"""

import math
import os
import random

import pygame

from config import (AMARELO, AZUL_ESCURO, BRANCO, CIANO, CINZA, CREME, GOSMA,
                    MARROM, PASTA_SPRITES, PRETO, ROCHA, ROSA, SS, VERDE,
                    VERDE_ALIEN, VERDE_DOENTE, VERDE_LIMAO, VERMELHO)


def ler_sprite(nome):
    """Imagem com transparencia da pasta de sprites; None se nao existir."""
    caminho = os.path.join(PASTA_SPRITES, nome)
    if not os.path.isfile(caminho):
        print(f"[sprites] {caminho} nao encontrado, usando o desenho padrao")
        return None
    return pygame.image.load(caminho).convert_alpha()


def ampliar_pixel_art(img, fator):
    """Amplia por fator inteiro sem suavizar: todo pixel vira um quadrado igual."""
    return pygame.transform.scale(img, (img.get_width() * fator,
                                        img.get_height() * fator))


def ampliar_na_faixa(img, minimo, maximo, sorteia=True):
    """Amplia a pixel art por fator inteiro ate caber entre dois tamanhos.

    Olha o maior lado da imagem. Sorteia entre os fatores que deixam esse
    lado dentro da faixa; se nenhum serve, usa o mais proximo do maximo.
    """
    lado = max(img.get_size())
    fatores = [f for f in range(1, 13) if minimo <= lado * f <= maximo]
    if not fatores:
        fatores = [max(1, round(maximo / lado))]
    fator = random.choice(fatores) if sorteia else max(fatores)
    return ampliar_pixel_art(img, fator)


def _escurecer(cor, fator=0.72):
    """Versao mais escura de uma cor, para orelha e sombreado."""
    return tuple(max(0, int(c * fator)) for c in cor)


def criar_sprite_cachorro(largura, cor_corpo, cor_detalhe=None, coleira=None):
    """Cachorro de barriga para cima, com as quatro patas apontando para cima.

    Arte do inimigo antigo, hoje substituido pelos aliens; fica aqui para
    quem quiser os cachorros de volta em algum nivel ou na decoracao.
    Retorna Surface transparente de `largura` x 0.78*`largura`.
    """
    cor_detalhe = cor_detalhe or CREME
    cor_sombra = _escurecer(cor_corpo)
    l = int(largura) * SS
    a = int(largura * 0.78) * SS
    s = pygame.Surface((l, a), pygame.SRCALPHA)

    def px(fx, fy):
        return int(l * fx), int(a * fy)

    def elipse(sup, cor, x1, y1, x2, y2):
        sup and pygame.draw.ellipse(
            sup, cor,
            (int(l * x1), int(a * y1), int(l * (x2 - x1)), int(a * (y2 - y1))),
        )

    # --- Rabo abanando para baixo e para a esquerda
    pygame.draw.polygon(s, cor_sombra, [
        px(0.12, 0.56), px(0.00, 0.80), px(0.06, 0.87), px(0.17, 0.66),
    ])

    # --- Quatro patas apontando para cima, com coxim claro na ponta
    largura_pata = max(3, int(l * 0.075))
    for i, fx in enumerate((0.16, 0.27, 0.42, 0.53)):
        recuo = int(a * 0.06) if i % 2 else 0
        topo = int(a * 0.11) + recuo
        pygame.draw.rect(
            s, cor_corpo if i % 2 == 0 else cor_sombra,
            (int(l * fx), topo, largura_pata, int(a * 0.48) - recuo),
            border_radius=largura_pata // 2,
        )
        pygame.draw.circle(
            s, cor_detalhe,
            (int(l * fx) + largura_pata // 2, topo + largura_pata // 3),
            max(2, int(largura_pata * 0.55)),
        )

    # --- Corpo e barriga clara virada para cima
    elipse(s, cor_corpo, 0.06, 0.36, 0.66, 0.82)
    elipse(s, cor_detalhe, 0.15, 0.40, 0.58, 0.68)

    if coleira:
        pygame.draw.line(s, coleira, px(0.62, 0.44), px(0.66, 0.78), max(2, l // 55))

    # --- Orelha pendurada (desenhada antes da cabeca, fica atras)
    elipse(s, cor_sombra, 0.63, 0.60, 0.76, 0.90)

    # --- Cabeca tombada para tras
    centro_cab = px(0.74, 0.55)
    raio_cab = max(4, int(l * 0.16))
    pygame.draw.circle(s, cor_corpo, centro_cab, raio_cab)

    # Focinho e nariz apontando para cima
    elipse(s, cor_detalhe, 0.70, 0.29, 0.86, 0.47)
    pygame.draw.circle(s, PRETO, px(0.785, 0.33), max(2, int(l * 0.030)))

    # Lingua de fora, ao lado do focinho
    elipse(s, ROSA, 0.80, 0.42, 0.88, 0.55)

    # Olho fechado feliz
    pygame.draw.arc(s, PRETO,
                    (int(l * 0.70), int(a * 0.52), int(l * 0.09), int(a * 0.09)),
                    0.5, 2.6, max(2, l // 90))

    # --- Capacete: bolha translucida em volta da cabeca, cabe dentro da surface
    d = int(raio_cab * 2.6)
    bolha = pygame.Surface((d, d), pygame.SRCALPHA)
    pygame.draw.circle(bolha, (150, 215, 255, 24), (d // 2, d // 2), d // 2)
    pygame.draw.circle(bolha, (205, 240, 255, 130), (d // 2, d // 2), d // 2,
                       max(2, l // 120))
    pygame.draw.arc(bolha, (255, 255, 255, 120),
                    (d // 6, d // 6, int(d * 0.6), int(d * 0.6)), 0.9, 2.2,
                    max(2, l // 140))
    s.blit(bolha, (centro_cab[0] - d // 2, centro_cab[1] - d // 2 - int(a * 0.05)))

    return pygame.transform.smoothscale(s, (int(largura), int(largura * 0.78)))


def texto_com_sombra(fonte, texto, cor, deslocamento=2):
    """Renderiza texto com uma sombra escura atras, para dar profundidade."""
    frente = fonte.render(texto, True, cor)
    sombra = fonte.render(texto, True, (0, 0, 0))
    s = pygame.Surface(
        (frente.get_width() + deslocamento, frente.get_height() + deslocamento),
        pygame.SRCALPHA,
    )
    s.blit(sombra, (deslocamento, deslocamento))
    s.blit(frente, (0, 0))
    return s


def painel(tela, rect, cor_borda, alpha=110, raio=10):
    """Retangulo translucido com borda, usado no HUD e nos cartoes de texto."""
    fundo = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(fundo, (*AZUL_ESCURO, alpha), fundo.get_rect(), border_radius=raio)
    tela.blit(fundo, rect.topleft)
    pygame.draw.rect(tela, cor_borda, rect, 2, border_radius=raio)


def criar_sprite_nave_cachorro(largura=84, cor_corpo=MARROM, cor_detalhe=CREME):
    """Nave do jogador: casco em seta com um cachorro piloto sob a cupula.

    Mesma tecnica dos outros sprites: desenha em SS vezes o tamanho final e
    reduz com smoothscale. Retorna Surface de `largura` x 0.81*`largura`.
    """
    l = int(largura) * SS
    a = int(largura * 0.81) * SS
    s = pygame.Surface((l, a), pygame.SRCALPHA)

    def px(fx, fy):
        return int(l * fx), int(a * fy)

    def elipse(cor, x1, y1, x2, y2):
        pygame.draw.ellipse(
            s, cor,
            (int(l * x1), int(a * y1), int(l * (x2 - x1)), int(a * (y2 - y1))),
        )

    casco_escuro = _escurecer(CIANO, 0.58)
    cor_sombra = _escurecer(cor_corpo)

    # --- Asas laterais, mais escuras que o casco
    pygame.draw.polygon(s, casco_escuro,
                        [px(0.00, 0.97), px(0.30, 0.58), px(0.32, 0.93)])
    pygame.draw.polygon(s, casco_escuro,
                        [px(1.00, 0.97), px(0.70, 0.58), px(0.68, 0.93)])

    # --- Casco central em forma de seta
    pygame.draw.polygon(s, CIANO, [
        px(0.50, 0.00), px(0.28, 0.62), px(0.32, 0.96),
        px(0.68, 0.96), px(0.72, 0.62),
    ])
    # Faixa clara no bico, da volume ao casco
    pygame.draw.polygon(s, (200, 250, 255),
                        [px(0.50, 0.07), px(0.40, 0.40), px(0.60, 0.40)])

    # --- Bocais do propulsor
    for fx in (0.37, 0.55):
        pygame.draw.rect(s, AZUL_ESCURO,
                         (int(l * fx), int(a * 0.90), int(l * 0.08), int(a * 0.10)),
                         border_radius=max(2, l // 90))

    # --- Cachorro piloto: orelhas caidas primeiro, ficam atras da cabeca
    elipse(cor_sombra, 0.27, 0.44, 0.39, 0.70)
    elipse(cor_sombra, 0.61, 0.44, 0.73, 0.70)

    centro_cab = px(0.50, 0.52)
    raio_cab = max(4, int(l * 0.17))
    pygame.draw.circle(s, cor_corpo, centro_cab, raio_cab)

    # Focinho, nariz e lingua
    elipse(cor_detalhe, 0.42, 0.54, 0.58, 0.66)
    pygame.draw.circle(s, PRETO, px(0.50, 0.575), max(2, int(l * 0.024)))
    elipse(ROSA, 0.47, 0.63, 0.53, 0.70)

    # Olhos atentos, com brilho branco
    for fx in (0.435, 0.565):
        pygame.draw.circle(s, PRETO, px(fx, 0.47), max(2, int(l * 0.027)))
        pygame.draw.circle(s, BRANCO,
                           px(fx + 0.012, 0.455), max(1, int(l * 0.010)))

    # --- Cupula de vidro por cima do piloto
    d = int(raio_cab * 2.5)
    bolha = pygame.Surface((d, d), pygame.SRCALPHA)
    pygame.draw.circle(bolha, (150, 215, 255, 28), (d // 2, d // 2), d // 2)
    pygame.draw.circle(bolha, (205, 240, 255, 140), (d // 2, d // 2), d // 2,
                       max(2, l // 110))
    pygame.draw.arc(bolha, (255, 255, 255, 120),
                    (d // 6, d // 6, int(d * 0.6), int(d * 0.6)), 0.9, 2.2,
                    max(2, l // 130))
    s.blit(bolha, (centro_cab[0] - d // 2, centro_cab[1] - d // 2))

    return pygame.transform.smoothscale(s, (int(largura), int(largura * 0.81)))


def criar_nave_da_vaca(vaca):
    """Disco voador montado em volta do sprite da vaca, sem cobri-la.

    Desenha na mesma resolucao da pixel art da vaca, entao os pixels do
    prato tem o mesmo tamanho dos dela. Quem chamar amplia depois.
    """
    cw, ch = vaca.get_size()
    margem = max(6, cw // 4)          # quanto o prato passa de cada lado
    prato_a = max(8, ch // 4)
    feixe_a = max(4, ch // 8)
    l, a = cw + 2 * margem, ch + prato_a + feixe_a
    s = pygame.Surface((l, a), pygame.SRCALPHA)

    metal = CINZA
    metal_escuro = _escurecer(metal, 0.6)
    piso = ch                          # linha onde a vaca apoia os pes

    # --- Feixe de luz saindo por baixo, atras de tudo
    feixe = pygame.Surface((l, a), pygame.SRCALPHA)
    pygame.draw.polygon(feixe, (*VERDE, 70), [
        (int(l * 0.36), a - feixe_a), (int(l * 0.64), a - feixe_a),
        (int(l * 0.78), a - 1), (int(l * 0.22), a - 1),
    ])
    s.blit(feixe, (0, 0))

    # --- Prato: tampo claro e barriga escura
    pygame.draw.ellipse(s, metal, (0, piso - 2, l, prato_a + 2))
    pygame.draw.ellipse(s, metal_escuro,
                        (margem // 2, piso + prato_a // 3,
                         l - margem, prato_a))
    pygame.draw.line(s, _escurecer(BRANCO, 0.9),
                     (margem, piso), (l - margem, piso))

    # --- Luzes piscando na borda
    for fx in (0.18, 0.38, 0.62, 0.82):
        pygame.draw.circle(s, AMARELO,
                           (int(l * fx), piso + prato_a // 2), 1)

    # --- Vaca por cima: aparece inteira
    s.blit(vaca, (margem, 0))
    return s


def criar_sprite_vaca_nave(largura=110):
    """Disco voador com uma vaca na cabine: o obstaculo que atira no jogador.

    Retorna Surface de `largura` x 0.72*`largura`.
    """
    l = int(largura) * SS
    a = int(largura * 0.72) * SS
    s = pygame.Surface((l, a), pygame.SRCALPHA)

    def px(fx, fy):
        return int(l * fx), int(a * fy)

    def elipse(cor, x1, y1, x2, y2):
        pygame.draw.ellipse(
            s, cor,
            (int(l * x1), int(a * y1), int(l * (x2 - x1)), int(a * (y2 - y1))),
        )

    metal = CINZA
    metal_escuro = _escurecer(metal, 0.6)
    mancha = (46, 46, 58)

    # --- Chifres e orelhas da vaca, atras da cabeca
    pygame.draw.polygon(s, CREME,
                        [px(0.37, 0.20), px(0.28, 0.10), px(0.33, 0.24)])
    pygame.draw.polygon(s, CREME,
                        [px(0.63, 0.20), px(0.72, 0.10), px(0.67, 0.24)])
    elipse(_escurecer(BRANCO, 0.82), 0.24, 0.26, 0.38, 0.37)
    elipse(_escurecer(BRANCO, 0.82), 0.62, 0.26, 0.76, 0.37)

    # --- Cabeca branca com manchas pretas
    pygame.draw.circle(s, BRANCO, px(0.50, 0.34), max(4, int(l * 0.155)))
    elipse(mancha, 0.38, 0.20, 0.50, 0.30)
    elipse(mancha, 0.55, 0.32, 0.63, 0.40)

    # --- Focinho rosa com narinas
    elipse(ROSA, 0.41, 0.37, 0.59, 0.49)
    for fx in (0.462, 0.538):
        pygame.draw.circle(s, mancha, px(fx, 0.435), max(2, int(l * 0.016)))

    # --- Olhos arregalados
    for fx in (0.435, 0.565):
        pygame.draw.circle(s, PRETO, px(fx, 0.29), max(2, int(l * 0.024)))
        pygame.draw.circle(s, BRANCO,
                           px(fx + 0.010, 0.275), max(1, int(l * 0.009)))

    # --- Cabine de vidro em volta da vaca
    d = int(l * 0.44)
    bolha = pygame.Surface((d, d), pygame.SRCALPHA)
    pygame.draw.circle(bolha, (170, 255, 220, 30), (d // 2, d // 2), d // 2)
    pygame.draw.circle(bolha, (215, 255, 240, 140), (d // 2, d // 2), d // 2,
                       max(2, l // 120))
    pygame.draw.arc(bolha, (255, 255, 255, 120),
                    (d // 6, d // 6, int(d * 0.6), int(d * 0.6)), 0.9, 2.2,
                    max(2, l // 150))
    centro_cab = px(0.50, 0.33)
    s.blit(bolha, (centro_cab[0] - d // 2, centro_cab[1] - d // 2))

    # --- Prato metalico, desenhado depois: cobre a base da cabine
    elipse(metal, 0.03, 0.44, 0.97, 0.68)
    elipse(metal_escuro, 0.10, 0.56, 0.90, 0.76)
    pygame.draw.line(s, _escurecer(BRANCO, 0.9), px(0.18, 0.51), px(0.82, 0.51),
                     max(2, l // 120))

    # --- Luzes pulsantes na barriga do prato
    for fx in (0.20, 0.35, 0.50, 0.65, 0.80):
        pygame.draw.circle(s, AMARELO, px(fx, 0.665), max(2, int(l * 0.022)))

    # --- Feixe de luz saindo por baixo
    feixe = pygame.Surface((l, a), pygame.SRCALPHA)
    pygame.draw.polygon(feixe, (*VERDE, 70), [
        px(0.42, 0.72), px(0.58, 0.72), px(0.68, 1.00), px(0.32, 1.00),
    ])
    s.blit(feixe, (0, 0))

    return pygame.transform.smoothscale(s, (int(largura), int(largura * 0.72)))


def criar_sprite_alien(largura, cor_corpo=VERDE_ALIEN, cor_detalhe=None):
    """Alien verde de cabeca grande dentro de um capacete de vidro.

    Inimigo padrao do jogo, no lugar dos antigos cachorros. Desenhado em SS
    vezes o tamanho final e reduzido com smoothscale. Retorna Surface
    transparente de `largura` x 0.95*`largura`.
    """
    cor_detalhe = cor_detalhe or GOSMA
    cor_sombra = _escurecer(cor_corpo)
    l = int(largura) * SS
    a = int(largura * 0.95) * SS
    s = pygame.Surface((l, a), pygame.SRCALPHA)

    def px(fx, fy):
        return int(l * fx), int(a * fy)

    def elipse(cor, x1, y1, x2, y2):
        pygame.draw.ellipse(
            s, cor,
            (int(l * x1), int(a * y1), int(l * (x2 - x1)), int(a * (y2 - y1))),
        )

    grosso = max(3, l // 45)

    # --- Antenas com bolinha gosmenta na ponta, ainda dentro do capacete
    for base_x, ponta_x in ((0.42, 0.34), (0.58, 0.66)):
        pygame.draw.line(s, cor_sombra, px(base_x, 0.16), px(ponta_x, 0.07),
                         max(2, l // 70))
        pygame.draw.circle(s, cor_detalhe, px(ponta_x, 0.06), max(3, int(l * 0.032)))

    # --- Bracos finos e pernas curtas, atras do corpo
    pygame.draw.line(s, cor_sombra, px(0.34, 0.66), px(0.15, 0.79), grosso)
    pygame.draw.line(s, cor_sombra, px(0.66, 0.66), px(0.85, 0.79), grosso)
    pygame.draw.line(s, cor_sombra, px(0.44, 0.88), px(0.37, 0.99), grosso)
    pygame.draw.line(s, cor_sombra, px(0.56, 0.88), px(0.63, 0.99), grosso)

    # --- Tronco pequeno com barriga clara
    elipse(cor_corpo, 0.32, 0.56, 0.68, 0.92)
    elipse(cor_detalhe, 0.40, 0.64, 0.60, 0.86)

    # --- Cabeca grande e ovalada, com manchas de pele
    elipse(cor_corpo, 0.14, 0.10, 0.86, 0.64)
    elipse(cor_sombra, 0.21, 0.15, 0.33, 0.23)
    elipse(cor_sombra, 0.67, 0.42, 0.77, 0.50)

    # --- Olhos amendoados pretos com brilho
    elipse(PRETO, 0.24, 0.28, 0.45, 0.48)
    elipse(PRETO, 0.55, 0.28, 0.76, 0.48)
    pygame.draw.circle(s, BRANCO, px(0.31, 0.34), max(2, int(l * 0.028)))
    pygame.draw.circle(s, BRANCO, px(0.62, 0.34), max(2, int(l * 0.028)))

    # --- Boca fina em arco
    pygame.draw.arc(s, PRETO,
                    (int(l * 0.42), int(a * 0.46), int(l * 0.16), int(a * 0.12)),
                    3.4, 6.0, max(2, l // 90))

    # --- Capacete: bolha translucida em volta da cabeca
    d = int(l * 0.74)
    bolha = pygame.Surface((d, d), pygame.SRCALPHA)
    pygame.draw.circle(bolha, (170, 255, 210, 26), (d // 2, d // 2), d // 2)
    pygame.draw.circle(bolha, (215, 255, 235, 130), (d // 2, d // 2), d // 2,
                       max(2, l // 120))
    pygame.draw.arc(bolha, (255, 255, 255, 120),
                    (d // 6, d // 6, int(d * 0.6), int(d * 0.6)), 0.9, 2.2,
                    max(2, l // 140))
    centro_cab = px(0.50, 0.40)
    s.blit(bolha, (centro_cab[0] - d // 2, centro_cab[1] - d // 2))

    return pygame.transform.smoothscale(s, (int(largura), int(largura * 0.95)))


def criar_sprite_boss_alien(largura=360, cor_corpo=VERDE_DOENTE):
    """Chefe do nivel 5: alien gordo e nojento, com verrugas, baba e dentes.

    Retorna Surface transparente de `largura` x 0.86*`largura`.
    """
    cor_sombra = _escurecer(cor_corpo)
    l = int(largura) * SS
    a = int(largura * 0.86) * SS
    s = pygame.Surface((l, a), pygame.SRCALPHA)

    def px(fx, fy):
        return int(l * fx), int(a * fy)

    def elipse(cor, x1, y1, x2, y2, sup=None):
        pygame.draw.ellipse(
            sup if sup is not None else s, cor,
            (int(l * x1), int(a * y1), int(l * (x2 - x1)), int(a * (y2 - y1))),
        )

    # --- Tentaculos gordos saindo por baixo
    for fx in (0.16, 0.33, 0.50, 0.67, 0.84):
        pygame.draw.polygon(s, cor_sombra, [
            px(fx - 0.06, 0.74), px(fx + 0.06, 0.74),
            px(fx + 0.08, 0.96), px(fx, 0.99), px(fx - 0.08, 0.96),
        ])
        pygame.draw.circle(s, VERDE_LIMAO, px(fx, 0.965), max(3, int(l * 0.018)))

    # --- Bracos curtos e inchados nas laterais
    elipse(cor_sombra, 0.00, 0.42, 0.20, 0.66)
    elipse(cor_sombra, 0.80, 0.42, 1.00, 0.66)

    # --- Corpanzil e barriga escorrida
    elipse(cor_corpo, 0.05, 0.16, 0.95, 0.88)
    elipse(GOSMA, 0.24, 0.46, 0.76, 0.86)

    # --- Verrugas e pustulas espalhadas pela pele
    verrugas = [(0.16, 0.36, 0.030), (0.83, 0.32, 0.026), (0.28, 0.70, 0.024),
                (0.72, 0.74, 0.030), (0.12, 0.58, 0.022), (0.88, 0.58, 0.020),
                (0.50, 0.86, 0.026), (0.36, 0.24, 0.020), (0.64, 0.20, 0.024)]
    for fx, fy, fr in verrugas:
        raio = max(3, int(l * fr))
        pygame.draw.circle(s, cor_sombra, px(fx, fy), raio)
        pygame.draw.circle(s, VERDE_LIMAO, px(fx, fy), max(2, int(raio * 0.55)))

    # --- Boca escancarada com dentes tortos e lingua
    elipse((38, 18, 30), 0.30, 0.52, 0.70, 0.74)
    elipse(ROSA, 0.40, 0.64, 0.60, 0.74)
    for i in range(6):
        fx = 0.32 + i * 0.072
        pygame.draw.polygon(s, CREME, [
            px(fx, 0.545), px(fx + 0.045, 0.545), px(fx + 0.022, 0.60),
        ])
        pygame.draw.polygon(s, CREME, [
            px(fx + 0.01, 0.735), px(fx + 0.055, 0.735), px(fx + 0.032, 0.685),
        ])

    # --- Tres olhos injetados, o menor no alto da testa
    def olho(cx, cy, raio):
        pygame.draw.circle(s, BRANCO, px(cx, cy), raio)
        pygame.draw.circle(s, VERDE_LIMAO, px(cx, cy), int(raio * 0.55))
        pygame.draw.circle(s, PRETO, px(cx, cy), int(raio * 0.28))
        pygame.draw.line(s, VERMELHO,
                         (px(cx, cy)[0] - raio, px(cx, cy)[1] - int(raio * 0.4)),
                         (px(cx, cy)[0] - int(raio * 0.3), px(cx, cy)[1]),
                         max(2, l // 200))

    olho(0.32, 0.34, max(6, int(l * 0.085)))
    olho(0.68, 0.34, max(6, int(l * 0.085)))
    olho(0.50, 0.22, max(4, int(l * 0.048)))

    # --- Antenas com bolha de gosma na ponta
    for base_x, ponta_x in ((0.40, 0.30), (0.60, 0.70)):
        pygame.draw.line(s, cor_sombra, px(base_x, 0.17), px(ponta_x, 0.05),
                         max(3, l // 90))
        pygame.draw.circle(s, VERDE_LIMAO, px(ponta_x, 0.04), max(4, int(l * 0.028)))

    # --- Baba pingando da boca e do queixo, translucida
    baba = pygame.Surface((l, a), pygame.SRCALPHA)
    for fx, fy1, fy2, fw in ((0.34, 0.70, 0.90, 0.035),
                             (0.46, 0.73, 0.99, 0.048),
                             (0.60, 0.71, 0.94, 0.032),
                             (0.70, 0.68, 0.84, 0.028)):
        elipse((*GOSMA, 215), fx, fy1, fx + fw, fy2, sup=baba)
        pygame.draw.circle(baba, (*GOSMA, 235), px(fx + fw / 2, fy2),
                           max(3, int(l * fw * 0.7)))
    s.blit(baba, (0, 0))

    return pygame.transform.smoothscale(s, (int(largura), int(largura * 0.86)))


def criar_sprite_meteoro(largura, cor_rocha=ROCHA):
    """Rocha irregular com crateras, cada meteoro com um contorno diferente.

    O contorno e sorteado na criacao: nenhum meteoro fica igual ao outro.
    Retorna Surface transparente quadrada de lado `largura`.
    """
    cor_sombra = _escurecer(cor_rocha, 0.74)
    cor_luz = tuple(min(255, int(c * 1.22)) for c in cor_rocha)
    l = int(largura) * SS
    s = pygame.Surface((l, l), pygame.SRCALPHA)
    centro = l // 2

    # --- Contorno: raio sorteado em cada ponta, formando uma pedra torta
    pontas = 11
    vertices = []
    for i in range(pontas):
        ang = math.tau * i / pontas
        raio = l * 0.47 * random.uniform(0.74, 1.0)
        vertices.append((centro + math.cos(ang) * raio,
                         centro + math.sin(ang) * raio))

    pygame.draw.polygon(s, cor_rocha, vertices)

    # --- Lado direito/inferior mais escuro, deixando um lado iluminado
    sombra = [(x + l * 0.13, y + l * 0.13) for x, y in vertices]
    recorte = pygame.Surface((l, l), pygame.SRCALPHA)
    pygame.draw.polygon(recorte, cor_sombra, sombra)
    mascara = pygame.Surface((l, l), pygame.SRCALPHA)
    pygame.draw.polygon(mascara, (255, 255, 255, 255), vertices)
    recorte.blit(mascara, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    s.blit(recorte, (0, 0))

    # --- Crateras espalhadas pela face iluminada
    for _ in range(random.randint(4, 6)):
        ang = random.uniform(0, math.tau)
        dist = random.uniform(0.05, 0.28) * l
        cx = int(centro + math.cos(ang) * dist)
        cy = int(centro + math.sin(ang) * dist)
        raio = random.randint(int(l * 0.05), int(l * 0.11))
        pygame.draw.circle(s, _escurecer(cor_rocha, 0.6), (cx, cy), raio)
        # Anel claro so na borda de baixo, como se a luz viesse de cima
        pygame.draw.arc(s, cor_luz,
                        (cx - raio, cy - raio, raio * 2, raio * 2),
                        3.5, 5.9, max(2, raio // 3))

    # --- Contorno escuro fechando a silhueta
    pygame.draw.polygon(s, _escurecer(cor_rocha, 0.45), vertices,
                        max(2, l // 60))

    return pygame.transform.smoothscale(s, (int(largura), int(largura)))
