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

O workflow `.github/workflows/deploy-pages.yml` publica automaticamente a pasta `web/` no GitHub Pages.

## Como o código está organizado

- `web/index.html`: estrutura visual da página e pontos onde o JavaScript monta as telas.
- `web/styles.css`: tema, cores, responsividade e animações da interface.
- `web/app.js`: personagens, inimigos, Luz, dados, choques, turnos e telas de resultado.
- `web/assets/sprites`: imagens dos personagens e inimigos.
- `web/assets/sounds`: efeitos sonoros utilizados nas ações.
- `src/`: versão desktop original feita com Python e Pygame.
- `main.py`: ponto de entrada da versão desktop.

Os arquivos principais possuem comentários explicando o que cada bloco faz. Os arquivos de código-fonte Python já incluem docstrings e comentários sobre classes, herança, combate e efeitos.
