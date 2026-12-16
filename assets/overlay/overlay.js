const board = document.querySelector('main');
const teams = [board.firstElementChild, board.lastElementChild];
const key = location.hash.slice(1);

function clock(seconds) {
  return Math.floor(seconds / 60) + ':' + String(seconds % 60).padStart(2, '0');
}

async function refresh() {
  try {
    const response = await fetch('/api/overlay', {
      headers: {Authorization: 'Bearer ' + key},
      credentials: 'omit',
      signal: AbortSignal.timeout(3000)
    });
    if (!response.ok) throw new Error('Overlay unavailable');
    const match = await response.json();
    board.hidden = !match.active;
    if (match.active) {
      match.teams.forEach((team, i) => {
        teams[i].querySelector('span').textContent = team.name;
        teams[i].querySelector('strong').textContent = team.score;
        teams[i].querySelector('small').textContent = team.penalties.map(clock).join(' · ');
      });
      board.querySelector('time').textContent = clock(match.clockSeconds);
      document.getElementById('period').textContent = 'P' + match.period;
    }
  } catch {
    board.hidden = true;
  } finally {
    setTimeout(refresh, 400);
  }
}

if (key) refresh();
