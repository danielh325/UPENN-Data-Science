import { rate, chance, judge, regulars, START } from './elo.js';
import { games, teams, first } from './games.js';

const $ = (id) => document.getElementById(id), main = regulars(games, teams.length), last = games.at(-1)[0], shown = teams.map((_, i) => i).filter((i) => main[i]);
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, find = (name) => { const q = name.trim().toLowerCase(); if (!q) return -1; const at = (f) => shown.find((i) => f(teams[i].toLowerCase())) ?? -1; const exact = at((t) => t === q); return exact >= 0 ? exact : at((t) => t.startsWith(q)); };
const followed = ['South Carolina Gamecocks', 'Stanford Cardinal', 'NC State Wolfpack'].map((t) => teams.indexOf(t));
let model, score, day = last, hover = -1, running = 0;
const dateOf = (d) => new Date(Date.parse(`${first}T12:00:00Z`) + d * 864e5).toLocaleDateString('en-US', { month: 'short', day: 'numeric', timeZone: 'UTC' });
const by = (n) => Math.abs(n) < .5 ? 0 : Math.round(Math.abs(n));

// ---- the season --------------------------------------------------------
const canvas = $('lines'), g = canvas.getContext('2d'); let X, Y;
const upTo = (path) => { let lo = 0, hi = path.length; while (lo < hi) { const m = (lo + hi) >> 1; path[m][0] <= day ? lo = m + 1 : hi = m; } return path.slice(0, lo); };
function draw() {
  const w = canvas.clientWidth, h = canvas.clientHeight, dpr = Math.min(devicePixelRatio || 1, 2), narrow = w < 700; if (!w) return;
  if (canvas.width !== Math.round(w * dpr) || canvas.height !== Math.round(h * dpr)) { canvas.width = Math.round(w * dpr); canvas.height = Math.round(h * dpr); }
  g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h);
  const top = Math.max(...shown.map((i) => model.peak[i])), low = Math.min(...shown.map((i) => model.floor[i]));
  X = (d) => 2 + d / last * (w - (narrow ? 14 : 190)); Y = (r) => h - 30 - (r - low) / (top - low) * (h - 48);
  g.font = '600 14px Archivo, system-ui, sans-serif'; g.fillStyle = '#fff'; g.textAlign = 'left';
  for (const [m, d] of [['Nov', 0], ['Dec', 22], ['Jan', 53], ['Feb', 84], ['Mar', 112]]) g.fillText(m, X(d), h - 6);
  g.lineJoin = g.lineCap = 'round';
  const stroke = (i) => { const p = upTo(model.paths[i]); g.beginPath(); p.forEach(([d, r], n) => n ? g.lineTo(X(d), Y(r)) : g.moveTo(X(d), Y(r))); g.stroke(); return p.at(-1); };
  g.strokeStyle = '#26100a'; g.lineWidth = 1.1; g.globalAlpha = .5; for (const i of shown) if (!followed.includes(i)) stroke(i); g.globalAlpha = 1;
  const ends = [];
  for (const i of [...followed, ...(hover >= 0 && !followed.includes(hover) ? [hover] : [])]) { g.strokeStyle = '#fff3df'; g.lineWidth = i === hover ? 5.5 : 4; const [d, r] = stroke(i); g.beginPath(); g.arc(X(d), Y(r), 6, 0, 7); g.fillStyle = '#fff3df'; g.fill(); if (followed.includes(i)) ends.push([i, X(d), Y(r)]); }
  if (narrow) return; // on phones the names are in the list below the chart
  ends.sort((a, b) => a[2] - b[2]); let y = -99; g.font = '700 16px Archivo, system-ui, sans-serif'; g.lineWidth = 5; g.strokeStyle = '#c84c12';
  for (const [i, x, at] of ends) { y = Math.max(at + 5, y + 20); const t = short(teams[i]); g.strokeText(t, x + 14, y); g.fillStyle = '#fff'; g.fillText(t, x + 14, y); }
}
const short = (t) => (t.length > 26 ? `${t.slice(0, 25)}…` : t);
function when(d) { day = d; $('day').value = d; $('date').textContent = dateOf(d); draw(); }
function follow(i) {
  if (i >= 0 && !followed.includes(i)) { followed.push(i); if (followed.length > 6) followed.shift(); }
  $('followed').replaceChildren(...followed.map((t) => { const li = document.createElement('li'), b = document.createElement('button'); b.type = 'button'; b.textContent = `${teams[t]} ${Math.round(model.now[t]).toLocaleString('en')}`; b.setAttribute('aria-label', `Stop following ${teams[t]}`); b.onclick = () => { followed.splice(followed.indexOf(t), 1); follow(-1); }; li.append(b); return li; })); draw();
}
function stop() { cancelAnimationFrame(running); running = 0; $('play').textContent = 'Play the season'; }
function play() {
  if (running) return stop(); let from = day >= last ? 1 : day, start = 0; $('play').textContent = 'Pause';
  const tick = (t) => { start ||= t; const d = Math.min(last, from + (t - start) / 75); when(d); if (d < last) running = requestAnimationFrame(tick); else stop(); }; running = requestAnimationFrame(tick);
}
canvas.addEventListener('pointermove', (e) => {
  let best = 14, hit = -1, at; for (const i of shown) { const p = upTo(model.paths[i]); for (let n = 1; n < p.length; n++) { const x0 = X(p[n - 1][0]), x1 = X(p[n][0]); if (e.offsetX < x0 || e.offsetX > x1) continue; const y = Y(p[n - 1][1] + (p[n][1] - p[n - 1][1]) * (x1 > x0 ? (e.offsetX - x0) / (x1 - x0) : 1)), d = Math.abs(y - e.offsetY); if (d < best) { best = d; hit = i; at = p[n - 1][1]; } } }
  if (hit !== hover) { hover = hit; draw(); } const tip = $('tip'); tip.hidden = hit < 0; canvas.style.cursor = hit < 0 ? '' : 'pointer';
  if (hit >= 0) { tip.textContent = `${teams[hit]}, ${Math.round(at).toLocaleString('en')}`; tip.style.transform = `translate(${Math.min(canvas.clientWidth - tip.offsetWidth, Math.max(0, e.offsetX - tip.offsetWidth / 2))}px, ${Math.max(0, e.offsetY - 52)}px)`; }
});
canvas.addEventListener('pointerleave', () => { hover = -1; $('tip').hidden = true; draw(); });
canvas.addEventListener('click', () => { if (hover >= 0) follow(hover); });

