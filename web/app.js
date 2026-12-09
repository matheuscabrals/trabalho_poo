// Elemento principal onde todas as telas do jogo são renderizadas.
const app = document.getElementById("app");

// Dados das três classes jogáveis. Cada carta define custo de Luz, intervalo
// do dado e um efeito especial usado durante o combate.
const heroes = {
  guerreiro: {
    name: "Roland", title: "Guerreiro da Biblioteca", hpMax: 110, sprite: "./assets/sprites/guerreiro.png",
    cards: [
      { name: "Corte Preciso", type: "Ataque Básico", cost: 1, min: 5, max: 9, effect: "", description: "Golpe firme de espada." },
      { name: "Guarda de Aço", type: "Defesa / Postura", cost: 1, min: 6, max: 10, effect: "counter", description: "Escudo e contra-ataque de 3." },
      { name: "Dividir Horizontes", type: "Ataque Forte", cost: 2, min: 13, max: 19, effect: "break", description: "Corte pesado que reduz -2 do inimigo." }
    ]
  },
  mago: {
    name: "Angela", title: "Maga Bibliotecária", hpMax: 85, sprite: "./assets/sprites/mago.png",
    cards: [
      { name: "Chama Sombria", type: "Ataque Básico", cost: 1, min: 6, max: 10, effect: "", description: "Projétil arcano." },
      { name: "Barreira Rúnica", type: "Defesa / Postura", cost: 1, min: 5, max: 8, effect: "heal", description: "Escudo e recuperação de 4 HP." },
      { name: "Meteoro Carmesim", type: "Ataque Forte", cost: 2, min: 16, max: 23, effect: "pierce", description: "Explosão que atravessa metade do escudo." }
    ]
  },
  arqueiro: {
    name: "Netzach", title: "Arqueiro da Névoa", hpMax: 95, sprite: "./assets/sprites/arqueiro.png",
    cards: [
      { name: "Disparo Perfurante", type: "Ataque Básico", cost: 1, min: 5, max: 9, effect: "crit", description: "35% de crítico com +4 de dano." },
      { name: "Passo Evasivo", type: "Defesa / Postura", cost: 1, min: 5, max: 8, effect: "focus", description: "Escudo e +3 no próximo ataque." },
      { name: "Chuva de Prata", type: "Ataque Forte", cost: 2, min: 14, max: 21, effect: "double", description: "Rajada dupla." }
    ]
  }
};

// Dados dos três inimigos e das suas cartas de intenção.
const enemies = [
  {
    name: "Pete", title: "Ato I • Líder dos Ratos", hpMax: 65, sprite: "./assets/sprites/rato_beco.png",
    cards: [
      { name: "Estocada Suja", type: "Ataque Básico", cost: 1, min: 4, max: 7, effect: "" },
      { name: "Recuo Furtivo", type: "Defesa / Postura", cost: 1, min: 4, max: 7, effect: "" },
      { name: "Emboscada do Beco", type: "Ataque Forte", cost: 2, min: 10, max: 14, effect: "" }
    ]
  },
  {
    name: "Walter", title: "Ato II • Seção Zwei", hpMax: 90, sprite: "./assets/sprites/defensor_zwei.png",
    cards: [
      { name: "Corte Disciplinado", type: "Ataque Básico", cost: 1, min: 5, max: 8, effect: "" },
      { name: "Muralha Zwei", type: "Defesa / Postura", cost: 1, min: 6, max: 10, effect: "" },
      { name: "Investida de Escudo", type: "Ataque Forte", cost: 2, min: 12, max: 16, effect: "break" }
    ]
  },
  {
    name: "Argalia", title: "Ato III • O Maestro Carmesim", hpMax: 120, sprite: "./assets/sprites/maestro_carmesim.png",
    cards: [
      { name: "Nota Dissonante", type: "Ataque Básico", cost: 1, min: 6, max: 10, effect: "" },
      { name: "Véu da Reverberação", type: "Defesa / Postura", cost: 1, min: 6, max: 9, effect: "" },
      { name: "Grand Finale Carmesim", type: "Ataque Forte", cost: 2, min: 15, max: 20, effect: "break" }
    ]
  }
];

