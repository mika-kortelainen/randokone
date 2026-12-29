import { describe, expect, it } from "vitest";
import {
  TYHJAT,
  ehtoTekstiksi,
  ehtoTekstista,
  type Aanestysehto,
  aktiivisia,
  arvo,
  linjaluokka,
  osoitteeksi,
  osoitteesta,
  satunnainen,
  sekoita,
  suodata,
  tietoPuuttuu,
  type Satunnaislahde,
  type Suodatettava,
  type Suodattimet,
} from "../src/scripts/suodatus";

// Kaikki henkilöt ovat keksittyjä.
function henkilo(tunniste: string, muutokset: Partial<Suodatettava> = {}): Suodatettava {
  return {
    tunniste,
    lista: "A",
    ika: 50,
    kotikunta: "Esimerkkilä",
    kokemus: "istuva-kansanedustaja",
    poistunut: false,
    vaihtanut: false,
    koulutustaso: "ylempi-korkeakouluaste",
    koulutusEpavarma: false,
    poikkeamaosuus: 0,
    ...muutokset,
  };
}

function suodattimet(muutokset: Partial<Suodattimet>): Suodattimet {
  return { ...TYHJAT, ...muutokset };
}

function tunnisteet(henkilot: Suodatettava[], s: Suodattimet): string[] {
  return suodata(henkilot, s).map((h) => h.tunniste);
}

/** Satunnaislähde, joka palauttaa annetut arvot järjestyksessä. */
function jono(...arvot: number[]): Satunnaislahde {
  let i = 0;
  return (taulukko) => {
    taulukko[0] = arvot[i++ % arvot.length];
    return taulukko;
  };
}

describe("suodatus", () => {
  const joukko = [
    henkilo("a"),
    henkilo("b", { lista: "B", ika: 30, kotikunta: "Toinenkylä" }),
    henkilo("c", { lista: null, ika: null, kotikunta: null }),
  ];

  it("ilman suodattimia kaikki ovat mukana", () => {
    expect(tunnisteet(joukko, TYHJAT)).toEqual(["a", "b", "c"]);
  });

  it("lista rajaa ja tuntematon pysyy oletuksena mukana", () => {
    expect(tunnisteet(joukko, suodattimet({ listat: ["B"] }))).toEqual(["b", "c"]);
  });

  it("vain tiedossa -valinta pudottaa tuntemattomat", () => {
    expect(tunnisteet(joukko, suodattimet({ listat: ["B"], vainTiedossa: true }))).toEqual(["b"]);
  });

  it("vain tiedossa -valinta ei vaikuta, jos suodatin ei ole käytössä", () => {
    expect(tunnisteet(joukko, suodattimet({ vainTiedossa: true }))).toEqual(["a", "b", "c"]);
  });

  it("ikäraja toimii molempiin suuntiin", () => {
    expect(tunnisteet(joukko, suodattimet({ ikaMin: 40 }))).toEqual(["a", "c"]);
    expect(tunnisteet(joukko, suodattimet({ ikaMax: 40 }))).toEqual(["b", "c"]);
    expect(tunnisteet(joukko, suodattimet({ ikaMin: 25, ikaMax: 35, vainTiedossa: true }))).toEqual([
      "b",
    ]);
  });

  it("useat suodattimet yhdistetään ja-ehdolla", () => {
    expect(tunnisteet(joukko, suodattimet({ listat: ["A", "B"], kunnat: ["Toinenkylä"] }))).toEqual([
      "b",
      "c",
    ]);
  });

  it("kertoo, montako on mukana vain puuttuvan tiedon vuoksi", () => {
    expect(tietoPuuttuu(joukko, suodattimet({ listat: ["B"] }))).toBe(1);
    expect(tietoPuuttuu(joukko, TYHJAT)).toBe(0);
  });

  it("puolueen vaihtaminen: ei laskettavissa on tuntematon", () => {
    const h = [
      henkilo("a", { vaihtanut: true }),
      henkilo("b", { vaihtanut: false }),
      henkilo("c", { vaihtanut: null }),
    ];
    expect(tunnisteet(h, suodattimet({ vaihtanut: "kylla" }))).toEqual(["a", "c"]);
    expect(tunnisteet(h, suodattimet({ vaihtanut: "ei", vainTiedossa: true }))).toEqual(["b"]);
  });

  it("poistuneet edustajat ovat oletuksena piilossa", () => {
    const h = [henkilo("a"), henkilo("b", { poistunut: true, kokemus: "aiemmin-valittu" })];
    expect(tunnisteet(h, TYHJAT)).toEqual(["a"]);
    expect(tunnisteet(h, suodattimet({ myosPoistuneet: true }))).toEqual(["a", "b"]);
  });
});

