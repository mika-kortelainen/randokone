// Suodatuksen ja arvonnan logiikka. Ei koske sivun rakenteeseen, jotta sen voi testata.
//
// Säännöt (docs/04-suodattimet-ja-arvonta.md):
// - Henkilö, jolta suodattimen tieto puuttuu, pysyy oletuksena mukana (P16).
//   Valinta "vain ne, joista tieto on" pudottaa hänet pois.
// - Arvonta on tasajakautunut ja käyttää selaimen kryptografista satunnaislähdettä (P18).

export interface Suodatettava {
  tunniste: string;
  lista: string | null;
  ika: number | null;
  kotikunta: string | null;
  kokemus: string;
  /** Vaalikaudella eduskunnasta poistunut, ei vuoden 2027 ehdokas. Piilotetaan oletuksena. */
  poistunut: boolean;
  vaihtanut: boolean | null;
  koulutustaso: string | null; // tason tunnus, "ei-luokiteltu" tai null
  koulutusEpavarma: boolean;
  poikkeamaosuus: number | null;
  /** Kannat lopullisissa äänestyksissä: äänestyksen tunnus -> kannan kirjain. Ladataan tarvittaessa. */
  aanet?: Record<string, string>;
}

export type Linjaluokka = "ei-koskaan" | "harvoin" | "usein";

/** Kanta lakiin yhden kirjaimen koodina: puolesta, vastaan, tyhjää, poissa. */
export const KANNAT = ["p", "v", "t", "x"] as const;
export type Kantakoodi = (typeof KANNAT)[number];

/**
 * Äänestysehto (P57). "nayta": mukaan vain ne, joiden kanta on valittujen joukossa, joten
 * henkilö ilman ääntä putoaa pois. "piilota": pois vain ne, joiden kanta on valittujen
 * joukossa, joten henkilö ilman ääntä pysyy mukana.
 */
export interface Aanestysehto {
  tunnus: string;
  tapa: "nayta" | "piilota";
  kannat: Kantakoodi[];
}

export interface Suodattimet {
  listat: string[]; // tyhjä = kaikki
  ikaMin: number | null;
  ikaMax: number | null;
  kunnat: string[];
  kokemukset: string[];
  vaihtanut: "kylla" | "ei" | null;
  koulutusVahintaan: string | null;
  linja: Linjaluokka[];
  vainTiedossa: boolean;
  myosPoistuneet: boolean;
  aanet: Aanestysehto[];
}

export const TYHJAT: Suodattimet = {
  listat: [],
  ikaMin: null,
  ikaMax: null,
  kunnat: [],
  kokemukset: [],
  vaihtanut: null,
  koulutusVahintaan: null,
  linja: [],
  vainTiedossa: false,
  myosPoistuneet: false,
  aanet: [],
};

// Koulutusasteet järjestyksessä (Tilastokeskus, Kansallinen koulutusluokitus 2016; P44).
export const KOULUTUSTASOT = [
  "perusaste",
  "toinen-aste",
  "erikoisammattikoulutusaste",
  "alin-korkea-aste",
  "alempi-korkeakouluaste",
  "ylempi-korkeakouluaste",
  "tutkijakoulutusaste",
];

// Ryhmälinjasta poikkeamisen luokkien raja: osuus vertailtavista äänestyksistä.
export const USEIN_RAJA = 0.01;

export function linjaluokka(osuus: number): Linjaluokka {
  if (osuus === 0) return "ei-koskaan";
  return osuus < USEIN_RAJA ? "harvoin" : "usein";
}

/** Palauttaa true, false tai null, kun tieto puuttuu eikä ehtoa voi arvioida. */
type Tulos = boolean | null;

function valinnassa(arvo: string | null, valitut: string[]): Tulos {
  if (valitut.length === 0) return true;
  return arvo === null ? null : valitut.includes(arvo);
}

function ikaEhto(ika: number | null, min: number | null, max: number | null): Tulos {
  if (min === null && max === null) return true;
  if (ika === null) return null;
  return (min === null || ika >= min) && (max === null || ika <= max);
}