// Estado global da partida: personagem, fase, turno e fila de ações.
let game = null;
// Controla se os efeitos sonoros podem ser reproduzidos.
let soundEnabled = true;
// Bloqueia novas entradas enquanto as animações de um turno estão em execução.
let resolvingTurn = false;

function roll(min, max, bonus = 0) {
  // Sorteia um valor inteiro dentro da faixa da carta e aplica modificadores.
  return Math.max(1, Math.floor(Math.random() * (max - min + 1)) + min + bonus);
}

function makeFighter(template) {
  // Cria o estado atual de batalha a partir do modelo estático do personagem.
  return {
    ...template,
    hp: template.hpMax,
    shield: 0,
    light: 2,
    attackBonus: 0,
    attackPenalty: 0
  };
}

function showMenu() {
  // Tela inicial: cria o HTML do menu e registra o clique do botão principal.
  app.innerHTML = `
    <section class="screen hero-screen">
      <div class="book-frame">
        <p class="eyebrow">A Biblioteca abre suas portas</p>
        <h2>Library of Ruina:<br>Pixel Grimoire</h2>
        <p>Escolha seu bibliotecário, revele as intenções do inimigo e sobreviva às três Recepções em choques de dados por turnos.</p>
        <button id="enter" class="primary-button">Entrar na Biblioteca</button>
      </div>
    </section>`;
  document.getElementById("enter").addEventListener("click", showClasses);
}

function showClasses() {
  // Cria dinamicamente os cards das três classes a partir do objeto heroes.
  app.innerHTML = `
    <section class="screen">
      <h2 class="screen-title">Escolha seu bibliotecário</h2>
      <div class="class-grid">
        ${Object.entries(heroes).map(([key, hero]) => `
          <button class="class-card" data-class="${key}">
            <div class="class-art"><img src="${hero.sprite}" alt="${hero.name}"></div>
            <div class="class-body">
              <h3>${hero.name}</h3>
              <span class="role">${hero.title} • ${hero.hpMax} HP</span>
              <ul>${hero.cards.map(card => `<li><b>${card.name}</b>: ${card.description}</li>`).join("")}</ul>
            </div>
          </button>`).join("")}
      </div>
    </section>`;
  document.querySelectorAll(".class-card").forEach(button => {
    button.addEventListener("click", () => startGame(button.dataset.class));
  });
}

function startGame(heroKey) {
  // Inicializa uma nova partida com o herói escolhido e a primeira recepção.
  resolvingTurn = false;
  game = {
    heroKey,
    player: makeFighter(heroes[heroKey]),
    phase: 0,
    enemy: makeFighter(enemies[0]),
    enemyTurn: 0,
    turn: 1,
    selected: [],
    intentions: [],
    log: ["Escolha suas Páginas e inicie o combate."]
  };
  prepareTurn();
  renderBattle();
}

function planEnemy(enemy, phase) {
  // IA simples: escolhe cartas conforme a fase e o contador de turno.
  const cards = enemy.cards;
  if (phase === 0) {
    game.enemyTurn++;
    if (game.enemyTurn % 3 === 0) return [cards[2]];
    if (enemy.hp < enemy.hpMax * .45) return [cards[1], cards[0]];
    return [cards[0], Math.random() < .5 ? cards[0] : cards[1]];
  }
  if (phase === 1) {
    game.enemyTurn++;
    if (game.enemyTurn % 3 === 0) return [cards[2]];
    if (game.enemyTurn % 2 === 1) return [cards[1], cards[0]];
    return [cards[0], cards[1]];
  }
  game.enemyTurn++;
  return game.enemyTurn % 2 === 0 ? [cards[2]] : [cards[0], cards[1]];
}