describe("koulutussuodatin", () => {
  const h = [
    henkilo("maisteri"),
    henkilo("ylioppilas", { koulutustaso: "toinen-aste" }),
    henkilo("vahintaan-yo", { koulutustaso: "toinen-aste", koulutusEpavarma: true }),
    henkilo("luokittelematon", { koulutustaso: "ei-luokiteltu", koulutusEpavarma: true }),
    henkilo("ei-tietoa", { koulutustaso: null }),
  ];
  const s = suodattimet({ koulutusVahintaan: "alempi-korkeakouluaste" });

  it("varma alempi taso putoaa pois", () => {
    expect(tunnisteet(h, s)).not.toContain("ylioppilas");
  });

  it("epävarma taso, luokittelematon ja tuntematon pysyvät mukana", () => {
    expect(tunnisteet(h, s)).toEqual(["maisteri", "vahintaan-yo", "luokittelematon", "ei-tietoa"]);
  });

  it("vain tiedossa -valinnalla jäävät vain varmasti ehdon täyttävät", () => {
    expect(tunnisteet(h, { ...s, vainTiedossa: true })).toEqual(["maisteri"]);
  });
});

describe("ryhmälinja", () => {
  it("luokittelee osuuden", () => {
    expect(linjaluokka(0)).toBe("ei-koskaan");
    expect(linjaluokka(0.0004)).toBe("harvoin");
    expect(linjaluokka(0.01)).toBe("usein");
    expect(linjaluokka(0.09)).toBe("usein");
  });

  it("suodattaa luokan mukaan ja pitää uudet ehdokkaat mukana", () => {
    const h = [
      henkilo("a", { poikkeamaosuus: 0 }),
      henkilo("b", { poikkeamaosuus: 0.05 }),
      henkilo("uusi", { poikkeamaosuus: null }),
    ];
    expect(tunnisteet(h, suodattimet({ linja: ["usein"] }))).toEqual(["b", "uusi"]);
    expect(tunnisteet(h, suodattimet({ linja: ["ei-koskaan", "harvoin"] }))).toEqual(["a", "uusi"]);
  });
});

describe("arvonta", () => {
  it("palauttaa indeksin väliltä", () => {
    expect(satunnainen(10, jono(25))).toBe(5);
    expect(satunnainen(1, jono(123456))).toBe(0);
  });

  it("hylkää arvot, jotka vinouttaisivat jakauman", () => {
    // n = 3: suurin hyväksytty arvo on 4294967295 - 1 (raja 4294967295 on 3:n monikerta).
    expect(satunnainen(3, jono(0xffff_ffff, 7))).toBe(1);
  });

  it("ei hyväksy tyhjää joukkoa", () => {
    expect(() => satunnainen(0, jono(1))).toThrow(RangeError);
    expect(arvo([], jono(1))).toBeNull();
  });

  it("on tasainen oikealla satunnaislähteellä", () => {
    const lahde: Satunnaislahde = (t) => crypto.getRandomValues(t);
    const laskuri = [0, 0, 0, 0];
    for (let i = 0; i < 40_000; i++) laskuri[satunnainen(4, lahde)]++;
    for (const maara of laskuri) expect(Math.abs(maara - 10_000)).toBeLessThan(500);
  });

  it("sekoitus säilyttää alkiot eikä muuta alkuperäistä", () => {
    const alku = ["a", "b", "c", "d", "e"];
    const sekoitettu = sekoita(alku, (t) => crypto.getRandomValues(t));
    expect([...sekoitettu].sort()).toEqual(alku);
    expect(alku).toEqual(["a", "b", "c", "d", "e"]);
  });
});

describe("osoite", () => {
  it("tyhjät suodattimet eivät tuota kyselyosaa", () => {
    expect(osoitteeksi(TYHJAT)).toBe("");
    expect(osoitteesta("")).toEqual(TYHJAT);
  });

  it("suodattimet säilyvät osoitteen kautta", () => {
    const s = suodattimet({
      listat: ["A", "B"],
      ikaMin: 30,
      ikaMax: 60,
      kunnat: ["Esimerkkilä"],
      kokemukset: ["ensikertalainen"],
      vaihtanut: "ei",
      koulutusVahintaan: "toinen-aste",
      linja: ["harvoin", "usein"],
      vainTiedossa: true,
      myosPoistuneet: true,
    });
    expect(osoitteesta(osoitteeksi(s))).toEqual(s);
  });

  it("virheelliset arvot ohitetaan", () => {
    const s = osoitteesta("ika-min=abc&ika-max=-5&vaihtanut=ehka&koulutus=keksitty&linja=usein,outo");
    expect(s).toEqual(suodattimet({ linja: ["usein"] }));
  });

  it("laskee käytössä olevat suodattimet", () => {
    expect(aktiivisia(TYHJAT)).toBe(0);
    expect(aktiivisia(suodattimet({ listat: ["A"], ikaMin: 30, ikaMax: 40 }))).toBe(2);
  });
});

