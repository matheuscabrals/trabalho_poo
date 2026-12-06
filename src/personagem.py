"""Hierarquia de Personagens aplicando Abstração, Herança, Encapsulamento e Polimorfismo."""
from abc import ABC, abstractmethod
import random
from src.carta_acao import CartaAcao
from src.enums import TipoAcao


class Personagem(ABC):
    """Classe base abstrata para todos os combatentes (Heróis e Inimigos)."""

    LUZ_MAXIMA = 2

    def __init__(self, nome: str, titulo: str, hp_max: int, sprite_key: str):
        self._nome = nome
        self._titulo = titulo
        self._hp_max = hp_max
        self._hp = hp_max
        self._escudo = 0
        self._luz = self.LUZ_MAXIMA
        self._bonus_proximo_ataque = 0
        self._penalidade_ataque = 0
        self._sprite_key = sprite_key
        self._baralho: list[CartaAcao] = self.criar_baralho()

    # --- Encapsulamento via Properties ---
    @property
    def nome(self) -> str:
        return self._nome

    @property
    def titulo(self) -> str:
        return self._titulo

    @property
    def hp(self) -> int:
        return self._hp

    @property
    def hp_max(self) -> int:
        return self._hp_max

    @property
    def escudo(self) -> int:
        return self._escudo

    @property
    def luz(self) -> int:
        return self._luz

    @property
    def sprite_key(self) -> str:
        return self._sprite_key

    @property
    def baralho(self) -> list[CartaAcao]:
        return list(self._baralho)

    @property
    def esta_vivo(self) -> bool:
        return self._hp > 0

    @property
    def bonus_proximo_ataque(self) -> int:
        return self._bonus_proximo_ataque

    @property
    def penalidade_ataque(self) -> int:
        return self._penalidade_ataque

    # --- Métodos Abstratos (Contrato Polimórfico) ---
    @abstractmethod
    def criar_baralho(self) -> list[CartaAcao]:
        """Cada subclasse define suas próprias Páginas de Combate."""

    @abstractmethod
    def aplicar_efeito_especial(self, carta: CartaAcao, alvo: "Personagem", valor_rolado: int) -> str:
        """Aplica mecânicas únicas da classe ao executar uma Página."""

    # --- Métodos de Combate ---
    def iniciar_turno(self) -> None:
        """Restaura os 2 pontos de Luz no início do turno e decai metade do escudo."""
        self._luz = self.LUZ_MAXIMA
        self._escudo = self._escudo // 2

    def gastar_luz(self, quantidade: int) -> bool:
        """Consome pontos de Luz se houver saldo suficiente."""
        if quantidade <= self._luz:
            self._luz -= quantidade
            return True
        return False

    def reembolsar_luz(self, quantidade: int) -> None:
        """Devolve pontos de Luz ao desfazer uma seleção antes do turno."""
        self._luz = min(self.LUZ_MAXIMA, self._luz + quantidade)

    def adicionar_escudo(self, valor: int) -> None:
        """Adiciona pontos de bloqueio/postura defensiva."""
        self._escudo += max(0, valor)

    def adicionar_bonus_ataque(self, valor: int) -> None:
        self._bonus_proximo_ataque += valor

    def aplicar_penalidade_ataque(self, valor: int) -> None:
        self._penalidade_ataque += valor

    def consumir_modificadores_ataque(self) -> int:
        """Retorna o modificador líquido de ataque e limpa estados temporários."""
        mod = self._bonus_proximo_ataque - self._penalidade_ataque
        self._bonus_proximo_ataque = 0
        self._penalidade_ataque = 0
        return mod

    def receber_dano(self, dano: int, ignorar_escudo_parcial: bool = False) -> tuple[int, int]:
        """Aplica dano considerando o escudo atual. Retorna (dano_no_hp, dano_absorvido)."""
        dano = max(0, dano)
        if ignorar_escudo_parcial and self._escudo > 0:
            escudo_efetivo = self._escudo // 2
            absorvido = min(escudo_efetivo, dano)
            self._escudo = max(0, self._escudo - absorvido)
            dano_restante = dano - absorvido
        else:
            absorvido = min(self._escudo, dano)
            self._escudo -= absorvido
            dano_restante = dano - absorvido

        self._hp = max(0, self._hp - dano_restante)
        return dano_restante, absorvido

    def curar(self, valor: int) -> int:
        """Restaura HP até o limite máximo e retorna o total efetivamente curado."""
        antes = self._hp
        self._hp = min(self._hp_max, self._hp + max(0, valor))
        return self._hp - antes


# ==============================================================================
# SUBCLASSES DE HERÓI (3 CLASSES JOGÁVEIS)
# ==============================================================================

