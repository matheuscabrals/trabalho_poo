"""Enumerações utilizadas na arquitetura do jogo."""
from enum import Enum, auto


class EstadoJogo(Enum):
    """Define os estados possíveis da máquina de estados do jogo."""
    MENU = auto()
    SELECAO_CLASSE = auto()
    BATALHA = auto()
    VITORIA_FASE = auto()
    VITORIA_FINAL = auto()
    DERROTA = auto()


class TipoAcao(Enum):
    """Define as categorias das Páginas de Combate."""
    BASICO = "Ataque Básico"
    DEFESA = "Defesa / Postura"
    ESPECIAL = "Ataque Forte"


class ClasseHeroi(Enum):
    """Classes jogáveis disponíveis para o jogador."""
    GUERREIRO = "Guerreiro"
    MAGO = "Mago"
    ARQUEIRO = "Arqueiro"
