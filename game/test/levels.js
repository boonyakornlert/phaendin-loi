// How hard is each level? The same bot sits in the player's chair against two bots of that level. node test/levels.js <level> [games]
import { newGame, apply, score } from '../src/engine.js'; import { aiStep } from '../src/ai.js'; import { TRIBE_IDS } from '../src/rules.js';
const [diff = 'normal', n = 60] = process.argv.slice(2); let win = 0, turns = 0, T = TRIBE_IDS.length;
for (let g = 0; g < +n; g++) { const S = newGame({ size: 14, tribes: [TRIBE_IDS[g % T], TRIBE_IDS[(g + 1 + g % 3) % T], TRIBE_IDS[(g + 5) % T]].filter((t, i, a) => a.indexOf(t) === i), human: 0, diff, seed: g * 977 + 5 }); let c = {}; while (!S.over && S.turn < 70) { const p = S.cur; apply(S, aiStep(S, c)); if (S.cur !== p) c = {}; } win += (S.over ? S.over.winner : S.players.filter(p => p.alive).sort((a, b) => score(S, b.id) - score(S, a.id))[0].id) === 0; turns += S.turn; }
console.log(diff, 'player wins', Math.round(100 * win / n) + '% (33% = even), turns', Math.round(turns / n));