function prepareTurn() {
  // Reinicia a Luz, reduz metade do escudo e revela as ações do inimigo.
  game.player.light = 2;
  game.player.shield = Math.floor(game.player.shield / 2);
  game.enemy.light = 2;
  game.enemy.shield = Math.floor(game.enemy.shield / 2);
  game.selected = [];
  game.intentions = planEnemy(game.enemy, game.phase);
}

function fighterBar(fighter, enemy = false) {
  // Gera as barras de HP, escudo e Luz usadas no painel de cada personagem.
  return `
    <p class="fighter-name">${fighter.name}</p>
    <p class="fighter-title">${fighter.title}</p>
    <div class="bar-row"><span>HP</span><div class="bar"><div class="bar-fill hp-fill" style="width:${fighter.hp / fighter.hpMax * 100}%"></div></div></div>
    <div class="bar-row"><span>DEF</span><div class="bar"><div class="bar-fill shield-fill" style="width:${Math.min(100, fighter.shield * 7)}%"></div></div></div>
    ${enemy ? "" : `<div class="light-row">${[0, 1].map(i => `<span class="light ${i < fighter.light ? "active" : ""}"></span>`).join("")}</div>`}
  `;
}

function renderBattle(clashText = "") {
  // Reconstrói a arena, os jogadores, as cartas e o histórico a cada interação.
  const player = game.player;
  const enemy = game.enemy;
  app.innerHTML = `
    <section class="screen battle-screen">
      <div class="battle-head">
        <article class="fighter">
          <img src="${player.sprite}" alt="${player.name}">
          <div class="fighter-info">${fighterBar(player)}</div>
        </article>
        <div class="turn-panel"><strong>Turno ${game.turn}</strong><span>Ato ${game.phase + 1} de 3</span></div>
        <article class="fighter enemy">
          <div class="fighter-info">
            ${fighterBar(enemy, true)}
            <div class="intent-row">${game.intentions.map(card => `<span class="intent">${card.name} • ${card.min}-${card.max}</span>`).join("")}</div>
          </div>
          <img src="${enemy.sprite}" alt="${enemy.name}">
        </article>
      </div>
      <div class="arena">
        <div class="arena-side"><img id="player-avatar" src="${player.sprite}" alt=""></div>
        <div class="clash" id="clash">${clashText || "Selecione até 2 Luz e execute o choque."}</div>
        <div class="arena-side"><img id="enemy-avatar" src="${enemy.sprite}" alt=""></div>
      </div>
      <div class="battle-bottom">
        <div>
          <div class="hand">
            ${player.cards.map((card, index) => `
              <button class="card-button ${game.selected.includes(index) ? "selected" : ""}" data-card="${index}" ${resolvingTurn || game.player.light < card.cost ? "disabled" : ""}>
                <span class="card-cost">${card.cost} Luz</span>
                <span class="card-type">${card.type}</span>
                <h4>${card.name}</h4>
                <p>${card.description}<br>Dado ${card.min}-${card.max}</p>
              </button>`).join("")}
          </div>
          <div class="combat-log">${game.log.slice(-5).map(line => `<div>${line}</div>`).join("")}</div>
        </div>
        <div class="actions">
          <button id="execute" class="primary-button" ${game.selected.length && !resolvingTurn ? "" : "disabled"}>Iniciar Choque</button>
          <button id="clear" class="secondary-button" ${game.selected.length && !resolvingTurn ? "" : "disabled"}>Limpar Seleção</button>
        </div>
      </div>
    </section>`;

  document.querySelectorAll(".card-button").forEach(button => {
    button.addEventListener("click", () => selectCard(Number(button.dataset.card)));
  });
  document.getElementById("clear").addEventListener("click", () => {
    if (resolvingTurn) return;
    game.selected = [];
    game.player.light = 2;
    renderBattle();
  });
  document.getElementById("execute").addEventListener("click", executeTurn);
}

function selectCard(index) {
  // Adiciona uma carta à seleção e remove o custo correspondente da Luz.
  const card = game.player.cards[index];
  if (game.player.light < card.cost) return;
  game.player.light -= card.cost;
  game.selected.push(index);
  playTone("click");
  renderBattle();
}

