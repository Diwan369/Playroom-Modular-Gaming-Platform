(() => {
  const app = document.getElementById('app');
  const id = app.dataset.id;
  const csrf = app.dataset.csrf;
  const cells = [...document.querySelectorAll('.cell')];
  const message = document.getElementById('msg');
  const title = document.querySelector('.game-title');
  let aiTimer = null;

  const post = (path, body) => fetch(`/game/${id}/${path}/`, {
    method: 'POST',
    headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
    body: JSON.stringify(body || {})
  }).then(response => response.json());

  function showError() {
    window.clearTimeout(aiTimer);
    aiTimer = null;
    message.textContent = 'Could not reach the game. Please refresh and try again.';
  }

  function render(state) {
    const players = state.players;
    const playing = state.status === 'playing';
    const aiTurn = playing && players[state.turn - 1].is_ai;

    [1, 2].forEach(number => {
      const element = document.getElementById(`p${number}`);
      const player = players[number - 1];
      element.replaceChildren();
      const symbol = document.createElement('b');
      symbol.textContent = player.symbol;
      symbol.className = `player-symbol s${number}`;
      const name = document.createElement('span');
      name.className = 'player-name';
      name.textContent = player.name;
      const subtitle = document.createElement('span');
      subtitle.className = 'player-subtitle';
      subtitle.textContent = player.is_ai ? 'Computer' : `Player ${number}`;
      name.append(subtitle);
      element.append(symbol, name);
      element.classList.toggle('active', playing && state.turn === number);
      element.classList.toggle('won', state.winner === number);
    });

    cells.forEach((cell, index) => {
      const mark = state.board[index];
      cell.textContent = mark ? players[mark - 1].symbol : '';
      cell.className = `cell${mark ? ` s${mark}` : ''}${state.line && state.line.includes(index) ? ' win' : ''}`;
      cell.disabled = Boolean(mark) || !playing || aiTurn;
      cell.setAttribute('aria-label', mark
        ? `Square ${index + 1}, ${players[mark - 1].symbol}`
        : `Square ${index + 1}, empty`);
    });

    if (state.status === 'won') {
      title.textContent = `${players[state.winner - 1].name} wins.`;
    } else if (state.status === 'draw') {
      title.textContent = 'It is a draw.';
    } else {
      title.textContent = aiTurn ? `${players[state.turn - 1].name} is thinking.` : 'Your next move.';
    }

    if (state.error) {
      message.textContent = state.error;
    } else if (state.status === 'won') {
      message.textContent = `${players[state.winner - 1].name} wins!`;
    } else if (state.status === 'draw') {
      message.textContent = 'It is a draw.';
    } else {
      message.textContent = aiTurn ? `${players[state.turn - 1].name} is thinking…` : `${players[state.turn - 1].name}, your move.`;
    }

    if (aiTurn && aiTimer === null) {
      aiTimer = window.setTimeout(() => {
        aiTimer = null;
        post('ai').then(render).catch(showError);
      }, 450);
    } else if (!aiTurn) {
      window.clearTimeout(aiTimer);
      aiTimer = null;
    }
  }

  cells.forEach(cell => cell.addEventListener('click', () => {
    post('move', {cell: Number(cell.dataset.i)}).then(render).catch(showError);
  }));
  fetch(`/game/${id}/state/`).then(response => response.json()).then(render).catch(showError);
})();
