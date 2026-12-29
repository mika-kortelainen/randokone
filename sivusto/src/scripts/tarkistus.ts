// Tarkistussivut: päätökset tallentuvat selaimeen ja viedään tiedostona. Mitään ei lähetetä.

import { t } from "../tekstit/fi";
import {
  AVAIN,
  ENIMMAISPITUUS,
  type Paatokset,
  type Paatoslaji,
  type Virhe,
  ajanTasalla,
  kuvausvirheet,
  laske,
  lue,
  vienti,
} from "./tarkistuslogiikka";

const s = t.tarkistus;

function lataa(): Paatokset {
  try {
    return lue(localStorage.getItem(AVAIN));
  } catch {
    return {};
  }
}

function tallenna(paatokset: Paatokset): boolean {
  try {
    localStorage.setItem(AVAIN, JSON.stringify(paatokset));
    return true;
  } catch {
    return false;
  }
}

let paatokset = lataa();

// -- aihesivu: kortit ----------------------------------------------------------------------

function alustaKortti(kortti: HTMLElement, paivitaPalkki: () => void): void {
  const asia = kortti.dataset.asia!;
  const nyt = { kuvaus: kortti.dataset.kuvaus!, aiheet: kortti.dataset.aiheet!.split(" ").filter(Boolean) };
  const hyvaksyttyAineistossa = kortti.dataset.tila === "hyvaksytty";
  const hae = <T extends HTMLElement>(valitsin: string) => kortti.querySelector<T>(valitsin)!;
  const merkki = hae<HTMLElement>("[data-merkki]");
  const alkumerkki = merkki.textContent ?? "";
  const kentta = hae<HTMLTextAreaElement>("[data-kentta]");
  const merkkeja = hae<HTMLElement>("[data-merkkeja]");
  const huomautus = hae<HTMLInputElement>("[data-huomautus]");
  const virhe = hae<HTMLElement>("[data-virhe]");
  const peru = hae<HTMLButtonElement>("[data-peru]");
  const ruudut = [...kortti.querySelectorAll<HTMLInputElement>("[data-aihe]")];
  const valitut = () => ruudut.filter((r) => r.checked).map((r) => r.value);

  // Aineistossa jo hyväksytty tai muuttunut kuvaus: vanha päätös ei enää päde.
  const vanha = paatokset[asia];
  let vanhentunut = false;
  if (vanha && !ajanTasalla(vanha, nyt)) {
    delete paatokset[asia];
    tallenna(paatokset);
    vanhentunut = !hyvaksyttyAineistossa;
  }

  function piirra(): void {
    const paatos = paatokset[asia];
    kortti.classList.toggle("paatetty", Boolean(paatos) || hyvaksyttyAineistossa);
    merkki.classList.toggle("valmis", paatos?.paatos === "hyvaksy" || (!paatos && hyvaksyttyAineistossa));
    merkki.classList.toggle("palautettu", paatos?.paatos === "palauta");
    merkki.textContent = paatos ? s.tila[paatos.paatos] : vanhentunut ? s.tila.vanhentunut : alkumerkki;
    peru.hidden = !paatos;
    const n = kentta.value.trim().length;
    merkkeja.textContent =
      s.kortti.merkkeja(n, ENIMMAISPITUUS) + (kentta.value.trim() !== nyt.kuvaus ? ` · ${s.kortti.muokattu}` : "");
    merkkeja.classList.toggle("yli", n > ENIMMAISPITUUS);
  }

  function paata(laji: Paatoslaji): void {
    const virheet: Virhe[] = laji === "hyvaksy" ? kuvausvirheet(kentta.value, valitut()) : [];
    if (laji === "palauta" && !huomautus.value.trim()) virheet.push("huomautus");
    virhe.hidden = virheet.length === 0;
    virhe.textContent = virheet.map((v) => s.virhe[v]).join(" ");
    if (virheet.length > 0) return;
    paatokset = lataa();
    paatokset[asia] = {
      asia,
      paatos: laji,
      kuvaus: kentta.value.trim(),
      aiheet: valitut(),
      nahty: nyt,
      ...(huomautus.value.trim() ? { huomautus: huomautus.value.trim() } : {}),
    };
    tallenna(paatokset);
    vanhentunut = false;
    piirra();
    paivitaPalkki();
  }

  const tallessa = paatokset[asia];
  if (tallessa) {
    kentta.value = tallessa.kuvaus;
    for (const ruutu of ruudut) ruutu.checked = tallessa.aiheet.includes(ruutu.value);
    huomautus.value = tallessa.huomautus ?? "";
  }

  kentta.addEventListener("input", piirra);
  hae<HTMLButtonElement>("[data-hyvaksy]").addEventListener("click", () => paata("hyvaksy"));
  hae<HTMLButtonElement>("[data-palauta]").addEventListener("click", () => paata("palauta"));
  peru.addEventListener("click", () => {
    paatokset = lataa();
    delete paatokset[asia];
    tallenna(paatokset);
    piirra();
    paivitaPalkki();
  });

  hae<HTMLElement>("[data-luettava]").hidden = true;
  hae<HTMLElement>("[data-muokkain]").hidden = false;
  piirra();
}

