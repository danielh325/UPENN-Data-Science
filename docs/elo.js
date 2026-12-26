// The rating system from linearReg.py. Everyone starts at 1,500. Beat someone good, or win by a lot, and you rise more.
export const START = 1500, REGULAR = 13; // teams with fewer games than this mostly play in other divisions

/** Rate every team, game by game. Returns each team's path and what the ratings said before each game. */
export function rate(games, teamCount, { k = 32, home = 100 } = {}) {
  const now = new Float64Array(teamCount).fill(START), paths = Array.from({ length: teamCount }, () => [[0, START]]), before = new Float64Array(games.length);
  games.forEach(([day, h, a, hs, as, neutral], i) => {
    const edge = now[h] - now[a] + (neutral ? 0 : home), won = hs > as ? 1 : 0, step = k * Math.log(Math.abs(hs - as) + 1) * (won - chance(edge));
    before[i] = edge; now[h] += step; now[a] -= step; paths[h].push([day, now[h]]); paths[a].push([day, now[a]]);
  });
  return { now, paths, before };
}
export const chance = (edge) => 1 / (1 + 10 ** (-edge / 400));

export function regulars(games, teamCount) {
  const n = new Uint16Array(teamCount); for (const g of games) { n[g[1]]++; n[g[2]]++; }
  return Array.from(n, (v) => v >= REGULAR);
}
/** The first half of the season sets how many points one rating point is worth. The second half is the test. */
export function judge(games, before, main) {
  const real = games.map((g, i) => [g[3] - g[4], before[i], g[5]]).filter((_, i) => main[games[i][1]] && main[games[i][2]]), half = real.length >> 1;
  let xy = 0, xx = 0; for (const [m, e] of real.slice(0, half)) { xy += m * e; xx += e * e; }
  const points = xy / xx, test = real.slice(half), share = (f) => test.filter(f).length / test.length;
  return { points, games: test.length, picked: share(([m, e]) => (m > 0) === (e > 0)), homeWins: share(([m]) => m > 0), miss: test.reduce((s, [m, e]) => s + Math.abs(m - points * e), 0) / test.length };
}
