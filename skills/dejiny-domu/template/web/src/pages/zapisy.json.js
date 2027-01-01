// Seznam pramenů pro hledání na stránce Prameny: [klíč, název, datum, druh, kniha, místa, rok, domy].
import { recordList, podleData, houses, houseTitle, pojmy } from '../lib/data.js';
export const GET = () => new Response(JSON.stringify([...recordList].sort(podleData).map((r) => [r.key, r.title, r.date, r.kindName, r.volume || r.vdesc || '',
  [...r.houses.filter((s) => houses[s]).map((s) => houseTitle(houses[s])), r.village && pojmy.misto].filter(Boolean).join(', '),
  Number(/\d{4}/.exec(r.date)?.[0]) || Math.floor(r.sort / 1e4) || 0,
  [...r.houses, r.village && 'obec'].filter(Boolean)])), { headers: { 'content-type': 'application/json; charset=utf-8' } });
