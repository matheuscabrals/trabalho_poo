"""Gerenciador de sprites pixel art e efeitos sonoros com fallback seguro."""
from pathlib import Path
import pygame


class GerenciadorRecursos:
    """Carrega e armazena sprites e sons do jogo."""

    def __init__(self, base_dir: Path):
        self.base_dir = base_dir
        self.sprites: dict[str, pygame.Surface] = {}
        self.sons: dict[str, pygame.mixer.Sound] = {}
        self._som_habilitado = True

    def carregar_tudo(self) -> None:
        sprites_dir = self.base_dir / "assets" / "sprites"
        if sprites_dir.exists():
            for arquivo in sprites_dir.glob("*.png"):
                img = pygame.image.load(str(arquivo)).convert_alpha()
                self.sprites[arquivo.stem] = img

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            sons_dir = self.base_dir / "assets" / "sounds"
            if sons_dir.exists():
                arquivos = list(sons_dir.glob("*.ogg"))
                if not arquivos:
                    arquivos = list(sons_dir.glob("*.wav"))
                for arquivo in arquivos:
                    self.sons[arquivo.stem] = pygame.mixer.Sound(str(arquivo))
        except Exception:
            self._som_habilitado = False

    def obter_sprite(self, chave: str) -> pygame.Surface:
        if chave in self.sprites:
            return self.sprites[chave]
        fallback = pygame.Surface((96, 96), pygame.SRCALPHA)
        pygame.draw.rect(fallback, (178, 38, 48), (16, 16, 64, 64))
        return fallback

    def tocar_som(self, chave: str) -> None:
        if self._som_habilitado and chave in self.sons:
            try:
                self.sons[chave].play()
            except Exception:
                pass