const kortit = [...document.querySelectorAll<HTMLElement>("#kortit > li")];
if (kortit.length > 0) {
  const palkki = document.getElementById("palkki") as HTMLElement;
  const luku = document.getElementById("palkkiluku") as HTMLElement;
  const paivitaPalkki = () => {
    const valmiit = kortit.filter((k) => k.dataset.tila === "hyvaksytty" || paatokset[k.dataset.asia!]).length;
    luku.textContent = s.palkki(valmiit, kortit.length);
  };
  for (const kortti of kortit) alustaKortti(kortti, paivitaPalkki);
  paivitaPalkki();
  palkki.hidden = false;
}

// -- etusivu: edistyminen ja vienti ---------------------------------------------------------

const osio = document.getElementById("vienti");
if (osio) {
  const tila = document.getElementById("vientitila") as HTMLElement;
  const teksti = document.getElementById("vientiteksti") as HTMLTextAreaElement;
  const lataaNappi = document.getElementById("lataa") as HTMLButtonElement;
  const kopioi = document.getElementById("kopioi") as HTMLButtonElement;
  const tyhjenna = document.getElementById("tyhjenna") as HTMLButtonElement;

  const paivita = () => {
    for (const rivi of document.querySelectorAll<HTMLElement>("#aiheet > li")) {
      const asiat = rivi.dataset.asiat!.split("|");
      const valmiit = Number(rivi.dataset.hyvaksytyt) + asiat.filter((a) => paatokset[a]).length;
      rivi.querySelector(".edistyminen")!.textContent = s.edistyminen(Math.min(valmiit, asiat.length), asiat.length);
    }
    const maarat = laske(paatokset);
    const on = maarat.hyvaksy + maarat.palauta > 0;
    tila.textContent = on ? s.vienti.tila(maarat.hyvaksy, maarat.palauta) : s.vienti.tyhja;
    teksti.value = on ? vienti(paatokset, new Date().toISOString()) : "";
    teksti.hidden = !on;
    for (const nappi of [lataaNappi, kopioi, tyhjenna]) nappi.hidden = !on;
  };

  lataaNappi.addEventListener("click", () => {
    const osoite = URL.createObjectURL(new Blob([teksti.value], { type: "application/json" }));
    const linkki = document.createElement("a");
    linkki.href = osoite;
    linkki.download = s.vienti.tiedosto;
    document.body.append(linkki);
    linkki.click();
    linkki.remove();
    setTimeout(() => URL.revokeObjectURL(osoite), 1000);
  });
  kopioi.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(teksti.value);
    } catch {
      teksti.select();
      return;
    }
    kopioi.textContent = s.vienti.kopioitu;
    setTimeout(() => (kopioi.textContent = s.vienti.kopioi), 1500);
  });
  tyhjenna.addEventListener("click", () => {
    if (!confirm(s.vienti.varmista)) return;
    paatokset = {};
    tallenna(paatokset);
    paivita();
  });

  osio.hidden = false;
  paivita();
}
