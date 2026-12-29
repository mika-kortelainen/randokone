// Rakennetun aineiston muoto. Sopimus on dokumentissa docs/09-rakennettu-aineisto.md.
// Tuntematon tieto on aina null, kenttä ei koskaan puutu.

export type Kokemus =
  | "istuva-kansanedustaja"
  | "aiemmin-valittu"
  | "aiemmin-ehdolla"
  | "ensikertalainen";

export interface Ryhmalinja {
  aanestyksia: number;
  jaa: number;
  ei: number;
  tyhjaa: number;
  poissa: number;
  vertailtavia: number;
  poikkeamia: number | null;
  poikkeamaosuus: number | null;
}

export interface Yhteenveto {
  tunniste: string;
  etunimi: string;
  sukunimi: string;
  syntymavuosi: number | null;
  ika_vaalivuonna: number | null;
  kotikunta: string | null;
  ammattinimike: string | null;
  lista: string | null;
  listan_vuosi: number | null;
  ehdokasnumero: number | null;
  eduskuntaryhma: string | null;
  istuva: boolean;
  ollut_kansanedustaja: boolean;
  kokemus: Kokemus;
  ehdokkuuksia: number;
  valittu_kertaa: number;
  puoluetta_vaihtanut: boolean | null;
  koulutustaso: string | null;
  koulutustaso_epavarma: boolean;
  ryhmalinja: Ryhmalinja | null;
}

export interface Lahde {
  tyyppi: string;
  nimi: string;
  url: string;
  haettu: string;
  arkistoitu_url?: string;
}

export interface Vaite {
  ominaisuus: string;
  arvo: string | number | Record<string, string | number>;
  alkaen?: string | null;
  paattyen?: string | null;
  alkupera: "tuotu" | "kuratoitu" | "itse-ilmoitettu";
  lahde: Lahde;
}

export interface Poikkeama {
  tunnus: string;
  pvm: string | null;
  asia: string | null;
  asian_otsikko: string | null;
  aanestysotsikko: string | null;
  kasittely: string | null;
  oma_aani: string;
  ryhma: string | null;
  ryhman_enemmisto: string | null;
  lahde: string;
}

export type Aani = "jaa" | "ei" | "tyhjaa" | "poissa";
export type Kanta = "puolesta" | "vastaan" | "tyhjaa" | "poissa";

/** Lopullinen äänestys laista: laki hyväksyttiin tai hylättiin (docs/09). */
export interface Lakiaanestys {
  tunnus: string;
  pvm: string;
  asia: string;
  nimeke: string;
  osa: string | null;
  osan_nimeke: string | null;
  jaa: "hyvaksyy" | "hylkaa";
  aanestysotsikko: string;
  valiokunta: string | null;
  antaja: string | null;
  asiasanat: string[];
  paatos: string | null;
  tulos: { jaa: number; ei: number; tyhjia: number; poissa: number };
  ryhmat: Record<string, Record<Aani, number>>;
  ryhmat_yhtenaiset: boolean;
  kuvaus: string | null;
  kuvaus_tila: "luonnos" | "hyvaksytty" | null;
  kuvaus_lahde: string | null;
  aiheet: string[];
  asiakirja: string | null;
  lahde: string;
}

/** Yksi kuvaus tarkistussivulla (rakennettu/tarkistus.json). */
export interface Tarkistusrivi {
  asia: string;
  nimeke: string | null;
  valiokunta: string | null;
  kuvaus: string;
  aiheet: string[];
  tila: "luonnos" | "hyvaksytty";
  hyvaksyja: string | null;
  hyvaksytty: string | null;
  lahde: string;
  huomio: string | null;
  tiivistelma: string | null;
}

/** Selkokielinen aihe (data/kuvaukset/aiheet.yaml). */
export interface Aihe {
  tunnus: string;
  nimi: string;
  selite: string;
}

/** Yhden edustajan ääni lopullisessa äänestyksessä. */
export interface OmaAani {
  tunnus: string;
  aani: Aani;
  kanta: Kanta;
  ryhma: string | null;
  ryhman_enemmisto: Aani | null;
}

export interface Kortti {
  muotoversio: number;
  yhteenveto: Yhteenveto;
  puolueen_vaihdot: { vuodesta: number; listalta: string; vuoteen: number; listalle: string }[];
  ryhmalinjan_poikkeamat: Poikkeama[];
  lopulliset_aanestykset: OmaAani[];
  ulkoiset_tunnisteet: Record<string, string>;
  vaitteet: Vaite[];
}

export interface Vaalipiiri {
  muotoversio: number;
  tunnus: string;
  nimi: string;
  henkilot: Yhteenveto[];
}

export interface VaalipiiriRivi {
  tunnus: string;
  nimi: string;
  henkiloita: number;
  istuvia: number;
}

export interface Meta {
  muotoversio: number;
  rakennettu: string;
  vaali: { laji: string; vuosi: number };
  henkiloita: number;
  istuvia: number;
  vaalipiireja: number;
  ilman_vaalipiiria: string[];
  kattavuus: {
    aanestykset: { maara: number; alkaen: string | null; asti: string | null };
    lopulliset_aanestykset: {
      maara: number;
      asioita: number;
      kuvauksia: number;
      kuvauksia_hyvaksytty: number;
    };
    eduskuntavaalit: number[];
    ehdokkaat_2027: boolean;
    tutkintotasoja_luokiteltu: number;
  };
}
