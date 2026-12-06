# Pixel Grimoire

Jogo de combate tático por turnos em **Pixel Art** desenvolvido em **Python + Pygame**, inspirado na estética e no sistema de Páginas de Combate / Choque de Dados de *Library of Ruina* (Project Moon).

## Jogue agora

**[Abrir o jogo no GitHub Pages](https://matheuscabrals.github.io/trabalho_poo/)**

Escolha uma classe, monte sua combinação de Páginas e enfrente as três Recepções da Biblioteca diretamente pelo navegador.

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

## Versão Web
A interface web fica na pasta `web/` e usa HTML, CSS e JavaScript, sem Pygbag ou WebAssembly.

Para testar localmente:
```bash
python -m http.server 8000 --directory web
```

Depois acesse `http://localhost:8000`.

O workflow `.github/workflows/deploy-pages.yml` publica automaticamente a pasta `web/` no GitHub Pages.
