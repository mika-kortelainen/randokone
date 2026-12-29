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
  type Aanestysehto,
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
const sivupalkki = hae("sivupalkki");
const paneelinPaikka = hae("paneelin-paikka");
const ympyra = hae("ympyra");
const arvottuLeima = hae("arvottu-leima");
const arvottuRivi = hae("arvottu-rivi");
const arvottuNimi = hae<HTMLAnchorElement>("arvottu-nimi");
const arvottuLisa = hae("arvottu-lisa");
const arvoLevea = hae<HTMLButtonElement>("arvo-levea");
const arvoLeveaTeksti = arvoLevea.lastChild as Text;
const arvoTeksti = arvoLeveaTeksti.data;
const kapea = matchMedia("(max-width: 760px)");
const piiri = lista.dataset.piiri!;
const ehtolohko = hae("aanestysehdot");
const ehtolista = hae<HTMLUListElement>("ehtolista");
const ehtotila = hae("ehtotila");

// Äänestysehdot eivät ole lomakkeen kenttiä: ne valitaan lain sivulla ja tulevat osoitteessa.
let aanestysehdot: Aanestysehto[] = [];
let aanetLadattu = false;
let aanestysnimet: Record<string, { o: string; l: string; osa: string | null }> = {};
const KANTANIMI: Record<string, string> = {
  p: t.lait.kanta.puolesta,
  v: t.lait.kanta.vastaan,
  t: t.lait.kanta.tyhjaa,
  x: t.lait.kanta.poissa,
};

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
    // Ehdot tulevat voimaan vasta, kun äänestystiedot on ladattu.
    aanet: aanetLadattu ? aanestysehdot : [],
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
  maara.textContent =
    nakyvat.length === joukko
      ? t.piiri.jaljella(nakyvat.length, joukko)
      : t.piiri.karsittu(joukko - nakyvat.length, nakyvat.length);
  const epavarmat = tietoPuuttuu(rivit, s);
  puuttuu.hidden = epavarmat === 0 || s.vainTiedossa;
  puuttuu.textContent = epavarmat > 0 ? t.piiri.tietoPuuttuu(epavarmat) : "";
  eiTuloksia.hidden = nakyvat.length > 0;

  const kaytossa = aktiivisia(s);
  avaa.textContent = kaytossa > 0 ? t.piiri.suodataKaytossa(kaytossa) : t.piiri.suodata;

  piirraEhdot();
  if (tallennaOsoite) {
    // Rajaus muuttui: aiempi arvonnan tulos ei enää koske tätä joukkoa.
    tyhjennaArpa();
    const kysely = osoitteeksi({ ...s, aanet: aanestysehdot });
    try {
      // Lain sivu lisää uuden äänestysehdon tämän rajauksen perään. Pysyy vain tässä välilehdessä.
      sessionStorage.setItem(`randokone-rajaus:${piiri}`, kysely);
    } catch {
      // Ei käytettävissä: lain sivulta palatessa muu rajaus alkaa tyhjästä.
    }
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

function tyhjennaArpa(): void {
  ympyra.textContent = "?";
  ympyra.classList.add("tyhja");
  ympyra.setAttribute("aria-label", t.piiri.ympyra);
  arvottuLeima.hidden = true;
  arvottuRivi.hidden = true;
  arvottuLisa.hidden = true;
  arvoLeveaTeksti.data = arvoTeksti;
}

function rivi(teksti: string, luokka?: string): HTMLElement {
  const p = document.createElement("p");
  if (luokka) p.className = luokka;
  p.textContent = teksti;
  return p;
}

function naytaArpa(): void {
  const voittaja = arvo(nakyvat, lahde);
  arpa.replaceChildren();
  if (!voittaja) {
    tyhjennaArpa();
    arvottuLisa.textContent = t.arvonta.tyhja;
    arvottuLisa.hidden = false;
    arpa.append(rivi(t.arvonta.tyhja));
    arvottuKortti.hidden = true;
  } else {
    const osoite = `/henkilo/${voittaja.tunniste}/`;
    const lisa = [t.arvonta.joukosta(nakyvat.length), voittaja.numero ? "" : t.piiri.numeroMyohemmin]
      .filter(Boolean)
      .join(" ");

    // Lipun ympyrä ja tulos sen vieressä (leveä näyttö).
    ympyra.textContent = voittaja.numero || "–";
    ympyra.classList.toggle("tyhja", !voittaja.numero);
    ympyra.setAttribute("aria-label", t.piiri.ympyraArvottu(voittaja.nimi));
    arvottuLeima.hidden = false;
    arvottuNimi.textContent = voittaja.nimi;
    arvottuNimi.href = osoite;
    arvottuRivi.hidden = false;
    arvottuLisa.textContent = lisa;
    arvottuLisa.hidden = false;
    arvoLeveaTeksti.data = arvoLevea.dataset.uudelleen ?? arvoTeksti;

    // Sama tulos paneelissa (kapea näyttö).
    const kopio = ympyra.cloneNode(true) as HTMLElement;
    kopio.removeAttribute("id");
    const leima = arvottuLeima.cloneNode(true) as HTMLElement;
    leima.removeAttribute("id");
    arpa.append(kopio, leima, rivi(voittaja.nimi, "arvottu-nimi"), rivi(lisa, "pieni himmea"));
    arvottuKortti.href = osoite;
    arvottuKortti.hidden = false;
  }
  if (kapea.matches && !arvonta.open) arvonta.showModal();
}

// Rajauslomake on leveällä näytöllä sivupalkissa ja kapealla alhaalta nousevassa paneelissa.
function sijoita(): void {
  if (kapea.matches) {
    paneelinPaikka.append(lomake);
  } else {
    sivupalkki.append(lomake);
    if (suodatin.open) suodatin.close();
    if (arvonta.open) arvonta.close();
  }
}

// -- äänestysehdot -----------------------------------------------------------------------------

function piirraEhdot(): void {
  ehtolohko.hidden = aanestysehdot.length === 0;
  ehtolista.replaceChildren(
    ...aanestysehdot.map((ehto) => {
      const nimi = aanestysnimet[ehto.tunnus];
      const kannat = ehto.kannat.map((k) => KANTANIMI[k].toLowerCase()).join(" tai ");
      const li = document.createElement("li");
      const tapa = document.createElement("strong");
      tapa.textContent = ehto.tapa === "nayta" ? t.lait.ehto.nayta(kannat) : t.lait.ehto.piilota(kannat);
      const laki = document.createElement(nimi ? "a" : "span");
      laki.textContent = nimi ? nimi.o + (nimi.osa ? ` (${nimi.osa})` : "") : t.lait.ehto.tuntematon;
      if (nimi) (laki as HTMLAnchorElement).href = `/laki/${nimi.l}/`;
      const poista = document.createElement("button");
      poista.type = "button";
      poista.className = "linkkinappi";
      poista.textContent = t.lait.ehto.poista;
      poista.addEventListener("click", () => {
        aanestysehdot = aanestysehdot.filter((e) => e !== ehto);
        paivita();
      });
      li.append(tapa, ": ", laki, " ", poista);
      return li;
    }),
  );
}

async function lataaAanet(): Promise<void> {
  if (aanestysehdot.length === 0 || aanetLadattu) return;
  ehtotila.textContent = t.lait.ehto.ladataan;
  try {
    const [aanet, nimet] = await Promise.all(
      [`/aineisto/aanet/${piiri}.json`, "/aineisto/lait.json"].map(async (osoite) => {
        const vastaus = await fetch(osoite);
        if (!vastaus.ok) throw new Error(`${osoite}: ${vastaus.status}`);
        return vastaus.json();
      }),
    );
    for (const rivi of rivit) rivi.aanet = aanet[rivi.tunniste] ?? {};
    aanestysnimet = nimet;
    // Ehto tuntemattomasta äänestyksestä pudotetaan pois, ettei se tyhjennä luetteloa.
    aanestysehdot = aanestysehdot.filter((ehto) => ehto.tunnus in nimet);
    aanetLadattu = true;
    ehtotila.textContent = "";
  } catch {
    aanestysehdot = [];
    ehtolohko.hidden = false;
    ehtotila.textContent = t.lait.ehto.virhe;
  }
  paivita(false);
}

// -- käsittelijät ------------------------------------------------------------------------------

avaa.addEventListener("click", () => suodatin.showModal());
lomake.addEventListener("input", () => paivita());
hae("tyhjenna").addEventListener("click", () => {
  aanestysehdot = [];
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
arvoLevea.addEventListener("click", naytaArpa);
lomake.addEventListener("submit", () => suodatin.close());
kapea.addEventListener("change", sijoita);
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

sijoita();
sivupalkki.hidden = false;
hae("arvonta-lohko").hidden = false;
const alkutila = osoitteesta(location.search);
aanestysehdot = alkutila.aanet;
try {
  // Oma vaalipiiri muistetaan tällä laitteella lain sivua varten (P59).
  localStorage.setItem("randokone-vaalipiiri", piiri);
} catch {
  // Ei käytettävissä: lain sivulla vaalipiiri valitaan käsin.
}
taytaLomake(alkutila);
jarjesta();
paivita(false);
hae("toiminnot").hidden = false;
void lataaAanet();
