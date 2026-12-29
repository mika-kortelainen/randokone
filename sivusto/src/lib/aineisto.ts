// Lukee rakennusvaiheen tulosteen sivuston rakennusaikana.
// Aineisto rakennetaan komennolla `python -m rakennus.rakenna` repositorion juuressa.

import { existsSync, readFileSync, readdirSync } from "node:fs";
import { resolve } from "node:path";
import type {
  Aihe,
  Kortti,
  Lakiaanestys,
  Meta,
  Tarkistusrivi,
  Vaalipiiri,
  VaalipiiriRivi,
} from "./tyypit";

export const TUETTU_MUOTOVERSIO = 1;

const HAKEMISTO = resolve(process.env.RANDOKONE_AINEISTO ?? "../rakennettu");

function lue<T>(polku: string): T {
  const koko = resolve(HAKEMISTO, polku);
  if (!existsSync(koko)) {
    throw new Error(
      `Rakennettua aineistoa ei löydy: ${koko}. Aja ensin "python -m rakennus.rakenna" repositorion juuressa.`,
    );
  }
  const tiedot = JSON.parse(readFileSync(koko, "utf-8"));
  if (tiedot.muotoversio !== TUETTU_MUOTOVERSIO) {
    throw new Error(
      `Aineiston muotoversio ${tiedot.muotoversio} ei ole tuettu (tuettu: ${TUETTU_MUOTOVERSIO}): ${polku}`,
    );
  }
  return tiedot as T;
}

export function meta(): Meta {
  return lue<Meta>("meta.json");
}

export function vaalipiirit(): VaalipiiriRivi[] {
  return lue<{ muotoversio: number; vaalipiirit: VaalipiiriRivi[] }>("vaalipiirit.json").vaalipiirit;
}

export function vaalipiiri(tunnus: string): Vaalipiiri {
  return lue<Vaalipiiri>(`vaalipiirit/${tunnus}.json`);
}

export function henkilotunnisteet(): string[] {
  return readdirSync(resolve(HAKEMISTO, "henkilot"))
    .filter((nimi) => nimi.endsWith(".json"))
    .map((nimi) => nimi.slice(0, -".json".length))
    .sort();
}

export function kortti(tunniste: string): Kortti {
  return lue<Kortti>(`henkilot/${tunniste}.json`);
}

let aanestysmuisti: Map<string, Lakiaanestys> | undefined;

/** Lopulliset äänestykset laeista, uusin ensin. */
export function lakiaanestykset(): Lakiaanestys[] {
  return lue<{ aanestykset: Lakiaanestys[] }>("aanestykset.json").aanestykset;
}

/** Lakien kuvaukset tarkistusta varten, esityksen oma tiivistelmä mukana. */
export function tarkistusrivit(): Tarkistusrivi[] {
  return lue<{ kuvaukset: Tarkistusrivi[] }>("tarkistus.json").kuvaukset;
}

/** Selkokielinen aiheluokitus järjestyksessä. */
export function aiheet(): Aihe[] {
  return lue<{ aiheet: Aihe[] }>("aanestykset.json").aiheet;
}

export function lakiaanestys(tunnus: string): Lakiaanestys | undefined {
  aanestysmuisti ??= new Map(lakiaanestykset().map((a) => [a.tunnus, a]));
  return aanestysmuisti.get(tunnus);
}