function receiveDamage(target, damage, pierce = false) {
  // Aplica o escudo antes do dano de HP. O efeito perfuração reduz metade do escudo.
  damage = Math.max(0, damage);
  let absorbed = 0;
  if (pierce && target.shield > 0) {
    const effectiveShield = Math.floor(target.shield / 2);
    absorbed = Math.min(effectiveShield, damage);
    target.shield = Math.max(0, target.shield - absorbed);
  } else {
    absorbed = Math.min(target.shield, damage);
    target.shield -= absorbed;
  }
  const hpDamage = damage - absorbed;
  target.hp = Math.max(0, target.hp - hpDamage);
  return { hpDamage, absorbed };
}

async function executeAction(actor, target, card, bonus = 0) {
  // Resolve uma ação individual: defesa, ataque, crítico ou efeito especial.
  let modifier = 0;
  if (card.type !== "Defesa / Postura") {
    modifier = actor.attackBonus - actor.attackPenalty;
    actor.attackBonus = 0;
    actor.attackPenalty = 0;
  }

  if (card.type === "Defesa / Postura") {
    const shield = roll(card.min, card.max);
    actor.shield += shield;
    if (card.effect === "heal") {
      const healed = Math.min(4, actor.hpMax - actor.hp);
      actor.hp += healed;
      game.log.push(`${actor.name} ganhou ${shield} de escudo e recuperou ${healed} HP.`);
    } else if (card.effect === "counter") {
      const counter = receiveDamage(target, 3);
      game.log.push(`${actor.name} ganhou ${shield} de escudo e contra-atacou ${target.name} por ${counter.hpDamage}.`);
    } else if (card.effect === "focus") {
      actor.attackBonus += 3;
      game.log.push(`${actor.name} ganhou ${shield} de escudo e mira +3 no próximo ataque.`);
    } else {
      game.log.push(`${actor.name} ganhou ${shield} de escudo.`);
    }
    playTone("defend");
    return;
  }

  let damageRoll = roll(card.min, card.max, modifier + bonus);
  let critical = false;
  if (card.effect === "crit" && Math.random() < .35) {
    damageRoll += 4;
    critical = true;
  }
  const hits = card.effect === "double"
    ? [Math.ceil(damageRoll / 2), Math.floor(damageRoll / 2)]
    : [damageRoll];
  const result = hits.reduce((total, hit) => {
    const hitResult = receiveDamage(target, hit, card.effect === "pierce");
    total.hpDamage += hitResult.hpDamage;
    total.absorbed += hitResult.absorbed;
    return total;
  }, { hpDamage: 0, absorbed: 0 });
  const hitSummary = hits.length > 1 ? ` (${hits.join(" + ")})` : "";
  game.log.push(`${actor.name} usa ${card.name}: ${damageRoll}${hitSummary}${critical ? " • crítico" : ""} • ${result.hpDamage} HP, ${result.absorbed} bloqueado.`);

  if (card.effect === "break") target.attackPenalty += 2;
  if (card.effect === "pierce") game.log.push("A magia atravessa metade do escudo.");
  playTone(card.effect === "pierce" ? "special" : "attack");
  renderBattle(`${critical ? "Crítico! " : ""}${actor.name} causou ${damageRoll} em ${target.name}`);
  await sleep(420);
}

