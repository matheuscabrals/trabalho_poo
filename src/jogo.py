"""Controlador principal do jogo com máquina de estados e suporte Desktop + Web (Pygbag)."""
import asyncio
from pathlib import Path
import pygame

from src.batalha import SistemaBatalha
from src.efeitos import GerenciadorEfeitos
from src.enums import ClasseHeroi, EstadoJogo, TipoAcao
from src.interface import (
    BotaoPixel,
    COR_CARMESIM,
    COR_DOURADO,
    COR_FUNDO,
    COR_PAINEL,
    COR_PAINEL_BORDA,
    COR_PERGAMINHO,
    COR_TEXTO_SUAVE,
    InterfaceBatalha,
)
from src.personagem import Arqueiro, Guerreiro, Mago, Personagem
from src.recursos import GerenciadorRecursos


class Jogo:
    """Classe orquestradora do loop principal, eventos e renderização."""

    LARGURA = 960
    ALTURA = 600
    FPS = 60

    def __init__(self, base_dir: Path):
        pygame.init()
        self.tela = pygame.display.set_mode((self.LARGURA, self.ALTURA))
        pygame.display.set_caption("Library of Ruina: Pixel Grimoire")
        self.clock = pygame.time.Clock()

        self.recursos = GerenciadorRecursos(base_dir)
        self.recursos.carregar_tudo()

        self.ui = InterfaceBatalha(self.LARGURA, self.ALTURA)
        self.efeitos = GerenciadorEfeitos()

        self.estado = EstadoJogo.MENU
        self.batalha: SistemaBatalha | None = None
        self.rodando = True

        # Botões de Menu e Seleção
        self.btn_jogar = BotaoPixel(pygame.Rect(350, 390, 260, 54), "ENTRAR NA BIBLIOTECA", COR_CARMESIM)
        self.btns_classe = [
            (ClasseHeroi.GUERREIRO, BotaoPixel(pygame.Rect(65, 430, 250, 48), "ESCOLHER GUERREIRO", (168, 48, 54))),
            (ClasseHeroi.MAGO, BotaoPixel(pygame.Rect(355, 430, 250, 48), "ESCOLHER MAGO", (118, 58, 162))),
            (ClasseHeroi.ARQUEIRO, BotaoPixel(pygame.Rect(645, 430, 250, 48), "ESCOLHER ARQUEIRO", (54, 134, 78))),
        ]
        self.btn_continuar = BotaoPixel(pygame.Rect(340, 430, 280, 52), "PRÓXIMA RECEPÇÃO", COR_CARMESIM)
        self.btn_reiniciar = BotaoPixel(pygame.Rect(340, 430, 280, 52), "VOLTAR AO INÍCIO", COR_CARMESIM)

    def _criar_heroi(self, classe: ClasseHeroi) -> Personagem:
        if classe == ClasseHeroi.GUERREIRO:
            return Guerreiro()
        if classe == ClasseHeroi.MAGO:
            return Mago()
        return Arqueiro()

    def _iniciar_campanha(self, classe: ClasseHeroi) -> None:
        heroi = self._criar_heroi(classe)
        self.batalha = SistemaBatalha(heroi)
        self.efeitos = GerenciadorEfeitos()
        self.estado = EstadoJogo.BATALHA
        self.recursos.tocar_som("click")

    def _disparar_execucao_turno(self) -> None:
        if not self.batalha or not self.batalha.fila_jogador:
            return
        self.recursos.tocar_som("clash")
        eventos = self.batalha.resolver_turno()

        for ev in eventos:
            eh_jogador = ev["autor"] == self.batalha.jogador.nome
            alvo_x = 710 if eh_jogador else 240
            autor_x = 240 if eh_jogador else 710

            if ev["tipo"] == TipoAcao.DEFESA:
                self.recursos.tocar_som("defend")
                self.efeitos.emitir_explosao(autor_x, 250, (82, 168, 238), qtd=14)
                self.efeitos.adicionar_texto(autor_x - 30, 185, f"+{ev['escudo_ganho']} ESCUDO", (128, 206, 255))
            else:
                som = "special" if ev["tipo"] == TipoAcao.ESPECIAL else "attack"
                self.recursos.tocar_som(som)
                cor = (242, 188, 68) if ev["tipo"] == TipoAcao.ESPECIAL else (228, 58, 68)
                self.efeitos.emitir_explosao(alvo_x, 250, cor, qtd=22)
                self.efeitos.tremer_tela(0.24, 7 if ev["tipo"] == TipoAcao.ESPECIAL else 4)
                prefixo = "CRÍTICO! " if ev["critico"] else ""
                self.efeitos.adicionar_texto(alvo_x - 35, 180, f"{prefixo}-{ev['dano_hp']} HP", (255, 96, 96))

        if not self.batalha.jogador.esta_vivo:
            self.recursos.tocar_som("defeat")
            self.estado = EstadoJogo.DERROTA
        elif not self.batalha.inimigo.esta_vivo:
            self.recursos.tocar_som("victory")
            if self.batalha.fase_atual >= self.batalha.total_fases:
                self.estado = EstadoJogo.VITORIA_FINAL
            else:
                self.estado = EstadoJogo.VITORIA_FASE

    def processar_eventos(self) -> None:
        mouse_pos = pygame.mouse.get_pos()
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                self.rodando = False

            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                if self.estado == EstadoJogo.MENU:
                    if self.btn_jogar.foi_clicado(mouse_pos):
                        self.recursos.tocar_som("click")
                        self.estado = EstadoJogo.SELECAO_CLASSE

                elif self.estado == EstadoJogo.SELECAO_CLASSE:
                    for classe, btn in self.btns_classe:
                        if btn.foi_clicado(mouse_pos):
                            self._iniciar_campanha(classe)
                            break

                elif self.estado == EstadoJogo.BATALHA and self.batalha:
                    rects = self.ui.obter_rects_cartas()
                    for idx, rect in enumerate(rects):
                        if rect.collidepoint(mouse_pos):
                            ok, _ = self.batalha.adicionar_carta_jogador(idx)
                            if ok:
                                self.recursos.tocar_som("click")
                    if self.ui.btn_executar.foi_clicado(mouse_pos, bool(self.batalha.fila_jogador)):
                        self._disparar_execucao_turno()
                    elif self.ui.btn_limpar.foi_clicado(mouse_pos, bool(self.batalha.fila_jogador)):
                        self.batalha.limpar_selecao_jogador()
                        self.recursos.tocar_som("click")

                elif self.estado == EstadoJogo.VITORIA_FASE and self.batalha:
                    if self.btn_continuar.foi_clicado(mouse_pos):
                        self.recursos.tocar_som("click")
                        self.batalha.avancar_proxima_fase()
                        self.estado = EstadoJogo.BATALHA

                elif self.estado in (EstadoJogo.VITORIA_FINAL, EstadoJogo.DERROTA):
                    if self.btn_reiniciar.foi_clicado(mouse_pos):
                        self.recursos.tocar_som("click")
                        self.estado = EstadoJogo.SELECAO_CLASSE

            elif evento.type == pygame.KEYDOWN and self.estado == EstadoJogo.BATALHA and self.batalha:
                if evento.key in (pygame.K_1, pygame.K_KP1):
                    ok, _ = self.batalha.adicionar_carta_jogador(0)
                    if ok:
                        self.recursos.tocar_som("click")
                elif evento.key in (pygame.K_2, pygame.K_KP2):
                    ok, _ = self.batalha.adicionar_carta_jogador(1)
                    if ok:
                        self.recursos.tocar_som("click")
                elif evento.key in (pygame.K_3, pygame.K_KP3):
                    ok, _ = self.batalha.adicionar_carta_jogador(2)
                    if ok:
                        self.recursos.tocar_som("click")
                elif evento.key == pygame.K_r:
                    self.batalha.limpar_selecao_jogador()
                    self.recursos.tocar_som("click")
                elif evento.key in (pygame.K_SPACE, pygame.K_RETURN):
                    self._disparar_execucao_turno()

    def desenhar_menu(self, mouse_pos: tuple[int, int]) -> None:
        self.ui.desenhar_fundo_biblioteca(self.tela)
        moldura = pygame.Rect(140, 110, 680, 380)
        pygame.draw.rect(self.tela, COR_PAINEL, moldura)
        pygame.draw.rect(self.tela, COR_DOURADO, moldura, 3)

        titulo = self.ui.fonte_titulo.render("LIBRARY OF RUINA: PIXEL GRIMOIRE", False, COR_DOURADO)
        sub = self.ui.fonte_sub.render("RPG Tático de Turnos e Páginas de Combate", False, COR_CARMESIM)
        dica1 = self.ui.fonte_corpo.render("• Escolha entre Guerreiro, Mago ou Arqueiro.", False, COR_PERGAMINHO)
        dica2 = self.ui.fonte_corpo.render("• Gaste até 2 Pontos de Luz por turno (Básico/Defesa=1, Forte=2).", False, COR_PERGAMINHO)
        dica3 = self.ui.fonte_corpo.render("• Vença as 3 Recepções da Biblioteca em choques de dados!", False, COR_PERGAMINHO)

        self.tela.blit(titulo, titulo.get_rect(center=(480, 175)))
        self.tela.blit(sub, sub.get_rect(center=(480, 215)))
        self.tela.blit(dica1, (200, 265))
        self.tela.blit(dica2, (200, 295))
        self.tela.blit(dica3, (200, 325))

        self.btn_jogar.desenhar(self.tela, self.ui.fonte_sub, mouse_pos)

    def desenhar_selecao_classe(self, mouse_pos: tuple[int, int]) -> None:
        self.tela.fill(COR_FUNDO)
        titulo = self.ui.fonte_titulo.render("SELECIONE SUA CLASSE DE BIBLIOTECÁRIO", False, COR_DOURADO)
        self.tela.blit(titulo, titulo.get_rect(center=(480, 48)))

        cards_info = [
            (
                Guerreiro(),
                65,
                [
                    "HP: 110 | Estilo: Tanque/Choque",
                    "• Básico (1): Corte 5-9",
                    "• Defesa (1): Escudo 6-10 +3 dano",
                    "• Forte  (2): 13-19 + -2 atk inimigo",
                ],
            ),
            (
                Mago(),
                355,
                [
                    "HP: 85 | Estilo: Dano Arcano",
                    "• Básico (1): Chama 6-10",
                    "• Defesa (1): Escudo 5-8 +4 HP",
                    "• Forte  (2): 16-23 perfura escudo",
                ],
            ),
            (
                Arqueiro(),
                645,
                [
                    "HP: 95 | Estilo: Crítico/Foco",
                    "• Básico (1): Flecha 5-9 (35% crit)",
                    "• Defesa (1): Escudo 5-8 +3 prox atk",
                    "• Forte  (2): Rajada dupla 14-21",
                ],
            ),
        ]

        for heroi, x, linhas in cards_info:
            box = pygame.Rect(x, 95, 250, 315)
            pygame.draw.rect(self.tela, COR_PAINEL, box)
            pygame.draw.rect(self.tela, COR_PAINEL_BORDA, box, 2)

            sprite = self.recursos.obter_sprite(heroi.sprite_key)
            self.tela.blit(sprite, sprite.get_rect(center=(x + 125, 165)))

            nome = self.ui.fonte_sub.render(heroi.titulo, False, COR_DOURADO)
            self.tela.blit(nome, nome.get_rect(center=(x + 125, 228)))

            for idx, linha in enumerate(linhas):
                txt = self.ui.fonte_pequena.render(linha, False, COR_PERGAMINHO)
                self.tela.blit(txt, (x + 12, 258 + idx * 24))

        for _, btn in self.btns_classe:
            btn.desenhar(self.tela, self.ui.fonte_sub, mouse_pos)

    def desenhar_batalha(self, mouse_pos: tuple[int, int]) -> None:
        assert self.batalha is not None
        canvas = pygame.Surface((self.LARGURA, self.ALTURA))
        self.ui.desenhar_fundo_biblioteca(canvas)

        # Cabeçalho do Ato
        topo = pygame.Rect(0, 0, self.LARGURA, 44)
        pygame.draw.rect(canvas, (16, 12, 18), topo)
        pygame.draw.line(canvas, COR_DOURADO, (0, 44), (self.LARGURA, 44), 2)
        ato_txt = self.ui.fonte_sub.render(
            f"ATO {self.batalha.fase_atual}/{self.batalha.total_fases}  |  TURNO {self.batalha.turno}  |  {self.batalha.ultimo_choque}",
            False,
            COR_DOURADO,
        )
        canvas.blit(ato_txt, (24, 12))

        # Painéis de Status
        self.ui.desenhar_painel_personagem(canvas, self.batalha.jogador, 24, 56)
        self.ui.desenhar_painel_personagem(canvas, self.batalha.inimigo, 646, 56)

        # Intenções do Inimigo (estilo Library of Ruina)
        intencao_box = pygame.Rect(580, 150, 356, 48)
        pygame.draw.rect(canvas, (44, 24, 30), intencao_box)
        pygame.draw.rect(canvas, COR_CARMESIM, intencao_box, 2)
        int_str = " | ".join(f"{c.nome} ({c.intervalo_texto()})" for c in self.batalha.intencoes_inimigo)
        canvas.blit(self.ui.fonte_pequena.render("INTENÇÃO DO INIMIGO:", False, COR_DOURADO), (590, 156))
        canvas.blit(self.ui.fonte_pequena.render(int_str, False, COR_PERGAMINHO), (590, 174))

        # Fila planejada do Jogador
        fila_box = pygame.Rect(24, 150, 356, 48)
        pygame.draw.rect(canvas, (28, 34, 46), fila_box)
        pygame.draw.rect(canvas, COR_DOURADO, fila_box, 2)
        fila_str = (
            " -> ".join(f"{c.nome} ({c.custo_luz}L)" for c in self.batalha.fila_jogador)
            if self.batalha.fila_jogador
            else "Nenhuma Página selecionada (2 Luz livres)"
        )
        canvas.blit(self.ui.fonte_pequena.render("PÁGINAS PREPARADAS:", False, COR_DOURADO), (34, 156))
        canvas.blit(self.ui.fonte_pequena.render(fila_str, False, COR_PERGAMINHO), (34, 174))

        # Sprites Pixel Art na Arena
        spr_jogador = self.recursos.obter_sprite(self.batalha.jogador.sprite_key)
        spr_inimigo = self.recursos.obter_sprite(self.batalha.inimigo.sprite_key)
        canvas.blit(spr_jogador, spr_jogador.get_rect(center=(240, 268)))
        canvas.blit(spr_inimigo, spr_inimigo.get_rect(center=(710, 268)))

        # Pergaminho / Log de Combate
        log_box = pygame.Rect(24, 332, 912, 98)
        pygame.draw.rect(canvas, (28, 22, 30), log_box)
        pygame.draw.rect(canvas, COR_PAINEL_BORDA, log_box, 2)
        for idx, linha in enumerate(self.batalha.log[-4:]):
            cor = COR_DOURADO if idx == len(self.batalha.log[-4:]) - 1 else COR_TEXTO_SUAVE
            canvas.blit(self.ui.fonte_pequena.render(linha, False, cor), (36, 340 + idx * 21))

        # Cartas do Jogador
        rects = self.ui.obter_rects_cartas()
        for idx, carta in enumerate(self.batalha.jogador.baralho):
            pode_usar = self.batalha.jogador.luz >= carta.custo_luz
            self.ui.desenhar_carta(canvas, carta, rects[idx], idx, mouse_pos, pode_usar)

        # Botões de Ação
        tem_acao = len(self.batalha.fila_jogador) > 0
        self.ui.btn_executar.desenhar(canvas, self.ui.fonte_sub, mouse_pos, ativo=tem_acao)
        self.ui.btn_limpar.desenhar(canvas, self.ui.fonte_pequena, mouse_pos, ativo=tem_acao)

        # Efeitos Visuais
        self.efeitos.desenhar(canvas, self.ui.fonte_sub)

        ox, oy = self.efeitos.offset_camera()
        self.tela.fill(COR_FUNDO)
        self.tela.blit(canvas, (ox, oy))

    def desenhar_tela_resultado(self, titulo_txt: str, subtitulo_txt: str, botao: BotaoPixel, mouse_pos: tuple[int, int]) -> None:
        self.ui.desenhar_fundo_biblioteca(self.tela)
        box = pygame.Rect(180, 150, 600, 350)
        pygame.draw.rect(self.tela, COR_PAINEL, box)
        pygame.draw.rect(self.tela, COR_DOURADO, box, 3)

        t1 = self.ui.fonte_titulo.render(titulo_txt, False, COR_DOURADO)
        t2 = self.ui.fonte_corpo.render(subtitulo_txt, False, COR_PERGAMINHO)
        self.tela.blit(t1, t1.get_rect(center=(480, 235)))
        self.tela.blit(t2, t2.get_rect(center=(480, 290)))
        botao.desenhar(self.tela, self.ui.fonte_sub, mouse_pos)

    async def executar(self) -> None:
        """Loop principal assíncrono (compatível com Python Desktop e Pygbag Web)."""
        while self.rodando:
            dt = self.clock.tick(self.FPS) / 1000.0
            mouse_pos = pygame.mouse.get_pos()

            self.processar_eventos()
            self.efeitos.atualizar(dt)

            if self.estado == EstadoJogo.MENU:
                self.desenhar_menu(mouse_pos)
            elif self.estado == EstadoJogo.SELECAO_CLASSE:
                self.desenhar_selecao_classe(mouse_pos)
            elif self.estado == EstadoJogo.BATALHA:
                self.desenhar_batalha(mouse_pos)
            elif self.estado == EstadoJogo.VITORIA_FASE and self.batalha:
                self.desenhar_tela_resultado(
                    f"ATO {self.batalha.fase_atual} CONCLUÍDO!",
                    f"Você derrotou {self.batalha.inimigo.nome} e recuperou 30% de HP.",
                    self.btn_continuar,
                    mouse_pos,
                )
            elif self.estado == EstadoJogo.VITORIA_FINAL:
                self.desenhar_tela_resultado(
                    "VITÓRIA NA BIBLIOTECA!",
                    "Todas as 3 Recepções foram vencidas. O Grimório está completo!",
                    self.btn_reiniciar,
                    mouse_pos,
                )
            elif self.estado == EstadoJogo.DERROTA:
                self.desenhar_tela_resultado(
                    "SUA PÁGINA SE APAGOU...",
                    "Derrotado na Recepção. Tente uma nova estratégia!",
                    self.btn_reiniciar,
                    mouse_pos,
                )

            pygame.display.flip()
            await asyncio.sleep(0)

        pygame.quit()
