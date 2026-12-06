"""Componentes visuais pixel art e HUD inspirada em Library of Ruina."""
import pygame
from src.carta_acao import CartaAcao
from src.personagem import Personagem


# Paleta gótica inspirada em Library of Ruina (Project Moon)
COR_FUNDO = (22, 18, 24)
COR_PAINEL = (36, 29, 38)
COR_PAINEL_BORDA = (168, 132, 68)
COR_CARMESIM = (178, 38, 48)
COR_DOURADO = (226, 178, 68)
COR_PERGAMINHO = (238, 228, 206)
COR_TEXTO_SUAVE = (182, 170, 152)
COR_HP = (186, 46, 54)
COR_ESCUDO = (72, 132, 196)


class BotaoPixel:
    """Botão retangular com moldura dupla estilo pixel art."""

    def __init__(self, rect: pygame.Rect, texto: str, cor_fundo: tuple[int, int, int] = COR_CARMESIM):
        self.rect = rect
        self.texto = texto
        self.cor_fundo = cor_fundo

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font, mouse_pos: tuple[int, int], ativo: bool = True) -> None:
        hover = self.rect.collidepoint(mouse_pos) and ativo
        if not ativo:
            bg = (58, 52, 60)
            borda = (100, 94, 102)
        else:
            bg = tuple(min(255, c + 24) for c in self.cor_fundo) if hover else self.cor_fundo
            borda = COR_DOURADO

        pygame.draw.rect(surface, bg, self.rect)
        pygame.draw.rect(surface, borda, self.rect, 3)
        inner = self.rect.inflate(-6, -6)
        pygame.draw.rect(surface, (24, 18, 24), inner, 1)

        label = fonte.render(self.texto, False, COR_PERGAMINHO if ativo else (140, 135, 142))
        surface.blit(label, label.get_rect(center=self.rect.center))

    def foi_clicado(self, pos: tuple[int, int], ativo: bool = True) -> bool:
        return ativo and self.rect.collidepoint(pos)