class Guerreiro(Personagem):
    """Classe Guerreiro: Alta resistência, contra-ataque defensivo e quebra de postura."""

    def __init__(self):
        super().__init__(
            nome="Roland",
            titulo="Guerreiro da Biblioteca",
            hp_max=110,
            sprite_key="guerreiro",
        )

    def criar_baralho(self) -> list[CartaAcao]:
        return [
            CartaAcao(
                nome="Corte Preciso",
                tipo=TipoAcao.BASICO,
                custo_luz=1,
                dado_min=5,
                dado_max=9,
                descricao="Golpe firme de espada (5-9 dano).",
                cor_tema=(185, 62, 62),
            ),
            CartaAcao(
                nome="Guarda de Aço",
                tipo=TipoAcao.DEFESA,
                custo_luz=1,
                dado_min=6,
                dado_max=10,
                descricao="Ganha 6-10 Escudo e devolve 3 de dano.",
                cor_tema=(74, 118, 178),
                efeito_extra="contra_ataque",
            ),
            CartaAcao(
                nome="Dividir Horizontes",
                tipo=TipoAcao.ESPECIAL,
                custo_luz=2,
                dado_min=13,
                dado_max=19,
                descricao="Corte pesado (13-19) que reduz -2 do ataque inimigo.",
                cor_tema=(212, 162, 56),
                efeito_extra="quebra_postura",
            ),
        ]

    def aplicar_efeito_especial(self, carta: CartaAcao, alvo: Personagem, valor_rolado: int) -> str:
        if carta.efeito_extra == "contra_ataque":
            alvo.receber_dano(3)
            return f"{self.nome} contra-ataca causando 3 de dano!"
        if carta.efeito_extra == "quebra_postura":
            alvo.aplicar_penalidade_ataque(2)
            return f"Postura de {alvo.nome} quebrada (-2 no próximo ataque)!"
        return ""


class Mago(Personagem):
    """Classe Mago: Alto dano arcano, barreira regenerativa e perfuração mágica."""

    def __init__(self):
        super().__init__(
            nome="Angela",
            titulo="Maga Bibliotecária",
            hp_max=85,
            sprite_key="mago",
        )

    def criar_baralho(self) -> list[CartaAcao]:
        return [
            CartaAcao(
                nome="Chama Sombria",
                tipo=TipoAcao.BASICO,
                custo_luz=1,
                dado_min=6,
                dado_max=10,
                descricao="Projétil arcano (6-10 dano).",
                cor_tema=(156, 76, 198),
            ),
            CartaAcao(
                nome="Barreira Rúnica",
                tipo=TipoAcao.DEFESA,
                custo_luz=1,
                dado_min=5,
                dado_max=8,
                descricao="Ganha 5-8 Escudo e recupera +4 HP.",
                cor_tema=(72, 152, 196),
                efeito_extra="regenerar",
            ),
            CartaAcao(
                nome="Meteoro Carmesim",
                tipo=TipoAcao.ESPECIAL,
                custo_luz=2,
                dado_min=16,
                dado_max=23,
                descricao="Explosão (16-23) que ignora 50% do escudo.",
                cor_tema=(218, 128, 48),
                efeito_extra="perfurar_escudo",
            ),
        ]

    def aplicar_efeito_especial(self, carta: CartaAcao, alvo: Personagem, valor_rolado: int) -> str:
        if carta.efeito_extra == "regenerar":
            curado = self.curar(4)
            return f"Runas restauram +{curado} HP de {self.nome}!"
        if carta.efeito_extra == "perfurar_escudo":
            return "Magia carmesim atravessa metade do escudo inimigo!"
        return ""


class Arqueiro(Personagem):
    """Classe Arqueiro: Críticos letais, postura evasiva que fortalece ataques e rajada dupla."""

    def __init__(self):
        super().__init__(
            nome="Netzach",
            titulo="Arqueiro da Névoa",
            hp_max=95,
            sprite_key="arqueiro",
        )

    def criar_baralho(self) -> list[CartaAcao]:
        return [
            CartaAcao(
                nome="Disparo Perfurante",
                tipo=TipoAcao.BASICO,
                custo_luz=1,
                dado_min=5,
                dado_max=9,
                descricao="Flecha veloz (5-9); 35% de Crítico (+4).",
                cor_tema=(68, 156, 92),
                efeito_extra="critico",
            ),
            CartaAcao(
                nome="Passo Evasivo",
                tipo=TipoAcao.DEFESA,
                custo_luz=1,
                dado_min=5,
                dado_max=8,
                descricao="Ganha 5-8 Escudo e +3 no próximo ataque.",
                cor_tema=(76, 138, 168),
                efeito_extra="foco",
            ),
            CartaAcao(
                nome="Chuva de Prata",
                tipo=TipoAcao.ESPECIAL,
                custo_luz=2,
                dado_min=14,
                dado_max=21,
                descricao="Rajada dupla precisa (14-21 dano total).",
                cor_tema=(212, 178, 64),
                efeito_extra="rajada",
            ),
        ]

    def aplicar_efeito_especial(self, carta: CartaAcao, alvo: Personagem, valor_rolado: int) -> str:
        if carta.efeito_extra == "foco":
            self.adicionar_bonus_ataque(3)
            return f"{self.nome} mira com precisão (+3 no próximo ataque)!"
        if carta.efeito_extra == "rajada":
            return "Duas flechas atingem o alvo em sequência!"
        return ""


