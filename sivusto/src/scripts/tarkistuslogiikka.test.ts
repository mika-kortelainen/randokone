import { describe, expect, it } from "vitest";
import { type Paatos, ajanTasalla, kuvausvirheet, laske, lue, vienti } from "./tarkistuslogiikka";

const paatos = (muutokset: Partial<Paatos> = {}): Paatos => ({
  asia: "HE 1/2024 vp",
  paatos: "hyvaksy",
  kuvaus: "Säätää keksitystä asiasta.",
  aiheet: ["yksi"],
  nahty: { kuvaus: "Säätää keksitystä asiasta.", aiheet: ["yksi"] },
  ...muutokset,
});

describe("kuvausvirheet", () => {
  it("hyväksyy kelvollisen kuvauksen", () => {
    expect(kuvausvirheet("Säätää keksitystä asiasta.", ["yksi"])).toEqual([]);
  });
  it("löytää samat virheet kuin rakennusvaihe", () => {
    expect(kuvausvirheet("  ", ["yksi"])).toEqual(["tyhja"]);
    expect(kuvausvirheet(`${"a".repeat(200)}.`, ["yksi"])).toEqual(["pitka"]);
    expect(kuvausvirheet("Ei pistettä", ["yksi"])).toEqual(["piste"]);
    expect(kuvausvirheet("Kaksi\nriviä.", ["yksi"])).toEqual(["merkki"]);
    expect(kuvausvirheet("Ajatus — viiva.", ["yksi"])).toEqual(["merkki"]);
    expect(kuvausvirheet("Uudistaa tuen; tavoitteena on säästö.", ["yksi"])).toEqual(["tavoite"]);
    expect(kuvausvirheet("Säätää.", [])).toEqual(["aiheet"]);
    expect(kuvausvirheet("Säätää.", ["a", "b", "c", "d"])).toEqual(["aiheet"]);
    expect(kuvausvirheet("Säätää.", ["a", "a"])).toEqual(["aiheet"]);
  });
});

describe("tallennus ja vienti", () => {
  it("jättää rikkinäisen sisällön pois", () => {
    expect(lue(null)).toEqual({});
    expect(lue("ei jsonia")).toEqual({});
    const hyva = paatos();
    const teksti = JSON.stringify({ [hyva.asia]: hyva, "HE 2/2024 vp": { asia: "HE 2/2024 vp" }, vieras: hyva });
    expect(lue(teksti)).toEqual({ [hyva.asia]: hyva });
  });
  it("tunnistaa vanhentuneen päätöksen", () => {
    expect(ajanTasalla(paatos(), { kuvaus: "Säätää keksitystä asiasta.", aiheet: ["yksi"] })).toBe(true);
    expect(ajanTasalla(paatos(), { kuvaus: "Muuttunut.", aiheet: ["yksi"] })).toBe(false);
    expect(ajanTasalla(paatos(), { kuvaus: "Säätää keksitystä asiasta.", aiheet: ["kaksi"] })).toBe(false);
  });
  it("vie päätökset asian mukaan järjestettyinä", () => {
    const paatokset = {
      "HE 10/2024 vp": paatos({ asia: "HE 10/2024 vp" }),
      "HE 2/2024 vp": paatos({ asia: "HE 2/2024 vp", paatos: "palauta", huomautus: "Luku puuttuu." }),
    };
    const tiedosto = JSON.parse(vienti(paatokset, "2027-01-02T10:00:00Z"));
    expect(tiedosto.muoto).toBe(1);
    expect(tiedosto.paatokset.map((p: Paatos) => p.asia)).toEqual(["HE 2/2024 vp", "HE 10/2024 vp"]);
    expect(laske(paatokset)).toEqual({ hyvaksy: 1, palauta: 1 });
  });
});