class InterfaceBatalha:
    """Renderiza arena, barras de HP/Escudo, indicadores de Luz e Páginas de Combate."""

    def __init__(self, largura: int, altura: int):
        self.largura = largura
        self.altura = altura
        self.fonte_titulo = pygame.font.SysFont("couriernew", 26, bold=True)
        self.fonte_sub = pygame.font.SysFont("couriernew", 17, bold=True)
        self.fonte_corpo = pygame.font.SysFont("couriernew", 14)
        self.fonte_pequena = pygame.font.SysFont("couriernew", 12)

        self.btn_executar = BotaoPixel(pygame.Rect(690, 468, 240, 46), "INICIAR COMBATE [SPACE]", (168, 36, 46))
        self.btn_limpar = BotaoPixel(pygame.Rect(690, 524, 240, 38), "LIMPAR SELEÇÃO [R]", (68, 62, 76))

    def desenhar_fundo_biblioteca(self, surface: pygame.Surface) -> None:
        surface.fill(COR_FUNDO)
        # Estantes góticas estilizadas em pixel art no plano de fundo
        for x in range(40, self.largura - 40, 140):
            estante = pygame.Rect(x, 68, 108, 250)
            pygame.draw.rect(surface, (30, 24, 32), estante)
            pygame.draw.rect(surface, (54, 44, 52), estante, 2)
            for prateleira in range(95, 300, 42):
                pygame.draw.line(surface, (66, 52, 46), (x + 4, prateleira), (x + 104, prateleira), 3)
                for livro in range(x + 8, x + 96, 14):
                    cor_livro = (94, 34, 42) if (livro + prateleira) % 3 == 0 else (48, 62, 88)
                    pygame.draw.rect(surface, cor_livro, (livro, prateleira - 24, 10, 22))

        # Piso da arena
        pygame.draw.rect(surface, (32, 25, 30), (0, 318, self.largura, 110))
        pygame.draw.line(surface, COR_PAINEL_BORDA, (0, 318), (self.largura, 318), 3)

    def desenhar_painel_personagem(self, surface: pygame.Surface, p: Personagem, x: int, y: int, alinhar_direita: bool = False) -> None:
        largura_painel = 290
        painel = pygame.Rect(x, y, largura_painel, 84)
        pygame.draw.rect(surface, COR_PAINEL, painel)
        pygame.draw.rect(surface, COR_PAINEL_BORDA, painel, 2)

        nome_surf = self.fonte_sub.render(f"{p.nome}", False, COR_DOURADO)
        titulo_surf = self.fonte_pequena.render(p.titulo, False, COR_TEXTO_SUAVE)
        surface.blit(nome_surf, (x + 10, y + 6))
        surface.blit(titulo_surf, (x + 10, y + 26))

        # Barra de HP
        barra_bg = pygame.Rect(x + 10, y + 46, 190, 16)
        pygame.draw.rect(surface, (20, 16, 20), barra_bg)
        ratio = p.hp / max(1, p.hp_max)
        barra_fg = pygame.Rect(x + 10, y + 46, int(190 * ratio), 16)
        pygame.draw.rect(surface, COR_HP, barra_fg)
        pygame.draw.rect(surface, COR_PERGAMINHO, barra_bg, 1)

        hp_txt = self.fonte_pequena.render(f"HP {p.hp}/{p.hp_max}", False, COR_PERGAMINHO)
        surface.blit(hp_txt, (x + 16, y + 47))

        # Escudo / Postura
        escudo_box = pygame.Rect(x + 208, y + 44, 72, 20)
        pygame.draw.rect(surface, (28, 44, 68), escudo_box)
        pygame.draw.rect(surface, COR_ESCUDO, escudo_box, 1)
        esc_txt = self.fonte_pequena.render(f"DEF:{p.escudo}", False, (168, 214, 255))
        surface.blit(esc_txt, (x + 214, y + 47))

        # Orbes de Luz (2 pontos por turno)
        luz_label = self.fonte_pequena.render("LUZ:", False, COR_DOURADO)
        surface.blit(luz_label, (x + 10, y + 66))
        for i in range(p.LUZ_MAXIMA):
            cx = x + 52 + i * 22
            cy = y + 72
            ativo = i < p.luz
            cor_orbe = COR_DOURADO if ativo else (62, 56, 66)
            pygame.draw.polygon(surface, cor_orbe, [(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)])
            pygame.draw.polygon(surface, COR_PERGAMINHO, [(cx, cy - 6), (cx + 6, cy), (cx, cy + 6), (cx - 6, cy)], 1)

    def obter_rects_cartas(self) -> list[pygame.Rect]:
        return [pygame.Rect(30 + i * 214, 445, 202, 136) for i in range(3)]

    def desenhar_carta(
        self,
        surface: pygame.Surface,
        carta: CartaAcao,
        rect: pygame.Rect,
        indice: int,
        mouse_pos: tuple[int, int],
        pode_usar: bool,
    ) -> None:
        hover = rect.collidepoint(mouse_pos) and pode_usar
        y_offset = -8 if hover else 0
        r = rect.move(0, y_offset)

        bg = (46, 38, 48) if pode_usar else (30, 26, 32)
        borda = COR_DOURADO if hover else (carta.cor_tema if pode_usar else (78, 72, 82))
        pygame.draw.rect(surface, bg, r)
        pygame.draw.rect(surface, borda, r, 3)

        # Cabeçalho da Página
        header = pygame.Rect(r.x + 4, r.y + 4, r.width - 8, 28)
        pygame.draw.rect(surface, carta.cor_tema if pode_usar else (55, 50, 58), header)

        custo_txt = self.fonte_sub.render(f"[{carta.custo_luz} LUZ]", False, COR_DOURADO)
        atalho_txt = self.fonte_pequena.render(f"Tecla {indice + 1}", False, COR_PERGAMINHO)
        surface.blit(custo_txt, (r.x + 10, r.y + 9))
        surface.blit(atalho_txt, (r.right - 64, r.y + 11))

        nome_txt = self.fonte_sub.render(carta.nome, False, COR_PERGAMINHO)
        tipo_txt = self.fonte_pequena.render(f"{carta.tipo.value} | Dado: {carta.intervalo_texto()}", False, COR_DOURADO)
        surface.blit(nome_txt, (r.x + 10, r.y + 38))
        surface.blit(tipo_txt, (r.x + 10, r.y + 60))

        # Quebra simples da descrição em 2 linhas
        palavras = carta.descricao.split()
        linha1, linha2 = "", ""
        for p in palavras:
            if len(linha1 + " " + p) <= 24:
                linha1 = (linha1 + " " + p).strip()
            else:
                linha2 = (linha2 + " " + p).strip()
        surface.blit(self.fonte_pequena.render(linha1, False, COR_TEXTO_SUAVE), (r.x + 10, r.y + 86))
        if linha2:
            surface.blit(self.fonte_pequena.render(linha2, False, COR_TEXTO_SUAVE), (r.x + 10, r.y + 104))
