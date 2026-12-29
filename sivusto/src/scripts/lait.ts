// Lakien luettelon haku: sana, aihe, valiokunta ja "vain hajonneet". Kaikki tapahtuu selaimessa.

import { t } from "../tekstit/fi";

const lomake = document.getElementById("haku") as HTMLFormElement;
const sana = document.getElementById("sana") as HTMLInputElement;
const aihe = document.getElementById("aihe") as HTMLSelectElement | null;
const valiokunta = document.getElementById("valiokunta") as HTMLSelectElement;
const hajonneet = document.getElementById("hajonneet") as HTMLInputElement;
const osumia = document.getElementById("osumia") as HTMLElement;
const eiOsumia = document.getElementById("ei-osumia") as HTMLElement;
const rivit = [...document.querySelectorAll<HTMLLIElement>("#lait > li")];

function paivita(): void {
  const sanat = sana.value.toLowerCase().split(/\s+/).filter(Boolean);
  let n = 0;
  for (const rivi of rivit) {
    const d = rivi.dataset;
    const sopii =
      sanat.every((s) => d.haku!.includes(s)) &&
      (!aihe?.value || d.aiheet!.split(" ").includes(aihe.value)) &&
      (valiokunta.value === "" || d.valiokunta === valiokunta.value) &&
      (!hajonneet.checked || d.hajosi === "1");
    rivi.hidden = !sopii;
    if (sopii) n += 1;
  }
  osumia.textContent = t.lait.sivu.osumia(n, rivit.length);
  eiOsumia.hidden = n > 0;

  const p = new URLSearchParams();
  if (sana.value.trim()) p.set("q", sana.value.trim());
  if (aihe?.value) p.set("aihe", aihe.value);
  if (valiokunta.value) p.set("valiokunta", valiokunta.value);
  if (hajonneet.checked) p.set("hajonneet", "1");
  const kysely = p.toString();
  history.replaceState(null, "", kysely ? `?${kysely}` : location.pathname);
}

function aseta(valinta: HTMLSelectElement | null, arvo: string | null): void {
  if (valinta && arvo && [...valinta.options].some((o) => o.value === arvo)) valinta.value = arvo;
}

const alku = new URLSearchParams(location.search);
sana.value = alku.get("q") ?? "";
aseta(aihe, alku.get("aihe"));
aseta(valiokunta, alku.get("valiokunta"));
hajonneet.checked = alku.get("hajonneet") === "1";

lomake.addEventListener("input", paivita);
lomake.addEventListener("submit", (tapahtuma) => tapahtuma.preventDefault());
lomake.hidden = false;
paivita();
