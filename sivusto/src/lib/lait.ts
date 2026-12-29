// Lait ja niiden lopulliset äänestykset sivuston rakennusaikana (päätösloki P55–P59).
// Yksi laki on yksi valtiopäiväasia. Useimmilla on yksi lopullinen äänestys, muutamilla
// äänestettiin lakiehdotuksista erikseen.

import { aiheet, henkilotunnisteet, kortti, lakiaanestykset, vaalipiiri, vaalipiirit } from "./aineisto";
import type { Aihe, Kanta, Lakiaanestys } from "./tyypit";
import { KESKENERAINEN, t } from "../tekstit/fi";

export const KANNAT: Kanta[] = ["puolesta", "vastaan", "tyhjaa", "poissa"];
export const KANTAKOODI: Record<Kanta, string> = { puolesta: "p", vastaan: "v", tyhjaa: "t", poissa: "x" };

export interface Laki {
  tunnus: string; // osoitteessa, esimerkiksi he-103-2024
  asia: string;
  nimeke: string;
  /** Selkokuvaus, jos sen saa näyttää (P58), muuten null. */
  kuvaus: string | null;
  tarkistamaton: boolean;
  kuvausLahde: string | null;
  /** Rivin otsikko: kuvaus tai lyhennetty virallinen nimi. */
  otsikko: string;
  valiokunta: string;
  /** Selkokieliset aiheet, jos ne saa näyttää (sama sääntö kuin kuvauksella, P58). */
  aiheet: Aihe[];
  antaja: string | null;
  asiasanat: string[];
  paatos: string | null;
  asiakirja: string | null;
  pvm: string;
  aanestykset: Lakiaanestys[];
  hajosi: boolean;
}

export interface Aanirivi {
  tunniste: string;
  nimi: string;
  ryhma: string | null;
  kanta: Kanta;
  poikkesi: boolean;
  piiri: string | null; // vaalipiirin tunnus
}

export function lakitunnus(asia: string): string {
  return asia
    .replace(/\s*vp$/, "")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "");
}

function naytettavaKuvaus(a: Lakiaanestys): string | null {
  return a.kuvaus && (a.kuvaus_tila === "hyvaksytty" || KESKENERAINEN) ? a.kuvaus : null;
}

/** Jakauma kantoina: Jaa on puolesta tai vastaan sen mukaan, mitä Jaa äänestyksessä tarkoitti. */
export function kannoiksi(
  jakauma: { jaa: number; ei: number; poissa: number; tyhjaa?: number; tyhjia?: number },
  jaa: Lakiaanestys["jaa"],
): Record<Kanta, number> {
  const hyvaksyy = jaa === "hyvaksyy";
  return {
    puolesta: hyvaksyy ? jakauma.jaa : jakauma.ei,
    vastaan: hyvaksyy ? jakauma.ei : jakauma.jaa,
    tyhjaa: jakauma.tyhjaa ?? jakauma.tyhjia ?? 0,
    poissa: jakauma.poissa,
  };
}

let lakimuisti: Laki[] | undefined;

/** Kaikki lait, uusin ensin. */
export function lait(): Laki[] {
  if (lakimuisti) return lakimuisti;
  const asioittain = new Map<string, Lakiaanestys[]>();
  for (const a of lakiaanestykset()) {
    asioittain.set(a.asia, [...(asioittain.get(a.asia) ?? []), a]);
  }
  const aihenimet = new Map(aiheet().map((a) => [a.tunnus, a]));
  lakimuisti = [...asioittain.values()].map((aanestykset) => {
    const eka = aanestykset[0];
    const kuvaus = naytettavaKuvaus(eka);
    const naytaAiheet = eka.kuvaus_tila === "hyvaksytty" || KESKENERAINEN;
    return {
      tunnus: lakitunnus(eka.asia),
      asia: eka.asia,
      nimeke: eka.nimeke,
      kuvaus,
      tarkistamaton: kuvaus !== null && eka.kuvaus_tila !== "hyvaksytty",
      kuvausLahde: eka.kuvaus_lahde,
      otsikko: kuvaus ?? t.lait.lyhenne(eka.nimeke),
      valiokunta: eka.valiokunta ?? t.lait.muuValiokunta,
      aiheet: naytaAiheet
        ? eka.aiheet.map((tunnus) => aihenimet.get(tunnus)).filter((a): a is Aihe => !!a)
        : [],
      antaja: eka.antaja,
      asiasanat: eka.asiasanat,
      paatos: eka.paatos,
      asiakirja: eka.asiakirja,
      pvm: eka.pvm,
      // Osat numerojärjestyksessä, koko esitystä koskeva äänestys ensin.
      aanestykset: [...aanestykset].sort((a, b) =>
        (a.osa ?? "").localeCompare(b.osa ?? "", "fi", { numeric: true }),
      ),
      hajosi: aanestykset.some((a) => !a.ryhmat_yhtenaiset),
    };
  });
  return lakimuisti;
}

export function laki(tunnus: string): Laki | undefined {
  return lait().find((l) => l.tunnus === tunnus);
}

let aanimuisti: Map<string, Aanirivi[]> | undefined;

/** Jokaisen äänestyksen äänet henkilöittäin, sukunimen mukaan. */
export function aanetAanestyksittain(): Map<string, Aanirivi[]> {
  if (aanimuisti) return aanimuisti;
  const piirit = new Map<string, string>();
  for (const p of vaalipiirit()) {
    for (const h of vaalipiiri(p.tunnus).henkilot) piirit.set(h.tunniste, p.tunnus);
  }
  aanimuisti = new Map();
  const henkilot = henkilotunnisteet()
    .map((tunniste) => kortti(tunniste))
    .sort((a, b) =>
      `${a.yhteenveto.sukunimi} ${a.yhteenveto.etunimi}`.localeCompare(
        `${b.yhteenveto.sukunimi} ${b.yhteenveto.etunimi}`,
        "fi",
      ),
    );
  for (const k of henkilot) {
    const y = k.yhteenveto;
    for (const oma of k.lopulliset_aanestykset) {
      const rivit = aanimuisti.get(oma.tunnus) ?? [];
      const omaJaaEi = oma.aani === "jaa" || oma.aani === "ei";
      const ryhmaJaaEi = oma.ryhman_enemmisto === "jaa" || oma.ryhman_enemmisto === "ei";
      rivit.push({
        tunniste: y.tunniste,
        nimi: `${y.etunimi} ${y.sukunimi}`,
        ryhma: oma.ryhma,
        kanta: oma.kanta,
        poikkesi: omaJaaEi && ryhmaJaaEi && oma.aani !== oma.ryhman_enemmisto,
        piiri: piirit.get(y.tunniste) ?? null,
      });
      aanimuisti.set(oma.tunnus, rivit);
    }
  }
  return aanimuisti;
}

/** Äänestyksen nimi laissa: lakiehdotuksen numero ja nimi, tai null kun äänestys koski koko lakia. */
export function osanNimi(a: Lakiaanestys): string | null {
  if (!a.osa) return null;
  return a.osan_nimeke ? `${t.lait.osa(a.osa)}: ${a.osan_nimeke}` : t.lait.osa(a.osa);
}
