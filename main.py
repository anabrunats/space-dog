"""
Space Dogs - Space Shooter 2D em Pygame com estrutura POO.

Estados do jogo:
    MENU        -> tela inicial: espaco estrelado com cachorros voando
    JOGANDO     -> fase em andamento
    TRANSICAO   -> cartao com o nome do nivel e os controles
    GAME_OVER   -> derrota
    VITORIA     -> boss do nivel 5 derrotado

Modulos:
    config.py     -> constantes: resolucao, cores, balanceamento, niveis, estados
    desenho.py    -> helpers de desenho: sprites, texto com sombra, painel
    cenario.py    -> Estrelas (fundo com parallax) e AlienDeco (menu)
    nave.py       -> Nave: jogador, move na horizontal e atira
    projeteis.py  -> Projetil (tiro da nave) e TiroInimigo (tiro do boss)
    inimigos.py   -> Inimigo (alien que cai girando), VacaNave e Boss
    meteoros.py   -> Meteoro (rocha indestrutivel) e Faisca (efeito do tiro)
    jogo.py       -> Jogo: loop principal, eventos, colisoes, HUD
    main.py       -> ponto de entrada

Sem dependencia de arquivos de imagem/som: tudo desenhado com formas.
Todo sprite e desenhado em 4x e reduzido com smoothscale (supersampling),
o que remove as bordas serrilhadas tanto em janela quanto em tela cheia.

Rodar: python main.py
"""

import sys

from jogo import Jogo


def main():
    Jogo().executar()
    sys.exit()


if __name__ == "__main__":
    main()
