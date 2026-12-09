"""Motor de regras do combate por turnos estilo Library of Ruina."""
import random
from src.carta_acao import CartaAcao
from src.enums import TipoAcao
from src.personagem import Personagem, Inimigo, RatoDoBeco, DefensorZwei, MaestroCarmesim


class SistemaBatalha:
    """Gerencia o fluxo de turnos, fila de páginas, choques de dados e fases."""

    def __init__(self, jogador: Personagem):
        self.jogador = jogador
        self.fase_atual = 1
        self.total_fases = 3
        self.inimigo: Inimigo = self._criar_inimigo_fase(self.fase_atual)
        self.turno = 1
        self.fila_jogador: list[CartaAcao] = []
        self.intencoes_inimigo: list[CartaAcao] = []
        self.log: list[str] = []
        self.ultimo_choque: str = "Escolha suas Páginas (até 2 Luz) e inicie o combate!"
        self.preparar_novo_turno()

    def _criar_inimigo_fase(self, fase: int) -> Inimigo:
        if fase == 1:
            return RatoDoBeco()
        if fase == 2:
            return DefensorZwei()
        return MaestroCarmesim()

    def registrar_log(self, mensagem: str) -> None:
        self.log.append(mensagem)
        if len(self.log) > 6:
            self.log.pop(0)

    def preparar_novo_turno(self) -> None:
        """Inicia o turno restaurando 2 de Luz e revelando as intenções do inimigo."""
        self.jogador.iniciar_turno()
        self.inimigo.iniciar_turno()
        self.fila_jogador.clear()
        self.intencoes_inimigo = self.inimigo.planejar_turno()
        intencoes_txt = " + ".join(f"{c.nome} ({c.intervalo_texto()})" for c in self.intencoes_inimigo)
        self.registrar_log(f"--- Turno {self.turno} | {self.inimigo.nome} prepara: {intencoes_txt}")

    def adicionar_carta_jogador(self, indice_carta: int) -> tuple[bool, str]:
        """Adiciona uma Página à fila se o jogador tiver pontos de Luz suficientes."""
        baralho = self.jogador.baralho
        if indice_carta < 0 or indice_carta >= len(baralho):
            return False, "Página inválida."
        carta = baralho[indice_carta]
        if not self.jogador.gastar_luz(carta.custo_luz):
            return False, "Luz insuficiente! (Máx. 2 pontos por turno)"
        self.fila_jogador.append(carta)
        return True, f"Página selecionada: {carta.nome} ({carta.custo_luz} Luz)"

    def limpar_selecao_jogador(self) -> None:
        """Remove todas as Páginas selecionadas e devolve os pontos de Luz."""
        for carta in self.fila_jogador:
            self.jogador.reembolsar_luz(carta.custo_luz)
        self.fila_jogador.clear()

    def _executar_acao_individual(
        self,
        autor: Personagem,
        alvo: Personagem,
        carta: CartaAcao,
        bonus_choque: int = 0,
    ) -> dict:
        """Resolve uma Página individual (ataque ou defesa) e retorna dados para animação."""
        mod_ataque = autor.consumir_modificadores_ataque() if carta.tipo != TipoAcao.DEFESA else 0
        rolagem = carta.rolar_dado(bonus=mod_ataque + bonus_choque)

        critico = False
        if carta.efeito_extra == "critico" and random.random() < 0.35:
            rolagem += 4
            critico = True
        acertos = (
            [(rolagem + 1) // 2, rolagem // 2]
            if carta.efeito_extra == "rajada"
            else [rolagem]
        )

        evento = {
            "autor": autor.nome,
            "carta": carta.nome,
            "tipo": carta.tipo,
            "rolagem": rolagem,
            "acertos": acertos,
            "dano_hp": 0,
            "absorvido": 0,
            "escudo_ganho": 0,
            "critico": critico,
            "extra": "",
        }

        if carta.tipo == TipoAcao.DEFESA:
            autor.adicionar_escudo(rolagem)
            evento["escudo_ganho"] = rolagem
            msg = f"{autor.nome} usa {carta.nome}: +{rolagem} Escudo."
        else:
            ignorar_parcial = carta.efeito_extra == "perfurar_escudo"
            resultados = [
                alvo.receber_dano(acerto, ignorar_escudo_parcial=ignorar_parcial)
                for acerto in acertos
            ]
            evento["dano_hp"] = sum(dano_hp for dano_hp, _ in resultados)
            evento["absorvido"] = sum(absorvido for _, absorvido in resultados)
            crit_txt = " CRÍTICO!" if critico else ""
            acertos_txt = f" [{'+'.join(str(acerto) for acerto in acertos)}]" if len(acertos) > 1 else ""
            msg = (
                f"{autor.nome} usa {carta.nome} ({rolagem}{acertos_txt}{crit_txt}) -> "
                f"{evento['dano_hp']} HP ({evento['absorvido']} bloq.)."
            )

        extra_msg = autor.aplicar_efeito_especial(carta, alvo, rolagem)
        if extra_msg:
            evento["extra"] = extra_msg
            msg += f" {extra_msg}"

        self.registrar_log(msg)
        return evento

    def resolver_turno(self) -> list[dict]:
        """Executa o choque de Páginas entre jogador e inimigo e avança o estado."""
        eventos: list[dict] = []
        pares = max(len(self.fila_jogador), len(self.intencoes_inimigo))

        for i in range(pares):
            if not self.jogador.esta_vivo or not self.inimigo.esta_vivo:
                break

            carta_j = self.fila_jogador[i] if i < len(self.fila_jogador) else None
            carta_i = self.intencoes_inimigo[i] if i < len(self.intencoes_inimigo) else None

            if carta_j and carta_i:
                # Choque de dados estilo Library of Ruina!
                dado_j = carta_j.rolar_dado()
                dado_i = carta_i.rolar_dado()
                self.ultimo_choque = (
                    f"CHOQUE: {carta_j.nome} [{dado_j}] vs {carta_i.nome} [{dado_i}]"
                )
                self.registrar_log(self.ultimo_choque)

                if dado_j >= dado_i:
                    eventos.append(self._executar_acao_individual(self.jogador, self.inimigo, carta_j, bonus_choque=1))
                    if self.inimigo.esta_vivo and carta_i.tipo == TipoAcao.DEFESA:
                        eventos.append(self._executar_acao_individual(self.inimigo, self.jogador, carta_i))
                else:
                    eventos.append(self._executar_acao_individual(self.inimigo, self.jogador, carta_i, bonus_choque=1))
                    if self.jogador.esta_vivo and carta_j.tipo == TipoAcao.DEFESA:
                        eventos.append(self._executar_acao_individual(self.jogador, self.inimigo, carta_j))
            elif carta_j:
                self.ultimo_choque = f"ATAQUE LIVRE: {self.jogador.nome} usa {carta_j.nome}"
                eventos.append(self._executar_acao_individual(self.jogador, self.inimigo, carta_j))
            elif carta_i:
                self.ultimo_choque = f"ATAQUE LIVRE: {self.inimigo.nome} usa {carta_i.nome}"
                eventos.append(self._executar_acao_individual(self.inimigo, self.jogador, carta_i))

        if self.jogador.esta_vivo and self.inimigo.esta_vivo:
            self.turno += 1
            self.preparar_novo_turno()

        return eventos

    def avancar_proxima_fase(self) -> bool:
        """Avança para a próxima Recepção recuperando 30% do HP do jogador."""
        if self.fase_atual >= self.total_fases:
            return False
        self.fase_atual += 1
        cura = int(self.jogador.hp_max * 0.30)
        self.jogador.curar(cura)
        self.inimigo = self._criar_inimigo_fase(self.fase_atual)
        self.turno = 1
        self.log.clear()
        self.registrar_log(f"Ato {self.fase_atual} iniciado! +{cura} HP recuperado antes da recepção.")
        self.preparar_novo_turno()
        return True
