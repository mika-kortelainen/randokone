// Äänestysten nimet vaalipiirisivun äänestysehtoja varten. Ladataan vain, kun ehtoja on.
import type { APIRoute } from "astro";
import { lait, osanNimi } from "../../lib/lait";

export const GET: APIRoute = () => {
  const tiedot: Record<string, { o: string; l: string; osa: string | null }> = {};
  for (const laki of lait()) {
    for (const a of laki.aanestykset) {
      tiedot[a.tunnus] = { o: laki.otsikko, l: laki.tunnus, osa: osanNimi(a) };
    }
  }
  return new Response(JSON.stringify(tiedot), {
    headers: { "Content-Type": "application/json; charset=utf-8" },
  });
};