// ---- one game ----------------------------------------------------------
function match() {
  const h = find($('home').value), a = find($('away').value), ok = h >= 0 && a >= 0 && h !== a, neutral = $('neutral').checked;
  for (const [id, i] of [['home', h], ['away', a]]) $(`${id}-r`).textContent = i < 0 ? 'Pick a team from the list.' : `Rating ${Math.round(model.now[i]).toLocaleString('en')}, number ${model.rank[i]} of ${shown.length}`;
  $('odds').parentElement.hidden = !ok; if (!ok) { $('call').textContent = h >= 0 && h === a ? 'Pick two different teams' : 'Pick two teams'; $('odds-text').textContent = $('met').textContent = ''; return; }
  const edge = model.now[h] - model.now[a] + (neutral ? 0 : model.home), p = chance(edge), m = score.points * edge, n = by(m), win = m >= 0 ? h : a, pct = Math.min(99, Math.max(1, Math.round(p * 100)));
  $('call').textContent = n ? `${teams[win]} by ${n}` : 'Too close to call'; $('odds').style.width = `${p * 100}%`; $('odds-text').textContent = `${teams[h]} ${pct}%, ${teams[a]} ${100 - pct}%`;
  const met = games.filter(([, x, y]) => (x === h && y === a) || (x === a && y === h)).map(([d, x, y, s, t]) => `${dateOf(d)}: ${teams[x]} ${s}, ${teams[y]} ${t}`);
  $('met').textContent = met.length ? `They played that season. ${met.join('. ')}.` : 'They did not play each other that season.';
}

// ---- tuning ------------------------------------------------------------
function work() {
  const k = +$('k').value, home = +$('adv').value; model = { home, ...rate(games, teams.length, { k, home }) };
  model.peak = model.paths.map((p) => Math.max(...p.map((q) => q[1]))); model.floor = model.paths.map((p) => Math.min(...p.map((q) => q[1])));
  model.rank = []; [...shown].sort((a, b) => model.now[b] - model.now[a]).forEach((i, n) => { model.rank[i] = n + 1; });
  score = judge(games, model.before, main); const pc = (v) => `${(v * 100).toFixed(1)}%`;
  $('k-out').textContent = k; $('adv-out').textContent = `${home} (${(home * score.points).toFixed(1)} points)`; $('picked').textContent = pc(score.picked); $('base').textContent = pc(score.homeWins); $('miss').textContent = `${score.miss.toFixed(1)} points`;
  $('tested').textContent = `Tested on ${score.games.toLocaleString('en')} games from the second half of the season, between teams with 13 or more games.`; follow(-1); match();
}

$('teams').append(...shown.map((i) => Object.assign(document.createElement('option'), { value: teams[i] })));
$('home').value = 'Duke Blue Devils'; $('away').value = 'North Carolina Tar Heels'; $('day').max = last;
$('find').addEventListener('submit', (e) => { e.preventDefault(); const i = find($('team').value); $('find-note').textContent = i < 0 ? 'No team by that name. Try the start of the school’s name.' : ''; if (i >= 0) { follow(i); $('team').value = ''; } });
$('play').addEventListener('click', play); $('day').addEventListener('input', (e) => { stop(); when(+e.target.value); });
for (const id of ['home', 'away', 'neutral']) $(id).addEventListener('input', match); $('swap').addEventListener('click', () => { [$('home').value, $('away').value] = [$('away').value, $('home').value]; match(); });
for (const id of ['k', 'adv']) $(id).addEventListener('input', work); $('default').addEventListener('click', () => { $('k').value = 32; $('adv').value = 100; work(); });
new ResizeObserver(draw).observe(canvas); work(); when(last); document.fonts.ready.then(draw);
if (!calm && location.hash !== '#still') setTimeout(() => { day = last; play(); }, 400);
