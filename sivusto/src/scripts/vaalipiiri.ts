// Vaalipiirisivun toiminnot: rajaus, järjestys ja arvonta.
// Kaikki tapahtuu selaimessa. Valintoja ei lähetetä minnekään (P18, P24).

import { t } from "../tekstit/fi";
import {
  TYHJAT,
  aktiivisia,
  arvo,
  osoitteeksi,
  osoitteesta,
  sekoita,
  suodata,
  tietoPuuttuu,
  type Linjaluokka,
  type Satunnaislahde,
  type Suodatettava,
  type Suodattimet,
} from "./suodatus";

const lahde: Satunnaislahde = (taulukko) => crypto.getRandomValues(taulukko);

interface Rivi extends Suodatettava {
  elementti: HTMLLIElement;
  nimi: string;
  numero: string;
  jarjestys: number;
}

function hae<T extends HTMLElement>(id: string): T {
  const elementti = document.getElementById(id);
  if (!elementti) throw new Error(`Elementtiä ei löydy: ${id}`);
  return elementti as T;
}

function luku(arvo: string | undefined): number | null {
  return arvo === undefined || arvo === "" ? null : Number(arvo);
}

const lista = hae<HTMLUListElement>("lista");
const rivit: Rivi[] = [...lista.querySelectorAll<HTMLLIElement>("li")].map((li) => {
  const d = li.dataset;
  return {
    elementti: li,
    tunniste: d.tunniste!,
    nimi: d.nimi!,
    numero: d.numero ?? "",
    jarjestys: Number(d.jarjestys),
    lista: d.lista || null,
    ika: luku(d.ika),
    kotikunta: d.kunta || null,
    kokemus: d.kokemus!,
    poistunut: d.poistunut === "1",
    vaihtanut: d.vaihtanut === "" ? null : d.vaihtanut === "1",
    koulutustaso: d.koulutus || null,
    koulutusEpavarma: d.koulutusEpavarma === "1",
    poikkeamaosuus: luku(d.poikkeamaosuus),
  };
});

const lomake = hae<HTMLFormElement>("suodatinlomake");
const suodatin = hae<HTMLDialogElement>("suodatin");
const arvonta = hae<HTMLDialogElement>("arvonta");
const maara = hae("maara");
const puuttuu = hae("tieto-puuttuu");
const eiTuloksia = hae("ei-tuloksia");
const avaa = hae<HTMLButtonElement>("avaa-suodatin");
const jarjestys = hae<HTMLSelectElement>("jarjestys");
const arpa = hae("arpa");
const arvottuKortti = hae<HTMLAnchorElement>("arvottu-kortti");

let nakyvat: Rivi[] = [];

// -- lomake <-> suodattimet --------------------------------------------------------------------

function valitut(nimi: string): string[] {
  return [...lomake.querySelectorAll<HTMLInputElement>(`input[name="${nimi}"]:checked`)].map(
    (kentta) => kentta.value,
  );
}

function kentta<T extends HTMLElement>(nimi: string): T | null {
  return lomake.querySelector<T>(`[name="${nimi}"]`);
}

function numero(nimi: string): number | null {
  const arvo = kentta<HTMLInputElement>(nimi)?.value.trim() ?? "";
  return arvo === "" || !Number.isFinite(Number(arvo)) ? null : Number(arvo);
}

function lueLomake(): Suodattimet {
  const vaihtanut = valitut("vaihtanut")[0] ?? "";
  return {
    listat: valitut("lista"),
    ikaMin: numero("ika-min"),
    ikaMax: numero("ika-max"),
    kunnat: valitut("kunta"),
    kokemukset: valitut("kokemus"),
    vaihtanut: vaihtanut === "kylla" || vaihtanut === "ei" ? vaihtanut : null,
    koulutusVahintaan: kentta<HTMLSelectElement>("koulutus")?.value || null,
    linja: valitut("linja") as Linjaluokka[],
    vainTiedossa: valitut("vain-tiedossa").length > 0,
    myosPoistuneet: valitut("poistuneet").length > 0,
  };
}

function taytaLomake(s: Suodattimet): void {
  const monivalinnat: Record<string, string[]> = {
    lista: s.listat,
    kunta: s.kunnat,
    kokemus: s.kokemukset,
    linja: s.linja,
    "vain-tiedossa": s.vainTiedossa ? ["1"] : [],
    poistuneet: s.myosPoistuneet ? ["1"] : [],
  };
  for (const [nimi, arvot] of Object.entries(monivalinnat)) {
    for (const k of lomake.querySelectorAll<HTMLInputElement>(`input[name="${nimi}"]`)) {
      k.checked = arvot.includes(k.value);
    }
  }
  for (const k of lomake.querySelectorAll<HTMLInputElement>('input[name="vaihtanut"]')) {
    k.checked = k.value === (s.vaihtanut ?? "");
  }
  const min = kentta<HTMLInputElement>("ika-min");
  const max = kentta<HTMLInputElement>("ika-max");
  if (min) min.value = s.ikaMin === null ? "" : String(s.ikaMin);
  if (max) max.value = s.ikaMax === null ? "" : String(s.ikaMax);
  const koulutus = kentta<HTMLSelectElement>("koulutus");
  if (koulutus) koulutus.value = s.koulutusVahintaan ?? "";
}

