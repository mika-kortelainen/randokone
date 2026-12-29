// Vaalipiirin henkilöiden kannat lopullisissa äänestyksissä: {tunniste: {äänestys: kanta}}.
// Kannat ovat yhden kirjaimen koodeja (p, v, t, x). Ladataan vain, kun äänestysehtoja on.
import type { APIRoute } from "astro";
import { kortti, vaalipiiri, vaalipiirit } from "../../../lib/aineisto";
import { KANTAKOODI } from "../../../lib/lait";

export function getStaticPaths() {
  return vaalipiirit().map((piiri) => ({ params: { piiri: piiri.tunnus } }));
}

export const GET: APIRoute = ({ params }) => {
  const tiedot: Record<string, Record<string, string>> = {};
  for (const h of vaalipiiri(params.piiri!).henkilot) {
    const omat = kortti(h.tunniste).lopulliset_aanestykset;
    if (omat.length === 0) continue;
    tiedot[h.tunniste] = Object.fromEntries(omat.map((o) => [o.tunnus, KANTAKOODI[o.kanta]]));
  }
  return new Response(JSON.stringify(tiedot), {
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
};