# ==============================================================================
# SUBCLASSES DE INIMIGOS (3 FASES / RECEPÇÕES)
# ==============================================================================

class Inimigo(Personagem, ABC):
    """Classe base para os adversários das 3 Recepções da Biblioteca."""

    def __init__(self, nome: str, titulo: str, hp_max: int, sprite_key: str, fase: int):
        self._fase = fase
        self._turno_atual = 0
        super().__init__(nome=nome, titulo=titulo, hp_max=hp_max, sprite_key=sprite_key)

    @property
    def fase(self) -> int:
        return self._fase

    @abstractmethod
    def planejar_turno(self) -> list[CartaAcao]:
        """IA tática que seleciona ações respeitando o limite de 2 pontos de Luz."""

    def aplicar_efeito_especial(self, carta: CartaAcao, alvo: Personagem, valor_rolado: int) -> str:
        if carta.efeito_extra == "quebra_postura":
            alvo.aplicar_penalidade_ataque(2)
            return f"{self.nome} pressiona sua guarda (-2 no próximo ataque)!"
        return ""


class RatoDoBeco(Inimigo):
    """Fase 1: Adversário ágil com ataques rápidos e recuo defensivo."""

    def __init__(self):
        super().__init__(
            nome="Pete",
            titulo="Ato I • Líder dos Ratos",
            hp_max=65,
            sprite_key="rato_beco",
            fase=1,
        )

    def criar_baralho(self) -> list[CartaAcao]:
        return [
            CartaAcao("Estocada Suja", TipoAcao.BASICO, 1, 4, 7, "Ataque rápido (4-7).", (175, 65, 65)),
            CartaAcao("Recuo Furtivo", TipoAcao.DEFESA, 1, 4, 7, "Bloqueia 4-7 de dano.", (75, 115, 165)),
            CartaAcao("Emboscada do Beco", TipoAcao.ESPECIAL, 2, 10, 14, "Golpe traiçoeiro (10-14).", (205, 145, 55)),
        ]

    def planejar_turno(self) -> list[CartaAcao]:
        self._turno_atual += 1
        b = self._baralho
        if self._turno_atual % 3 == 0:
            return [b[2]]  # Especial (2 Luz)
        if self._hp < self._hp_max * 0.45:
            return [b[1], b[0]]  # Defesa + Básico
        return [b[0], random.choice([b[0], b[1]])]


class DefensorZwei(Inimigo):
    """Fase 2: Especialista em proteção que alterna escudos altos e contra-ofensiva."""

    def __init__(self):
        super().__init__(
            nome="Walter",
            titulo="Ato II • Seção Zwei",
            hp_max=90,
            sprite_key="defensor_zwei",
            fase=2,
        )

    def criar_baralho(self) -> list[CartaAcao]:
        return [
            CartaAcao("Corte Disciplinado", TipoAcao.BASICO, 1, 5, 8, "Corte firme (5-8).", (175, 65, 65)),
            CartaAcao("Muralha Zwei", TipoAcao.DEFESA, 1, 6, 10, "Escudo pesado (6-10).", (75, 125, 185)),
            CartaAcao("Investida de Escudo", TipoAcao.ESPECIAL, 2, 12, 16, "Impacto pesado (12-16).", (212, 158, 58), "quebra_postura"),
        ]

    def planejar_turno(self) -> list[CartaAcao]:
        self._turno_atual += 1
        b = self._baralho
        if self._turno_atual % 3 == 0:
            return [b[2]]
        if self._turno_atual % 2 == 1:
            return [b[1], b[0]]
        return [b[0], b[1]]


class MaestroCarmesim(Inimigo):
    """Fase 3 (Chefe Final): Maestro da Biblioteca com ataques rítmicos devastadores."""

    def __init__(self):
        super().__init__(
            nome="Argalia",
            titulo="Ato III • O Maestro Carmesim",
            hp_max=120,
            sprite_key="maestro_carmesim",
            fase=3,
        )

    def criar_baralho(self) -> list[CartaAcao]:
        return [
            CartaAcao("Nota Dissonante", TipoAcao.BASICO, 1, 6, 10, "Corte sônico (6-10).", (195, 52, 68)),
            CartaAcao("Véu da Reverberação", TipoAcao.DEFESA, 1, 6, 9, "Barreira sonora (6-9).", (82, 118, 188)),
            CartaAcao("Grand Finale Carmesim", TipoAcao.ESPECIAL, 2, 15, 20, "Sinfonia letal (15-20).", (226, 174, 62), "quebra_postura"),
        ]

    def planejar_turno(self) -> list[CartaAcao]:
        self._turno_atual += 1
        b = self._baralho
        if self._turno_atual % 2 == 0:
            return [b[2]]
        return [b[0], b[1]]