describe("äänestysehdot (P57)", () => {
  const perus = {
    lista: "A",
    ika: 40,
    kotikunta: "Esimerkkilä",
    kokemus: "istuva-kansanedustaja",
    poistunut: false,
    vaihtanut: false,
    koulutustaso: null,
    koulutusEpavarma: false,
    poikkeamaosuus: 0,
  };
  const joukko: Suodatettava[] = [
    { ...perus, tunniste: "puolesta", aanet: { "2024-1-1": "p" } },
    { ...perus, tunniste: "vastaan", aanet: { "2024-1-1": "v" } },
    { ...perus, tunniste: "tyhjaa", aanet: { "2024-1-1": "t" } },
    { ...perus, tunniste: "poissa", aanet: { "2024-1-1": "x" } },
    { ...perus, tunniste: "ei-aanta", aanet: {} },
    { ...perus, tunniste: "uusi" },
  ];
  const tulos = (ehto: Aanestysehto, muut = {}) =>
    suodata(joukko, { ...TYHJAT, ...muut, aanet: [ehto] }).map((h) => h.tunniste);

  it("näytä vain: mukaan vain valitun kannan äänestäneet, ilman ääntä olevat putoavat", () => {
    expect(tulos({ tunnus: "2024-1-1", tapa: "nayta", kannat: ["p"] })).toEqual(["puolesta"]);
    expect(tulos({ tunnus: "2024-1-1", tapa: "nayta", kannat: ["p", "t"] })).toEqual([
      "puolesta",
      "tyhjaa",
    ]);
  });

  it("piilota: pois vain valitun kannan äänestäneet, ilman ääntä olevat pysyvät", () => {
    expect(tulos({ tunnus: "2024-1-1", tapa: "piilota", kannat: ["v"] })).toEqual([
      "puolesta",
      "tyhjaa",
      "poissa",
      "ei-aanta",
      "uusi",
    ]);
  });

  it("poissa on oma kantansa eikä kuulu puolesta- tai vastaan-ääniin", () => {
    expect(tulos({ tunnus: "2024-1-1", tapa: "nayta", kannat: ["x"] })).toEqual(["poissa"]);
    expect(tulos({ tunnus: "2024-1-1", tapa: "nayta", kannat: ["p", "v"] })).not.toContain("poissa");
  });

  it("valinta 'vain ne, joista tieto on' ei muuta äänestysehdon tulosta", () => {
    const ehto: Aanestysehto = { tunnus: "2024-1-1", tapa: "piilota", kannat: ["v"] };
    expect(tulos(ehto, { vainTiedossa: true })).toEqual(tulos(ehto));
  });

  it("useampi ehto: kaikkien on täytyttävä", () => {
    const kaksi = [
      { ...perus, tunniste: "a", aanet: { "2024-1-1": "p", "2024-1-2": "v" } },
      { ...perus, tunniste: "b", aanet: { "2024-1-1": "p", "2024-1-2": "p" } },
    ];
    const s = {
      ...TYHJAT,
      aanet: [
        { tunnus: "2024-1-1", tapa: "nayta", kannat: ["p"] },
        { tunnus: "2024-1-2", tapa: "piilota", kannat: ["v"] },
      ] as Aanestysehto[],
    };
    expect(suodata(kaksi, s).map((h) => h.tunniste)).toEqual(["b"]);
    expect(aktiivisia(s)).toBe(2);
  });

  it("ehto säilyy osoitteessa ja virheellinen ohitetaan", () => {
    const ehto: Aanestysehto = { tunnus: "2024-138-5", tapa: "nayta", kannat: ["p", "v"] };
    expect(ehtoTekstiksi(ehto)).toBe("2024-138-5:n:pv");
    expect(ehtoTekstista("2024-138-5:p:x")).toEqual({
      tunnus: "2024-138-5",
      tapa: "piilota",
      kannat: ["x"],
    });
    expect(ehtoTekstista("2024-138-5:n:")).toBeNull();
    expect(ehtoTekstista("<script>:n:p")).toBeNull();
    const s = { ...TYHJAT, aanet: [ehto] };
    expect(osoitteesta(osoitteeksi(s))).toEqual(s);
    expect(osoitteesta("aan=roskaa&aan=2024-1-1:n:p").aanet).toHaveLength(1);
  });
});
