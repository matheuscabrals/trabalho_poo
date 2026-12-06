"""Sistema de partículas pixel art, textos flutuantes e tremor de tela."""
import random
import pygame


class Particula:
    """Representa um pixel animado emitido durante impactos, escudos e magias."""

    def __init__(self, x: float, y: float, cor: tuple[int, int, int]):
        self.x = x
        self.y = y
        self.vx = random.uniform(-140, 140)
        self.vy = random.uniform(-180, 40)
        self.vida = random.uniform(0.35, 0.75)
        self.vida_max = self.vida
        self.tamanho = random.choice([4, 6, 8])
        self.cor = cor

    def atualizar(self, dt: float) -> bool:
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vy += 320 * dt  # Gravidade leve
        self.vida -= dt
        return self.vida > 0

    def desenhar(self, surface: pygame.Surface) -> None:
        rect = pygame.Rect(int(self.x), int(self.y), self.tamanho, self.tamanho)
        pygame.draw.rect(surface, self.cor, rect)


class TextoFlutuante:
    """Exibe números de dano, bloqueio ou cura subindo em pixel art."""

    def __init__(self, x: float, y: float, texto: str, cor: tuple[int, int, int]):
        self.x = x
        self.y = y
        self.texto = texto
        self.cor = cor
        self.vida = 1.15

    def atualizar(self, dt: float) -> bool:
        self.y -= 38 * dt
        self.vida -= dt
        return self.vida > 0

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font) -> None:
        sombra = fonte.render(self.texto, False, (15, 12, 18))
        frente = fonte.render(self.texto, False, self.cor)
        surface.blit(sombra, (int(self.x) + 2, int(self.y) + 2))
        surface.blit(frente, (int(self.x), int(self.y)))


class GerenciadorEfeitos:
    """Agrega partículas, textos flutuantes e screen shake."""

    def __init__(self):
        self.particulas: list[Particula] = []
        self.textos: list[TextoFlutuante] = []
        self.shake_tempo = 0.0
        self.shake_intensidade = 0

    def emitir_explosao(self, x: float, y: float, cor: tuple[int, int, int], qtd: int = 18) -> None:
        for _ in range(qtd):
            self.particulas.append(Particula(x, y, cor))

    def adicionar_texto(self, x: float, y: float, texto: str, cor: tuple[int, int, int]) -> None:
        self.textos.append(TextoFlutuante(x, y, texto, cor))

    def tremer_tela(self, duracao: float = 0.22, intensidade: int = 6) -> None:
        self.shake_tempo = duracao
        self.shake_intensidade = intensidade

    def atualizar(self, dt: float) -> None:
        self.particulas = [p for p in self.particulas if p.atualizar(dt)]
        self.textos = [t for t in self.textos if t.atualizar(dt)]
        if self.shake_tempo > 0:
            self.shake_tempo = max(0.0, self.shake_tempo - dt)

    def offset_camera(self) -> tuple[int, int]:
        if self.shake_tempo <= 0:
            return (0, 0)
        ox = random.randint(-self.shake_intensidade, self.shake_intensidade)
        oy = random.randint(-self.shake_intensidade, self.shake_intensidade)
        return (ox, oy)

    def desenhar(self, surface: pygame.Surface, fonte: pygame.font.Font) -> None:
        for p in self.particulas:
            p.desenhar(surface)
        for t in self.textos:
            t.desenhar(surface, fonte)
