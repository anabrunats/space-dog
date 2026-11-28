"""Gerenciador do jogo: estado, loop principal, eventos, colisoes e HUD.

Amarra os demais modulos: cria a janela, roda o loop de 60 FPS, trata os
eventos de cada estado, resolve colisoes e desenha menu, HUD e cartoes.
"""

import math
import os

import pygame

from cenario import AlienDeco, Estrelas, carregar_fundo
from config import (ALTURA, AMARELO, AZUL_ESCURO, BRANCO, CIANO, CINZA, FPS,
                    FUNDO_MENU, GAME_OVER, JOGANDO, LARANJA, LARGURA, MENU,
                    NIVEIS,
                    NOME_BOSS, PONTOS_POR_BOSS, PONTOS_POR_INIMIGO,
                    PONTOS_POR_VACA,
                    MUSICA_FUNDO, PASTA_SONS, PRETO, SPRITE_LOGO,
                    TOTAL_NIVEIS, TRANSICAO, VERDE, VERMELHO, VITORIA,
                    VOLUME_MUSICA)
from desenho import ampliar_na_faixa, ler_sprite, painel, texto_com_sombra
from inimigos import Boss, Inimigo, VacaNave
from meteoros import Faisca, Meteoro
from nave import Nave


class Jogo:
    """Gerenciador do jogo: estado, loop principal, eventos, colisoes e HUD."""

    def __init__(self):
        pygame.init()
        # SCALED mantem a logica em 1280x720 e o SDL escala para o monitor.
        # Em janela a resolucao e nativa 1:1, entao nao ha borrao nem serrilhado.
        self.tela_cheia = True
        self.tela = pygame.display.set_mode(
            (LARGURA, ALTURA), pygame.FULLSCREEN | pygame.SCALED, vsync=1
        )
        pygame.display.set_caption("Space Dog")
        pygame.mouse.set_visible(False)
        self.tocar_musica()

        self.relogio = pygame.time.Clock()
        self.fonte_pequena = pygame.font.SysFont("consolas", 20)
        self.fonte = pygame.font.SysFont("consolas", 26)
        self.fonte_media = pygame.font.SysFont("consolas", 36, bold=True)
        self.fonte_grande = pygame.font.SysFont("consolas", 64, bold=True)
        self.fonte_titulo = pygame.font.SysFont("consolas", 96, bold=True)

        self.rodando = True
        self.estado = MENU

        # Cenario compartilhado por todos os estados
        self.estrelas = Estrelas()
        self.aliens_menu = [AlienDeco() for _ in range(8)]
        # Logo em pixel art; sem o arquivo, o titulo volta a ser texto
        logo = ler_sprite(SPRITE_LOGO)
        self.logo = ampliar_na_faixa(logo, 520, 620, sorteia=False) if logo else None
        # Imagem de fundo da tela inicial; sem ela, fica o preto estrelado
        self.fundo_menu = carregar_fundo(FUNDO_MENU, 30)

        # Menu
        self.opcoes = ["JOGAR", "NIVEL", "SAIR"]
        self.opcao = 0
        self.nivel_escolhido = 1        # 1..TOTAL_NIVEIS
        self.nivel_max_liberado = 5    # progresso desbloqueado

        # Grupos de sprites
        self.todos_sprites = pygame.sprite.Group()
        self.projeteis = pygame.sprite.Group()
        self.inimigos = pygame.sprite.Group()
        self.vacas = pygame.sprite.Group()
        self.meteoros = pygame.sprite.Group()
        self.tiros_inimigos = pygame.sprite.Group()
        self.efeitos = pygame.sprite.Group()

        self.nave = None
        self.boss = None
        self.fundo = None               # imagem da fase atual (None = so estrelas)
        self.pontuacao = 0
        self.nivel = 1
        self.abatidos = 0
        self.ultimo_spawn = 0
        self.ultimo_spawn_vaca = 0
        self.ultimo_spawn_meteoro = 0
        self.inicio_transicao = 0
        self.t = 0

    # ------------------------------------------------------------------ audio
    def tocar_musica(self):
        """Musica de fundo em loop; o jogo segue em silencio se algo falhar.

        Placa de som ausente ou arquivo faltando nao podem derrubar o jogo,
        entao qualquer erro aqui so vira um aviso no terminal.
        """
        caminho = os.path.join(PASTA_SONS, MUSICA_FUNDO)
        if not os.path.isfile(caminho):
            print(f"[audio] {caminho} nao encontrado, jogo sem musica")
            return
        try:
            pygame.mixer.init()
            pygame.mixer.music.load(caminho)
            pygame.mixer.music.set_volume(VOLUME_MUSICA)
            pygame.mixer.music.play(-1)        # -1: repete para sempre
        except pygame.error as erro:
            print(f"[audio] musica desligada: {erro}")

    # ------------------------------------------------------------ propriedades
    @property
    def config(self):
        return NIVEIS[self.nivel - 1]

    # ---------------------------------------------------------------- eventos
    def processar_eventos(self):
        agora = pygame.time.get_ticks()

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False

            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_F11:
                    self.alternar_tela_cheia()
                elif evento.key == pygame.K_ESCAPE:
                    if self.estado == MENU:
                        self.rodando = False
                    else:
                        self.estado = MENU
                elif self.estado == MENU:
                    self.evento_menu(evento)
                elif self.estado in (GAME_OVER, VITORIA):
                    if evento.key == pygame.K_r:
                        self.iniciar_nivel(self.nivel if self.estado == GAME_OVER else 1)
                    elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                        self.estado = MENU

        if self.estado != JOGANDO:
            return

        # Tiro continuo enquanto ESPACO estiver pressionado (limitado por cooldown)
        teclas = pygame.key.get_pressed()
        if teclas[pygame.K_SPACE] and self.nave.pode_atirar(agora):
            tiro = self.nave.atirar(agora)
            self.todos_sprites.add(tiro)
            self.projeteis.add(tiro)

    def evento_menu(self, evento):
        if evento.key in (pygame.K_UP, pygame.K_w):
            self.opcao = (self.opcao - 1) % len(self.opcoes)
        elif evento.key in (pygame.K_DOWN, pygame.K_s):
            self.opcao = (self.opcao + 1) % len(self.opcoes)
        elif evento.key in (pygame.K_LEFT, pygame.K_a):
            if self.opcoes[self.opcao] == "NIVEL":
                self.nivel_escolhido = max(1, self.nivel_escolhido - 1)
        elif evento.key in (pygame.K_RIGHT, pygame.K_d):
            if self.opcoes[self.opcao] == "NIVEL":
                self.nivel_escolhido = min(self.nivel_max_liberado,
                                           self.nivel_escolhido + 1)
        elif evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
            escolha = self.opcoes[self.opcao]
            if escolha == "JOGAR":
                self.iniciar_nivel(self.nivel_escolhido)
            elif escolha == "SAIR":
                self.rodando = False

    def alternar_tela_cheia(self):
        """Troca entre tela cheia e janela mantendo a resolucao logica."""
        self.tela_cheia = not self.tela_cheia
        pygame.display.toggle_fullscreen()
        pygame.mouse.set_visible(not self.tela_cheia)

    # ------------------------------------------------------------ fluxo fases
    def iniciar_nivel(self, numero):
        """Limpa o estado e prepara a fase pedida, entrando na transicao."""
        self.todos_sprites.empty()
        self.projeteis.empty()
        self.inimigos.empty()
        self.vacas.empty()
        self.meteoros.empty()
        self.tiros_inimigos.empty()
        self.efeitos.empty()

        self.nivel = max(1, min(TOTAL_NIVEIS, numero))
        self.abatidos = 0
        self.boss = None
        self.fundo = carregar_fundo(self.config["fundo"], self.config["escurecer"])

        self.nave = Nave(LARGURA // 2, ALTURA - 60)
        self.todos_sprites.add(self.nave)

        if self.config["boss"]:
            self.boss = Boss()
            self.todos_sprites.add(self.boss)
            self.inimigos.add(self.boss)

        if self.estado != JOGANDO:
            self.pontuacao = 0

        self.ultimo_spawn = pygame.time.get_ticks()
        self.ultimo_spawn_vaca = pygame.time.get_ticks()
        self.ultimo_spawn_meteoro = pygame.time.get_ticks()
        self.inicio_transicao = pygame.time.get_ticks()
        self.estado = TRANSICAO

    def concluir_nivel(self):
        """Avanca de fase ou declara vitoria apos o boss."""
        if self.nivel >= TOTAL_NIVEIS:
            self.estado = VITORIA
            return

        self.nivel_max_liberado = max(self.nivel_max_liberado, self.nivel + 1)
        self.nivel_escolhido = self.nivel_max_liberado
        self.iniciar_nivel(self.nivel + 1)

    # ---------------------------------------------------------------- update
    def gerar_inimigos(self, agora):
        """Cria inimigos no ritmo do nivel; para ao atingir o alvo da fase."""
        cfg = self.config
        if not cfg["boss"] and self.abatidos >= cfg["alvo"]:
            return
        if agora - self.ultimo_spawn < cfg["spawn"]:
            return

        self.ultimo_spawn = agora
        inimigo = Inimigo(cfg["vel_min"], cfg["vel_max"])
        self.todos_sprites.add(inimigo)
        self.inimigos.add(inimigo)

    def gerar_vacas(self, agora):
        """Solta discos voadores respeitando o teto de discos simultaneos."""
        cfg = self.config
        if not cfg["vacas"]:
            return
        if not cfg["boss"] and self.abatidos >= cfg["alvo"]:
            return
        if len(self.vacas) >= cfg["max_vacas"]:
            return
        if agora - self.ultimo_spawn_vaca < cfg["vacas"]:
            return

        self.ultimo_spawn_vaca = agora
        vaca = VacaNave()
        self.todos_sprites.add(vaca)
        # Entra tambem em `inimigos`: leva tiro do jogador e mata no contato
        self.inimigos.add(vaca)
        self.vacas.add(vaca)

    def gerar_meteoros(self, agora):
        """Chuva de rochas: continua mesmo depois de bater o alvo da fase."""
        cfg = self.config
        if not cfg["meteoros"]:
            return
        if agora - self.ultimo_spawn_meteoro < cfg["meteoros"]:
            return

        self.ultimo_spawn_meteoro = agora
        meteoro = Meteoro(cfg["vel_min"], cfg["vel_max"])
        self.todos_sprites.add(meteoro)
        # Fora de `inimigos`: nao morre com tiro nem conta para o alvo
        self.meteoros.add(meteoro)

    def disparos_das_vacas(self, agora):
        """Cada disco na tela metralha o jogador no seu proprio cooldown."""
        for vaca in self.vacas:
            if not vaca.pode_atirar(agora):
                continue
            for tiro in vaca.atirar(agora):
                self.todos_sprites.add(tiro)
                self.tiros_inimigos.add(tiro)

    def verificar_colisoes(self):
        """Projetil x inimigo/boss, e nave x inimigo/tiro (game over)."""
        for projetil in list(self.projeteis):
            # Rocha engole o tiro: solta faisca e o meteoro segue inteiro
            if pygame.sprite.spritecollide(projetil, self.meteoros, False,
                                           pygame.sprite.collide_mask):
                faisca = Faisca(projetil.rect.centerx, projetil.rect.top)
                self.todos_sprites.add(faisca)
                self.efeitos.add(faisca)
                projetil.kill()
                continue

            atingidos = pygame.sprite.spritecollide(projetil, self.inimigos, False)
            if not atingidos:
                continue
            projetil.kill()
            alvo = atingidos[0]
            if alvo is self.boss:
                if self.boss.levar_dano():
                    self.pontuacao += PONTOS_POR_BOSS
                    self.boss = None
                    self.concluir_nivel()
                    return
            elif isinstance(alvo, VacaNave):
                # Disco aguenta varios tiros: so pontua quando explode
                if alvo.levar_dano():
                    self.pontuacao += PONTOS_POR_VACA
                    self.abatidos += 1
            else:
                alvo.kill()
                self.pontuacao += PONTOS_POR_INIMIGO
                self.abatidos += 1

        # False: inimigo permanece; usa mascara para colisao mais precisa
        bateu = pygame.sprite.spritecollide(
            self.nave, self.inimigos, False, pygame.sprite.collide_mask
        )
        levou_tiro = pygame.sprite.spritecollide(self.nave, self.tiros_inimigos, True)
        raspou = pygame.sprite.spritecollide(
            self.nave, self.meteoros, False, pygame.sprite.collide_mask
        )
        if bateu or levou_tiro or raspou:
            self.estado = GAME_OVER
            return

        # Fase normal termina quando o alvo cai e a tela esvazia
        cfg = self.config
        if not cfg["boss"] and self.abatidos >= cfg["alvo"] and not self.inimigos:
            self.concluir_nivel()

    def atualizar(self):
        self.estrelas.update()
        self.t += 1

        if self.estado == MENU:
            for alien in self.aliens_menu:
                alien.update()
            return

        if self.estado == TRANSICAO:
            if pygame.time.get_ticks() - self.inicio_transicao >= 2000:
                self.estado = JOGANDO
                self.ultimo_spawn = pygame.time.get_ticks()
                self.ultimo_spawn_vaca = pygame.time.get_ticks()
                self.ultimo_spawn_meteoro = pygame.time.get_ticks()
            return

        if self.estado != JOGANDO:
            return

        agora = pygame.time.get_ticks()
        teclas = pygame.key.get_pressed()

        self.nave.update(teclas)
        self.projeteis.update()
        self.tiros_inimigos.update()
        self.meteoros.update()
        self.efeitos.update()
        for inimigo in self.inimigos:
            inimigo.update()

        if self.boss and self.boss.pode_atirar(agora):
            for tiro in self.boss.atirar(agora):
                self.todos_sprites.add(tiro)
                self.tiros_inimigos.add(tiro)

        self.disparos_das_vacas(agora)
        self.gerar_inimigos(agora)
        self.gerar_vacas(agora)
        self.gerar_meteoros(agora)
        self.verificar_colisoes()

    # --------------------------------------------------------------- desenho
    def desenhar_menu(self):
        for alien in self.aliens_menu:
            alien.desenhar(self.tela)

        # Logo (ou titulo em texto) com halo pulsante atras
        pulso = (math.sin(self.t * 0.04) + 1) / 2
        titulo = self.logo if self.logo is not None else texto_com_sombra(
            self.fonte_titulo, "DOG SPACE", CIANO, 4)
        rect_t = titulo.get_rect(center=(LARGURA // 2, int(ALTURA * 0.20)))

        # A logo ja tem brilho proprio: o halo so entra atras do texto
        if self.logo is None:
            halo = pygame.Surface((rect_t.width + 90, rect_t.height + 40),
                                  pygame.SRCALPHA)
            pygame.draw.ellipse(halo, (40, 120, 170, int(45 + pulso * 40)),
                                halo.get_rect())
            self.tela.blit(halo, halo.get_rect(center=rect_t.center))
        self.tela.blit(titulo, rect_t)

        sub = self.fonte.render("aliens gosmentos invadiram a orbita", True, CINZA)
        self.tela.blit(sub, sub.get_rect(midtop=(LARGURA // 2, rect_t.bottom + 4)))

        # Opcoes
        base_y = int(ALTURA * 0.46)
        for i, opcao in enumerate(self.opcoes):
            selecionada = i == self.opcao

            if opcao == "NIVEL":
                cfg = NIVEIS[self.nivel_escolhido - 1]
                marca = "  [CHEFE]" if cfg["boss"] else ""
                rotulo = f"< {self.nivel_escolhido}. {cfg['nome']}{marca} >"
                cor = cfg["cor"] if selecionada else BRANCO
            else:
                rotulo = opcao
                cor = AMARELO if selecionada else BRANCO

            texto = self.fonte_media.render(rotulo, True, cor)
            rect = texto.get_rect(center=(LARGURA // 2, base_y + i * 70))

            if selecionada:
                painel(self.tela, rect.inflate(60, 22), cor, alpha=150)
            self.tela.blit(texto, rect)


    def desenhar_cartao(self, titulo, cor_titulo, linhas):
        """Cartao central usado na transicao, no game over e na vitoria."""
        render_titulo = texto_com_sombra(self.fonte_grande, titulo, cor_titulo, 3)
        renders = [self.fonte.render(t, True, c) for t, c in linhas]

        altura = render_titulo.get_height() + sum(r.get_height() + 12 for r in renders)
        largura = max([render_titulo.get_width()] + [r.get_width() for r in renders]) + 90
        caixa = pygame.Rect(0, 0, largura, altura + 84)
        caixa.center = (LARGURA // 2, ALTURA // 2)

        escurecer = pygame.Surface((LARGURA, ALTURA), pygame.SRCALPHA)
        escurecer.fill((0, 0, 0, 120))
        self.tela.blit(escurecer, (0, 0))
        painel(self.tela, caixa, cor_titulo, alpha=190, raio=14)

        y = caixa.top + 30
        self.tela.blit(render_titulo, render_titulo.get_rect(midtop=(caixa.centerx, y)))
        y += render_titulo.get_height() + 24
        for r in renders:
            self.tela.blit(r, r.get_rect(midtop=(caixa.centerx, y)))
            y += r.get_height() + 12

    def desenhar_transicao(self):
        cfg = self.config
        meta = (f"derrote {NOME_BOSS}" if cfg["boss"]
                else f"abata {cfg['alvo']} inimigos")

        linhas = [(cfg["nome"], BRANCO), (meta, CINZA)]
        if cfg["vacas"]:
            linhas.append(("discos das vacas atiram: 3 tiros derrubam", VERDE))
        if cfg["meteoros"]:
            linhas.append(("planetas nao quebram no tiro: desvie", CINZA))
        linhas.append(("A/D ou setas movem     ESPACO atira", CINZA))

        # Unico lugar com os controles: some assim que a fase comeca
        self.desenhar_cartao(f"NIVEL {self.nivel}", cfg["cor"], linhas)

    def desenhar_barra_boss(self):
        largura_barra = 520
        x = (LARGURA - largura_barra) // 2
        fundo = pygame.Rect(x, 66, largura_barra, 22)
        pygame.draw.rect(self.tela, (48, 18, 24), fundo, border_radius=11)

        frac = self.boss.vida / Boss.VIDA_MAX
        if frac > 0:
            cheia = pygame.Rect(x, 66, max(6, int(largura_barra * frac)), 22)
            pygame.draw.rect(self.tela, VERMELHO if frac < 0.35 else LARANJA,
                             cheia, border_radius=11)
        pygame.draw.rect(self.tela, BRANCO, fundo, 2, border_radius=11)

    def desenhar_hud(self):
        """Barra superior enxuta: sem instrucoes durante a partida."""
        cfg = self.config
        fundo = pygame.Surface((LARGURA, 56), pygame.SRCALPHA)
        fundo.fill((*AZUL_ESCURO, 120))
        self.tela.blit(fundo, (0, 0))
        pygame.draw.line(self.tela, (50, 58, 95), (0, 56), (LARGURA, 56), 2)

        rotulo = self.fonte_pequena.render("PONTOS", True, CINZA)
        pontos = self.fonte.render(str(self.pontuacao), True, AMARELO)
        self.tela.blit(rotulo, (24, 6))
        self.tela.blit(pontos, (24, 26))

        nome = f"{self.nivel}. {cfg['nome']}"
        texto_nivel = self.fonte.render(nome, True, cfg["cor"])
        self.tela.blit(texto_nivel, texto_nivel.get_rect(center=(LARGURA // 2, 28)))

        if self.boss:
            self.desenhar_barra_boss()
            return

        # Progresso da fase: contador + barrinha
        alvo = cfg["alvo"]
        rotulo = self.fonte_pequena.render("ABATIDOS", True, CINZA)
        texto = self.fonte.render(f"{self.abatidos}/{alvo}", True, BRANCO)
        self.tela.blit(rotulo, rotulo.get_rect(topright=(LARGURA - 24, 6)))
        self.tela.blit(texto, texto.get_rect(topright=(LARGURA - 24, 26)))

        trilho = pygame.Rect(LARGURA - 260, 32, 140, 8)
        pygame.draw.rect(self.tela, (45, 50, 80), trilho, border_radius=4)
        frac = min(1.0, self.abatidos / alvo) if alvo else 0
        if frac > 0:
            cheia = pygame.Rect(trilho.left, trilho.top, int(trilho.width * frac), 8)
            pygame.draw.rect(self.tela, cfg["cor"], cheia, border_radius=4)

    def desenhar_game_over(self):
        self.desenhar_cartao("GAME OVER", VERMELHO, [
            (f"pontuacao {self.pontuacao}     nivel {self.nivel}", BRANCO),
            ("R repete o nivel     ENTER volta ao menu", CINZA),
        ])

    def desenhar_vitoria(self):
        self.desenhar_cartao("VOCE VENCEU", AMARELO, [
            (f"voce derrotou {NOME_BOSS}", BRANCO),
            (f"pontuacao final {self.pontuacao}", BRANCO),
            ("R joga de novo     ENTER volta ao menu", CINZA),
        ])

    def desenhar(self):
        # Cada estado tem seu fundo: o menu tem o proprio, as fases o da
        # fase. As estrelas passam por cima para dar sensacao de movimento.
        fundo = self.fundo_menu if self.estado == MENU else self.fundo
        if fundo is not None:
            self.tela.blit(fundo, (0, 0))
        else:
            self.tela.fill(PRETO)
        self.estrelas.desenhar(self.tela)

        if self.estado == MENU:
            self.desenhar_menu()
        else:
            if self.nave and self.estado == JOGANDO:
                self.nave.desenhar_propulsor(self.tela, self.t)
            self.todos_sprites.draw(self.tela)
            self.desenhar_hud()
            if self.estado == TRANSICAO:
                self.desenhar_transicao()
            elif self.estado == GAME_OVER:
                self.desenhar_game_over()
            elif self.estado == VITORIA:
                self.desenhar_vitoria()

        pygame.display.flip()

    # ------------------------------------------------------------- ciclo geral
    def executar(self):
        """Loop principal: eventos -> update -> desenho, travado em 60 FPS."""
        while self.rodando:
            self.relogio.tick(FPS)
            self.processar_eventos()
            self.atualizar()
            self.desenhar()

        pygame.quit()
