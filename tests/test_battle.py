import unittest
from unittest.mock import patch

from src.batalha import SistemaBatalha
from src.carta_acao import CartaAcao
from src.personagem import Arqueiro


class SistemaBatalhaTests(unittest.TestCase):
    def setUp(self):
        self.battle = SistemaBatalha(Arqueiro())
        self.player = self.battle.jogador
        self.enemy = self.battle.inimigo

    def test_archer_ultimate_splits_total_damage_into_two_hits(self):
        self.enemy.adicionar_escudo(5)
        starting_hp = self.enemy.hp
        card = self.player.baralho[2]

        with patch.object(CartaAcao, "rolar_dado", return_value=15):
            event = self.battle._executar_acao_individual(self.player, self.enemy, card)

        self.assertEqual(event["rolagem"], 15)
        self.assertEqual(event["acertos"], [8, 7])
        self.assertEqual(event["absorvido"], 5)
        self.assertEqual(event["dano_hp"], 10)
        self.assertEqual(self.enemy.hp, starting_hp - 10)
        self.assertEqual(self.enemy.escudo, 0)

    def test_archer_focus_bonus_is_kept_until_next_attack(self):
        defense = self.player.baralho[1]
        attack = self.player.baralho[0]

        with patch.object(CartaAcao, "rolar_dado", return_value=6):
            self.battle._executar_acao_individual(self.player, self.enemy, defense)

        self.assertEqual(self.player.bonus_proximo_ataque, 3)

        with (
            patch.object(
                CartaAcao,
                "rolar_dado",
                autospec=True,
                side_effect=lambda _card, bonus=0: 5 + bonus,
            ),
            patch("src.batalha.random.random", return_value=.99),
        ):
            event = self.battle._executar_acao_individual(self.player, self.enemy, attack)

        self.assertEqual(event["rolagem"], 8)
        self.assertEqual(self.player.bonus_proximo_ataque, 0)


if __name__ == "__main__":
    unittest.main()