function vaihtoEhto(vaihtanut: boolean | null, valinta: Suodattimet["vaihtanut"]): Tulos {
  if (valinta === null) return true;
  return vaihtanut === null ? null : vaihtanut === (valinta === "kylla");
}

function koulutusEhto(h: Suodatettava, vahintaan: string | null): Tulos {
  if (vahintaan === null) return true;
  if (h.koulutustaso === null || h.koulutustaso === "ei-luokiteltu") return null;
  const taso = KOULUTUSTASOT.indexOf(h.koulutustaso);
  const raja = KOULUTUSTASOT.indexOf(vahintaan);
  if (taso >= raja) return true;
  // Taso on "vähintään": todellinen taso voi olla korkeampi, joten ehtoa ei voi sulkea pois.
  return h.koulutusEpavarma ? null : false;
}

function linjaEhto(osuus: number | null, valitut: Linjaluokka[]): Tulos {
  if (valitut.length === 0) return true;
  return osuus === null ? null : valitut.includes(linjaluokka(osuus));
}

export function aanestysehto(h: Suodatettava, ehto: Aanestysehto): boolean {
  const kanta = h.aanet?.[ehto.tunnus] as Kantakoodi | undefined;
  const osuu = kanta !== undefined && ehto.kannat.includes(kanta);
  return ehto.tapa === "nayta" ? osuu : !osuu;
}

export function tayttaa(h: Suodatettava, s: Suodattimet): boolean {
  if (h.poistunut && !s.myosPoistuneet) return false;
  // Äänestysehdot eivät noudata sääntöä "tieto puuttuu, pysyy mukana" (P57).
  if (!s.aanet.every((ehto) => aanestysehto(h, ehto))) return false;
  const ehdot: Tulos[] = [
    valinnassa(h.lista, s.listat),
    ikaEhto(h.ika, s.ikaMin, s.ikaMax),
    valinnassa(h.kotikunta, s.kunnat),
    valinnassa(h.kokemus, s.kokemukset),
    vaihtoEhto(h.vaihtanut, s.vaihtanut),
    koulutusEhto(h, s.koulutusVahintaan),
    linjaEhto(h.poikkeamaosuus, s.linja),
  ];
  return ehdot.every((ehto) => (ehto === null ? !s.vainTiedossa : ehto));
}

export function suodata<T extends Suodatettava>(henkilot: T[], s: Suodattimet): T[] {
  return henkilot.filter((h) => tayttaa(h, s));
}

/** Montako henkilöä jää mukaan vain siksi, että jonkin käytössä olevan suodattimen tieto puuttuu. */
export function tietoPuuttuu(henkilot: Suodatettava[], s: Suodattimet): number {
  const mukana = suodata(henkilot, { ...s, vainTiedossa: false });
  const varmat = suodata(henkilot, { ...s, vainTiedossa: true });
  return mukana.length - varmat.length;
}

export function aktiivisia(s: Suodattimet): number {
  return (
    Number(s.listat.length > 0) +
    Number(s.ikaMin !== null || s.ikaMax !== null) +
    Number(s.kunnat.length > 0) +
    Number(s.kokemukset.length > 0) +
    Number(s.vaihtanut !== null) +
    Number(s.koulutusVahintaan !== null) +
    Number(s.linja.length > 0) +
    s.aanet.length
  );
}

// -- arvonta ---------------------------------------------------------------------------------

export type Satunnaislahde = (taulukko: Uint32Array<ArrayBuffer>) => Uint32Array<ArrayBuffer>;

/** Tasajakautunut kokonaisluku väliltä [0, n). Hylkäysotanta poistaa jakojäännöksen vinouman. */
export function satunnainen(n: number, lahde: Satunnaislahde): number {
  if (!Number.isInteger(n) || n <= 0) throw new RangeError("n on oltava positiivinen kokonaisluku");
  const raja = Math.floor(0x1_0000_0000 / n) * n;
  const puskuri = new Uint32Array(1);
  for (;;) {
    lahde(puskuri);
    if (puskuri[0] < raja) return puskuri[0] % n;
  }
}

