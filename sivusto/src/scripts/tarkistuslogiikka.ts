// Tarkistussivun säännöt ilman selainta, jotta ne voi testata. Säännöt ovat samat kuin
// rakennusvaiheen tarkistuksessa (rakennus/lait.py) ja viennin muoto sama kuin työkalussa
// tyokalut/hyvaksy.py.

export const AVAIN = "randokone-tarkistus";
export const MUOTO = 1;
export const ENIMMAISPITUUS = 200;
export const AIHEITA_ENINTAAN = 3;

export type Paatoslaji = "hyvaksy" | "palauta";

export interface Nahty {
  kuvaus: string;
  aiheet: string[];
}

export interface Paatos {
  asia: string;
  paatos: Paatoslaji;
  kuvaus: string;
  aiheet: string[];
  nahty: Nahty;
  huomautus?: string;
}

export type Paatokset = Record<string, Paatos>;

export type Virhe = "tyhja" | "pitka" | "piste" | "merkki" | "tavoite" | "aiheet" | "huomautus";

export function kuvausvirheet(kuvaus: string, aiheet: string[]): Virhe[] {
  const virheet: Virhe[] = [];
  const teksti = kuvaus.trim();
  if (!teksti) virheet.push("tyhja");
  else {
    if (teksti.length > ENIMMAISPITUUS) virheet.push("pitka");
    if (!teksti.endsWith(".")) virheet.push("piste");
    if (/[\n\r—]/.test(teksti)) virheet.push("merkki");
    if (teksti.toLowerCase().includes("tavoitteena")) virheet.push("tavoite");
  }
  if (aiheet.length < 1 || aiheet.length > AIHEITA_ENINTAAN || new Set(aiheet).size !== aiheet.length) {
    virheet.push("aiheet");
  }
  return virheet;
}

export function samat(a: string[], b: string[]): boolean {
  return a.length === b.length && a.every((arvo, i) => arvo === b[i]);
}

/** Päätös on ajan tasalla, jos tarkistaja näki saman kuvauksen ja samat aiheet kuin nyt. */
export function ajanTasalla(paatos: Paatos, nyt: Nahty): boolean {
  return paatos.nahty.kuvaus === nyt.kuvaus && samat(paatos.nahty.aiheet, nyt.aiheet);
}

function onPaatos(arvo: unknown): arvo is Paatos {
  if (typeof arvo !== "object" || arvo === null) return false;
  const p = arvo as Record<string, unknown>;
  const nahty = p.nahty as Record<string, unknown> | undefined;
  const lista = (x: unknown) => Array.isArray(x) && x.every((a) => typeof a === "string");
  return (
    typeof p.asia === "string" &&
    (p.paatos === "hyvaksy" || p.paatos === "palauta") &&
    typeof p.kuvaus === "string" &&
    lista(p.aiheet) &&
    typeof nahty === "object" &&
    nahty !== null &&
    typeof nahty.kuvaus === "string" &&
    lista(nahty.aiheet)
  );
}

/** Lukee tallennetut päätökset. Rikkinäinen tai vieras sisältö jätetään pois. */
export function lue(teksti: string | null): Paatokset {
  if (!teksti) return {};
  try {
    const tiedot = JSON.parse(teksti) as unknown;
    if (typeof tiedot !== "object" || tiedot === null) return {};
    const tulos: Paatokset = {};
    for (const [asia, arvo] of Object.entries(tiedot)) {
      if (onPaatos(arvo) && arvo.asia === asia) tulos[asia] = arvo;
    }
    return tulos;
  } catch {
    return {};
  }
}

export function laske(paatokset: Paatokset): { hyvaksy: number; palauta: number } {
  const arvot = Object.values(paatokset);
  return {
    hyvaksy: arvot.filter((p) => p.paatos === "hyvaksy").length,
    palauta: arvot.filter((p) => p.paatos === "palauta").length,
  };
}

/** Vietävä tiedosto: päätökset asian mukaan järjestettyinä. */
export function vienti(paatokset: Paatokset, luotu: string): string {
  const rivit = Object.values(paatokset).sort((a, b) => a.asia.localeCompare(b.asia, "fi", { numeric: true }));
  return `${JSON.stringify({ muoto: MUOTO, luotu, paatokset: rivit }, null, 1)}\n`;
}
