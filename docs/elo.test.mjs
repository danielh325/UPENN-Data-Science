import { test } from 'node:test';
import assert from 'node:assert/strict';
import { rate, chance, judge, regulars, START } from './elo.js';
import { games, teams } from './games.js';

const all = rate(games, teams.length), main = regulars(games, teams.length);
test('matches linearReg.py, which gives a home bonus on neutral courts too', () => { const old = rate(games.map((g) => [...g.slice(0, 5), 0]), teams.length), of = (n) => Math.round(old.now[teams.indexOf(n)]); assert.ok(Math.abs(of('South Carolina Gamecocks') - 2080) <= 1); assert.ok(Math.abs(of('Stanford Cardinal') - 2069) <= 1); });
test('ratings only move between teams, none appear from nowhere', () => assert.ok(Math.abs(all.now.reduce((a, b) => a + b, 0) / teams.length - START) < 1e-6));
test('chances mirror each other', () => { assert.equal(chance(0), .5); assert.ok(Math.abs(chance(150) + chance(-150) - 1) < 1e-12); });
test('a rating never uses the game it is about to predict', () => { const cut = 3000, short = rate(games.slice(0, cut), teams.length); assert.deepEqual([...short.before], [...all.before.slice(0, cut)]); });
test('it beats always picking the home team', () => { const j = judge(games, all.before, main); assert.ok(j.games > 1500); assert.ok(j.picked > j.homeWins + .05, `${j.picked} ${j.homeWins}`); });