export function arvo<T>(joukko: T[], lahde: Satunnaislahde): T | null {
  return joukko.length === 0 ? null : joukko[satunnainen(joukko.length, lahde)];
}

/** Fisher-Yates-sekoitus. Palauttaa uuden taulukon. */
export function sekoita<T>(joukko: T[], lahde: Satunnaislahde): T[] {
  const tulos = [...joukko];
  for (let i = tulos.length - 1; i > 0; i--) {
    const j = satunnainen(i + 1, lahde);
    [tulos[i], tulos[j]] = [tulos[j], tulos[i]];
  }
  return tulos;
}

// -- osoite ----------------------------------------------------------------------------------

/** Suodatinvalinnat osoitteen kyselyosaksi. Arvonnan tulosta ei tallenneta (P18). */
export function osoitteeksi(s: Suodattimet): string {
  const p = new URLSearchParams();
  if (s.listat.length) p.set("lista", s.listat.join(","));
  if (s.ikaMin !== null) p.set("ika-min", String(s.ikaMin));
  if (s.ikaMax !== null) p.set("ika-max", String(s.ikaMax));
  if (s.kunnat.length) p.set("kunta", s.kunnat.join(","));
  if (s.kokemukset.length) p.set("kokemus", s.kokemukset.join(","));
  if (s.vaihtanut) p.set("vaihtanut", s.vaihtanut);
  if (s.koulutusVahintaan) p.set("koulutus", s.koulutusVahintaan);
  if (s.linja.length) p.set("linja", s.linja.join(","));
  if (s.vainTiedossa) p.set("vain-tiedossa", "1");
  if (s.myosPoistuneet) p.set("poistuneet", "1");
  for (const ehto of s.aanet) p.append("aan", ehtoTekstiksi(ehto));
  return p.toString();
}

/** Ehto osoitteessa: `<tunnus>:<n|p>:<kannat>`, esimerkiksi `2024-138-5:n:pv`. */
export function ehtoTekstiksi(ehto: Aanestysehto): string {
  return `${ehto.tunnus}:${ehto.tapa === "nayta" ? "n" : "p"}:${ehto.kannat.join("")}`;
}

export function ehtoTekstista(teksti: string): Aanestysehto | null {
  const osuma = /^(\d{4}-\d{1,3}-\d{1,3}):([np]):([pvtx]{1,4})$/.exec(teksti);
  if (!osuma) return null;
  const kannat = KANNAT.filter((k) => osuma[3].includes(k));
  return { tunnus: osuma[1], tapa: osuma[2] === "n" ? "nayta" : "piilota", kannat };
}

function luku(arvo: string | null): number | null {
  if (arvo === null || arvo.trim() === "") return null;
  const n = Number(arvo);
  return Number.isInteger(n) && n >= 0 && n <= 150 ? n : null;
}

function lista(arvo: string | null): string[] {
  return arvo ? arvo.split(",").filter(Boolean) : [];
}

export function osoitteesta(kysely: string): Suodattimet {
  const p = new URLSearchParams(kysely);
  const vaihtanut = p.get("vaihtanut");
  const koulutus = p.get("koulutus");
  const luokat: Linjaluokka[] = ["ei-koskaan", "harvoin", "usein"];
  return {
    listat: lista(p.get("lista")),
    ikaMin: luku(p.get("ika-min")),
    ikaMax: luku(p.get("ika-max")),
    kunnat: lista(p.get("kunta")),
    kokemukset: lista(p.get("kokemus")),
    vaihtanut: vaihtanut === "kylla" || vaihtanut === "ei" ? vaihtanut : null,
    koulutusVahintaan: koulutus && KOULUTUSTASOT.includes(koulutus) ? koulutus : null,
    linja: lista(p.get("linja")).filter((l): l is Linjaluokka => luokat.includes(l as Linjaluokka)),
    vainTiedossa: p.get("vain-tiedossa") === "1",
    myosPoistuneet: p.get("poistuneet") === "1",
    aanet: p
      .getAll("aan")
      .map(ehtoTekstista)
      .filter((e): e is Aanestysehto => e !== null)
      .slice(0, 10),
  };
}
