"""Modelo de Carta / Página de Combate inspirada em Library of Ruina."""
import random
from dataclasses import dataclass
from src.enums import TipoAcao


@dataclass
class CartaAcao:
    """Representa uma Página de Combate com custo de Luz e intervalo de dado."""
    nome: str
    tipo: TipoAcao
    custo_luz: int
    dado_min: int
    dado_max: int
    descricao: str
    cor_tema: tuple[int, int, int]
    efeito_extra: str = ""

    def rolar_dado(self, bonus: int = 0) -> int:
        """Executa a rolagem de dado da Página somando eventuais bônus."""
        valor_base = random.randint(self.dado_min, self.dado_max)
        return max(1, valor_base + bonus)

    def intervalo_texto(self) -> str:
        """Retorna a faixa de valores do dado formatada (ex: '4-8')."""
        return f"{self.dado_min}-{self.dado_max}"
