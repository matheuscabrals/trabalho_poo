# Pixel Grimoire

Jogo de combate tático por turnos em **Pixel Art** desenvolvido em **Python + Pygame**, inspirado na estética e no sistema de Páginas de Combate / Choque de Dados de *Library of Ruina* (Project Moon).

## Mecânicas Principais
- **3 Classes Jogáveis:** Guerreiro, Mago e Arqueiro — cada uma com atributos próprios, sprite pixel art exclusivo e 3 habilidades (Ataque Básico, Defesa e Ataque Forte).
- **Sistema de 2 Pontos de Luz por Turno:**
  - **Ataque Básico:** custa `1` ponto de Luz.
  - **Defesa / Postura:** custa `1` ponto de Luz.
  - **Ataque Forte (Especial):** custa `2` pontos de Luz.
- **Choque de Dados (Clash System):** As intenções do inimigo são reveladas no início do turno. Ao iniciar o combate, os dados das Páginas colidem e resolvem os efeitos em sequência.
- **3 Fases (Recepções):**
  1. **Ato I:** Pete, Líder dos Ratos (65 HP)
  2. **Ato II:** Walter, Defensor da Seção Zwei (90 HP)
  3. **Ato III:** Argalia, o Maestro Carmesim (120 HP)

## Como Executar Localmente (Desktop)
1. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```
2. Execute o jogo:
   ```bash
   python main.py
   ```

## Como Subir na Web (itch.io / GitHub Pages via Pygbag)
O código já utiliza `asyncio` (`await asyncio.sleep(0)`) no loop principal do `pygame`, estando 100% preparado para exportação WebAssembly com `pygbag`:
1. Na pasta raiz do projeto, execute:
   ```bash
   pygbag --build main.py
   ```
2. O `pygbag` gerará a pasta `build/web/` contendo `index.html`, `.wasm` e o pacote compactado `.apk` pronto para subir diretamente no **itch.io** (como projeto HTML) ou **GitHub Pages**!
3. Para testar localmente no navegador antes de publicar:
   ```bash
   pygbag main.py
   ```
   E acesse `http://localhost:8000`.
