// Lain sivu: oman vaalipiirin valinta ja siirtyminen vaalipiirin luetteloon äänestysehdolla.
// Vaalipiirin valinta muistetaan vain tällä laitteella (P59), eikä sitä lähetetä minnekään.

import { ehtoTekstiksi, ehtoTekstista, KANNAT, type Kantakoodi } from "./suodatus";

export const PIIRIAVAIN = "randokone-vaalipiiri";
export const rajausavain = (piiri: string) => `randokone-rajaus:${piiri}`;

function muistista(varasto: () => Storage, avain: string): string | null {
  try {
    return varasto().getItem(avain);
  } catch {
    return null;
  }
}

const piiri = document.getElementById("piiri") as HTMLSelectElement;
const lomakkeet = [...document.querySelectorAll<HTMLFormElement>("form.rajaus")];

function paivitaNimet(): void {
  for (const sarake of document.querySelectorAll<HTMLElement>(".kannat > div")) {
    let n = 0;
    for (const rivi of sarake.querySelectorAll<HTMLLIElement>(".nimet > li")) {
      rivi.hidden = piiri.value !== "" && rivi.dataset.piiri !== piiri.value;
      if (!rivi.hidden) n += 1;
    }
    sarake.querySelector<HTMLElement>(".maara")!.textContent = String(n);
    sarake.querySelector<HTMLElement>(".tyhja")!.hidden = n > 0;
  }
}

function paivitaLomake(lomake: HTMLFormElement): void {
  const valittu = lomake.querySelectorAll('input[name="kanta"]:checked').length > 0;
  const valmis = valittu && piiri.value !== "";
  lomake.querySelector<HTMLButtonElement>("button")!.disabled = !valmis;
  lomake.querySelector<HTMLElement>(".vihje")!.hidden = valmis;
}

function siirry(lomake: HTMLFormElement): void {
  const kannat = [...lomake.querySelectorAll<HTMLInputElement>('input[name="kanta"]:checked')].map(
    (k) => k.value as Kantakoodi,
  );
  const tapa = lomake.querySelector<HTMLInputElement>('input[name="tapa"]:checked')!.value;
  const tunnus = lomake.dataset.tunnus!;
  // Vaalipiirisivulla aiemmin tehty rajaus säilyy: uusi ehto lisätään sen perään.
  const kysely = new URLSearchParams(muistista(() => sessionStorage, rajausavain(piiri.value)) ?? "");
  const muut = kysely.getAll("aan").filter((teksti) => ehtoTekstista(teksti)?.tunnus !== tunnus);
  kysely.delete("aan");
  for (const teksti of muut) kysely.append("aan", teksti);
  kysely.append(
    "aan",
    ehtoTekstiksi({
      tunnus,
      tapa: tapa === "p" ? "piilota" : "nayta",
      kannat: KANNAT.filter((k) => kannat.includes(k)),
    }),
  );
  location.href = `/vaalipiiri/${piiri.value}/?${kysely}`;
}

const tallennettu = muistista(() => localStorage, PIIRIAVAIN);
if (tallennettu && [...piiri.options].some((o) => o.value === tallennettu)) piiri.value = tallennettu;

piiri.addEventListener("change", () => {
  try {
    if (piiri.value) localStorage.setItem(PIIRIAVAIN, piiri.value);
    else localStorage.removeItem(PIIRIAVAIN);
  } catch {
    // Tallennus ei ole käytettävissä: valinta on voimassa tämän sivulatauksen ajan.
  }
  paivitaNimet();
  lomakkeet.forEach(paivitaLomake);
});

for (const lomake of lomakkeet) {
  lomake.addEventListener("input", () => paivitaLomake(lomake));
  lomake.addEventListener("submit", (tapahtuma) => {
    tapahtuma.preventDefault();
    siirry(lomake);
  });
  lomake.hidden = false;
  paivitaLomake(lomake);
}

document.getElementById("piirivalinta")!.hidden = false;
paivitaNimet();