async function executeTurn() {
  // Percorre os pares de cartas em choque e resolve jogador e inimigo em sequência.
  if (!game.selected.length || resolvingTurn) return;
  resolvingTurn = true;
  const selectedCards = game.selected.map(index => game.player.cards[index]);
  const enemyCards = game.intentions;
  const pairs = Math.max(selectedCards.length, enemyCards.length);
  renderBattle();

  for (let i = 0; i < pairs; i++) {
    if (game.player.hp <= 0 || game.enemy.hp <= 0) break;
    const playerCard = selectedCards[i] || null;
    const enemyCard = enemyCards[i] || null;

    if (playerCard && enemyCard) {
      const playerRoll = roll(playerCard.min, playerCard.max);
      const enemyRoll = roll(enemyCard.min, enemyCard.max);
      renderBattle(`Choque • ${playerCard.name} [${playerRoll}] vs ${enemyCard.name} [${enemyRoll}]`);
      playTone("clash");
      await sleep(650);

      if (playerRoll >= enemyRoll) {
        await executeAction(game.player, game.enemy, playerCard, 1);
        if (game.enemy.hp > 0 && enemyCard.type === "Defesa / Postura") await executeAction(game.enemy, game.player, enemyCard);
      } else {
        await executeAction(game.enemy, game.player, enemyCard, 1);
        if (game.player.hp > 0 && playerCard.type === "Defesa / Postura") await executeAction(game.player, game.enemy, playerCard);
      }
      renderBattle();
      await sleep(500);
    } else if (playerCard) {
      await executeAction(game.player, game.enemy, playerCard);
      renderBattle();
      await sleep(450);
    } else if (enemyCard) {
      await executeAction(game.enemy, game.player, enemyCard);
      renderBattle();
      await sleep(450);
    }
  }

  if (game.player.hp <= 0) {
    resolvingTurn = false;
    renderResult(false);
  } else if (game.enemy.hp <= 0) {
    resolvingTurn = false;
    if (game.phase === 2) renderResult(true);
    else showPhaseVictory();
  } else {
    resolvingTurn = false;
    game.turn++;
    prepareTurn();
    renderBattle();
  }
}

function showPhaseVictory() {
  // Recupera 30% do HP e apresenta o botão para avançar à próxima recepção.
  const heal = Math.floor(game.player.hpMax * .30);
  game.player.hp = Math.min(game.player.hpMax, game.player.hp + heal);
  app.innerHTML = `
    <section class="screen result-screen">
      <div class="result-box">
        <p class="eyebrow">Recepção concluída</p>
        <h2>Ato ${game.phase + 1} vencido</h2>
        <p>${game.enemy.name} foi derrotado. Você recuperou ${heal} HP antes da próxima recepção.</p>
        <button id="next-phase" class="primary-button">Avançar Recepção</button>
      </div>
    </section>`;
  document.getElementById("next-phase").addEventListener("click", () => {
    game.phase++;
    game.enemy = makeFighter(enemies[game.phase]);
    game.enemyTurn = 0;
    game.turn = 1;
    game.log = [`Ato ${game.phase + 1} iniciado.`];
    prepareTurn();
    renderBattle();
  });
}

function renderResult(victory) {
  // Exibe vitória final ou derrota e permite recomeçar pela seleção de classe.
  app.innerHTML = `
    <section class="screen result-screen">
      <div class="result-box">
        <p class="eyebrow">${victory ? "O Grimório está completo" : "Sua página se apagou"}</p>
        <h2>${victory ? "Vitória na Biblioteca" : "Derrota na Recepção"}</h2>
        <p>${victory ? "Todas as três Recepções foram vencidas." : "Reveja sua estratégia e tente uma nova combinação de Páginas."}</p>
        <button id="restart" class="primary-button">Voltar ao início</button>
      </div>
    </section>`;
  document.getElementById("restart").addEventListener("click", showClasses);
}

// Promise usada para criar pequenas pausas entre choques e animações.
function sleep(ms) { return new Promise(resolve => setTimeout(resolve, ms)); }

function playTone(name) {
  // Toca o áudio correspondente ao evento visual ou combate.
  if (!soundEnabled) return;
  const map = {
    click: "click", clash: "clash", defend: "defend", attack: "attack",
    special: "special"
  };
  const audio = new Audio(`./assets/sounds/${map[name]}.ogg`);
  audio.volume = .42;
  audio.play().catch(() => {});
}

document.getElementById("sound-toggle").addEventListener("click", event => {
  soundEnabled = !soundEnabled;
  event.currentTarget.textContent = `Som: ${soundEnabled ? "On" : "Off"}`;
});

showMenu();