// -- näkymä ------------------------------------------------------------------------------------

function paivita(tallennaOsoite = true): void {
  const s = lueLomake();
  nakyvat = suodata(rivit, s);
  const mukana = new Set(nakyvat.map((r) => r.tunniste));
  for (const rivi of rivit) rivi.elementti.hidden = !mukana.has(rivi.tunniste);

  const joukko = rivit.filter((r) => s.myosPoistuneet || !r.poistunut).length;
  maara.textContent = t.piiri.naytetaan(nakyvat.length, joukko);
  const epavarmat = tietoPuuttuu(rivit, s);
  puuttuu.hidden = epavarmat === 0 || s.vainTiedossa;
  puuttuu.textContent = epavarmat > 0 ? t.piiri.tietoPuuttuu(epavarmat) : "";
  eiTuloksia.hidden = nakyvat.length > 0;

  const kaytossa = aktiivisia(s);
  avaa.textContent = kaytossa > 0 ? t.piiri.suodataKaytossa(kaytossa) : t.piiri.suodata;

  if (tallennaOsoite) {
    const kysely = osoitteeksi(s);
    history.replaceState(null, "", kysely ? `?${kysely}` : location.pathname);
  }
}

function jarjesta(): void {
  const uusi =
    jarjestys.value === "sukunimi"
      ? [...rivit].sort((a, b) => a.jarjestys - b.jarjestys)
      : sekoita(rivit, lahde);
  lista.append(...uusi.map((rivi) => rivi.elementti));
}

function naytaArpa(): void {
  const voittaja = arvo(nakyvat, lahde);
  arpa.replaceChildren();
  if (!voittaja) {
    const viesti = document.createElement("p");
    viesti.textContent = t.arvonta.tyhja;
    arpa.append(viesti);
    arvottuKortti.hidden = true;
  } else {
    if (voittaja.numero) {
      const numero = document.createElement("div");
      numero.className = "numero";
      numero.textContent = voittaja.numero;
      arpa.append(numero);
    }
    const nimi = document.createElement("div");
    nimi.className = "nimi";
    nimi.textContent = voittaja.nimi;
    const joukosta = document.createElement("p");
    joukosta.className = "himmea";
    joukosta.textContent = t.arvonta.joukosta(nakyvat.length);
    arpa.append(nimi, joukosta);
    arvottuKortti.href = `/henkilo/${voittaja.tunniste}/`;
    arvottuKortti.hidden = false;
  }
  if (!arvonta.open) arvonta.showModal();
}

// -- käsittelijät ------------------------------------------------------------------------------

avaa.addEventListener("click", () => suodatin.showModal());
lomake.addEventListener("input", () => paivita());
hae("tyhjenna").addEventListener("click", () => {
  taytaLomake(TYHJAT);
  paivita();
});
// Paneelin sulkeminen taustaa napauttamalla.
for (const paneeli of [suodatin, arvonta]) {
  paneeli.addEventListener("click", (tapahtuma) => {
    if (tapahtuma.target === paneeli) paneeli.close();
  });
}
jarjestys.addEventListener("change", jarjesta);
hae("arvo").addEventListener("click", naytaArpa);
hae("arvo-uudelleen").addEventListener("click", naytaArpa);
hae("sulje-arvonta").addEventListener("click", () => arvonta.close());

const katisyys = hae<HTMLInputElement>("katisyys");
katisyys.checked = document.documentElement.dataset.katisyys === "vasen";
katisyys.addEventListener("change", () => {
  if (katisyys.checked) document.documentElement.dataset.katisyys = "vasen";
  else delete document.documentElement.dataset.katisyys;
  try {
    // Vain laitteella säilyvä käyttömukavuusasetus. Ei eväste, ei lähde laitteelta.
    if (katisyys.checked) localStorage.setItem("randokone-katisyys", "vasen");
    else localStorage.removeItem("randokone-katisyys");
  } catch {
    // Tallennus ei ole käytettävissä: asetus on voimassa tämän sivulatauksen ajan.
  }
});

taytaLomake(osoitteesta(location.search));
jarjesta();
paivita(false);
hae("toiminnot").hidden = false;
