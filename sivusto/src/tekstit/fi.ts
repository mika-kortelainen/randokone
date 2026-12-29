// Kaikki käyttöliittymän tekstit ovat tässä tiedostossa, jotta kielen voi lisätä (P9).

export const REPO = "https://github.com/mika-kortelainen/randokone";

// Keskeneräinen-tila: sivulla on näkyvä huomautus ja hakukoneita pyydetään olemaan indeksoimatta.
// Kun sivusto julkaistaan, aseta arvoksi false ja poista X-Robots-Tag tiedostosta vercel.json.
export const KESKENERAINEN = true;

export const t = {
  nimi: "Randokone",
  iskulause: "Vaalikone, joka ei kysy ehdokkailta mitään.",
  kuvaus:
    "Randokone näyttää, mitä eduskuntavaalien ehdokkaista tiedetään julkisten lähteiden perusteella. Rajaa tosiasioilla ja arvo lopuista.",
  keskenerainen:
    "Keskeneräinen. Sivusto on rakenteilla, eikä sitä ole vielä julkaistu. Tiedoissa voi olla virheitä ja puutteita.",
  hyppaa: "Siirry sisältöön",
  valikko: { etusivu: "Vaalipiirit", tietoa: "Tietoa ja lähteet" },

  etusivu: {
    otsikko: "Valitse vaalipiiri",
    johdanto: [
      "Tavallinen vaalikone kysyy, mitä ehdokas lupaa. Randokone ei kysy mitään. Se näyttää, mitä ehdokkaasta tiedetään: millä listoilla hän on ollut ehdolla, onko hänet valittu ja miten hän on eduskunnassa äänestänyt.",
      "Rajaa ehdokkaita tosiasioilla. Kun tosiasiat loppuvat, loppu on arpapeliä, ja sen Randokone hoitaa puolestasi.",
    ],
    ennenEhdokkaita:
      "Vuoden 2027 ehdokaslistat vahvistetaan 18.3.2027. Siihen asti Randokone näyttää istuvat kansanedustajat.",
    henkiloa: (n: number) => (n === 1 ? "1 kansanedustaja" : `${n} kansanedustajaa`),
  },

  piiri: {
    takaisin: "Kaikki vaalipiirit",
    naytetaan: (n: number, kaikki: number) => `Näytetään ${n} / ${kaikki}`,
    tietoPuuttuu: (n: number) =>
      n === 1
        ? "1 on mukana, koska rajaukseen tarvittava tieto puuttuu."
        : `${n} on mukana, koska rajaukseen tarvittava tieto puuttuu.`,
    eiTuloksia: "Rajaukseen ei sovi yksikään. Väljennä rajausta.",
    ilmanJs:
      "Rajaus ja arvonta tarvitsevat JavaScriptin. Luettelo ja henkilöiden tiedot toimivat ilman sitä.",
    jarjestys: "Järjestys",
    jarjestykset: { satunnainen: "Satunnainen", sukunimi: "Sukunimen mukaan" },
    jarjestysSelite:
      "Oletusjärjestys arvotaan joka kerta uudelleen, jotta kukaan ei ole pysyvästi listan kärjessä.",
    suodata: "Rajaa",
    suodataKaytossa: (n: number) => `Rajaa (${n})`,
    arvo: "Arvo",
  },

  suodatin: {
    otsikko: "Rajaa tosiasioilla",
    sulje: "Näytä tulokset",
    tyhjenna: "Tyhjennä",
    lista: "Puolue tai lista",
    listaSelite: "Lista, jolla henkilö oli viimeksi ehdolla eduskuntavaaleissa.",
    ika: "Ikä vaalivuonna",
    ikaMin: "Vähintään",
    ikaMax: "Enintään",
    kunta: "Kotikunta",
    kokemus: "Kokemus eduskuntavaaleista",
    vaihtanut: "Vaihtanut puoluetta",
    vaihtanutSelite: (vuosi: number) =>
      `Ollut peräkkäisissä eduskuntavaaleissa ehdolla eri puolueen listalla. Laskettu vaaleista ${vuosi} alkaen.`,
    kylla: "Kyllä",
    ei: "Ei",
    kaikki: "Ei rajausta",
    koulutus: "Koulutus vähintään",
    koulutusSelite:
      "Korkein tutkinto, jonka taso tiedetään. Tieto on toistaiseksi vain kansanedustajista.",
    linja: "Äänestänyt oman ryhmänsä enemmistöä vastaan",
    linjaSelite:
      "Kuluvan vaalikauden täysistuntoäänestykset. Tyhjää ja poissa eivät ole poikkeamia. Tieto on vain kansanedustajista.",
    linjat: {
      "ei-koskaan": "Ei kertaakaan",
      harvoin: "Alle 1 % äänestyksistä",
      usein: "Vähintään 1 % äänestyksistä",
    },
    vainTiedossa: "Näytä vain ne, joista rajaukseen tarvittava tieto on",
    vainTiedossaSelite:
      "Oletuksena henkilö pysyy mukana, jos tieto puuttuu. Tiedon puuttuminen ei ole ehdokkaan vika.",
    poistuneet: "Näytä myös vaalikaudella eduskunnasta poistuneet",
    katisyys: "Painikkeet vasempaan reunaan",
  },

  arvonta: {
    otsikko: "Arvonnan tulos",
    joukosta: (n: number) => (n === 1 ? "Arvottu 1 henkilön joukosta." : `Arvottu ${n} henkilön joukosta.`),
    tyhja: "Rajaukseen ei sovi yksikään, joten arvottavaa ei ole.",
    satiiri:
      "Arvonta on satiiria, ei äänestysohje. Randokone ei suosittele ketään. Jokaisella mukana olevalla oli sama todennäköisyys.",
    uudelleen: "Arvo uudelleen",
    kortti: "Katso tiedot",
    sulje: "Sulje",
  },

  kokemus: {
    "istuva-kansanedustaja": "Istuva kansanedustaja",
    "aiemmin-valittu": "Aiemmin valittu",
    "aiemmin-ehdolla": "Aiemmin ehdolla",
    ensikertalainen: "Ensikertalainen",
  } as Record<string, string>,

  tulos: {
    valittu: "valittu",
    varasijalla: "varasijalla",
    "ei-valittu": "ei valittu",
    "ei-tiedossa": "ei tiedossa",
  } as Record<string, string>,

  koulutustaso: {
    perusaste: "Perusaste",
    "toinen-aste": "Toinen aste",
    erikoisammattikoulutusaste: "Erikoisammattikoulutusaste",
    "alin-korkea-aste": "Alin korkea-aste",
    "alempi-korkeakouluaste": "Alempi korkeakouluaste",
    "ylempi-korkeakouluaste": "Ylempi korkeakouluaste",
    tutkijakoulutusaste: "Tutkijakoulutusaste",
    "ei-luokiteltu": "Tutkintoja on, tasoa ei ole luokiteltu",
  } as Record<string, string>,

  alkupera: {
    tuotu: "tuotu lähteestä",
    kuratoitu: "lisätty käsin lähteen perusteella",
    "itse-ilmoitettu": "ehdokkaan oma ilmoitus",
  } as Record<string, string>,

  aani: { jaa: "Jaa", ei: "Ei", tyhjaa: "Tyhjää", poissa: "Poissa" } as Record<string, string>,

  kortti: {
    eiTietoa: "Ei tietoa",
    eiTietoaUusi: "Ei tietoa. Virallista lähdettä ei ole.",
    eiTietoaLahteessa: "Lähteessä ei ole tietoa.",
    vaalipiiri: "Vaalipiiri",
    lista: (lista: string, vuosi: number) => `${lista} (ehdolla ${vuosi})`,
    poistunut: "Ei istu tällä hetkellä eduskunnassa",
    perustiedot: "Perustiedot",
    syntymavuosi: "Syntymävuosi",
    ika: (vuosi: number, ika: number) => `täyttää vuonna ${vuosi} ${ika} vuotta`,
    kotikunta: "Kotikunta",
    ammatti: "Ammatti tai arvo",
    vaalihistoria: "Eduskuntavaalit",
    vaalihistoriaSelite: (vuosi: number) =>
      `Ehdokkuudet eduskuntavaaleissa vuodesta ${vuosi} alkaen. Sitä vanhempia vaaleja ei ole tuotu.`,
    sarake: { vuosi: "Vuosi", alue: "Vaalipiiri", lista: "Lista", numero: "Numero", tulos: "Tulos" },
    vaihdot: "Puolueen vaihtuminen",
    eiVaihtoja: "Ei vaihtoja tuoduissa vaaleissa.",
    vaihtoEiLaskettavissa:
      "Ei laskettavissa. Henkilö on ollut ehdolla vain usean puolueen yhteislistalla, josta puoluetta ei voi päätellä.",
    vaihto: (v: { vuodesta: number; listalta: string; vuoteen: number; listalle: string }) =>
      `${v.listalta} (${v.vuodesta}) → ${v.listalle} (${v.vuoteen})`,
    eduskunta: "Eduskunnassa",
    kaudet: "Edustajakaudet",
    ryhmat: "Eduskuntaryhmät",
    keskeytykset: "Edustajantoimen keskeytykset",
    tehtavat: "Valiokunnat ja muut toimielimet",
    koulutus: "Koulutus",
    koulutustaso: "Korkein luokiteltu taso",
    vahintaan: (taso: string) => `vähintään ${taso.toLowerCase()}`,
    koulutusEpavarmaSelite:
      "Henkilöllä on tutkinto, jonka tasoa ei ole voitu luokitella. Todellinen taso voi olla korkeampi.",
    tutkinnot: "Tutkinnot ja koulutus lähteen mukaan",
    tyo: "Työura",
    aanestykset: "Äänestykset täysistunnossa",
    aanestyksetSelite: (alkaen: string, asti: string) =>
      `Kuluva vaalikausi, äänestykset ${alkaen} - ${asti}.`,
    jakauma: "Äänten jakauma",
    poikkeamat: "Poikkeamat oman ryhmän linjasta",
    poikkeamatYhteenveto: (n: number, vertailtavia: number) =>
      `${n === 1 ? "1 poikkeama" : `${n} poikkeamaa`} ${vertailtavia} vertailtavasta äänestyksestä`,
    poikkeamatSelite:
      "Poikkeama tarkoittaa, että edustaja äänesti Jaa tai Ei vastoin oman eduskuntaryhmänsä enemmistöä. Tyhjää ja poissa eivät ole poikkeamia. Jaa ei tarkoita samaa kaikissa äänestyksissä: sen merkitys kerrotaan äänestyksen otsikossa.",
    eiVertailtavia: "Ei laskettavissa.",
    omaAani: "Oma ääni",
    ryhmanEnemmisto: "Ryhmän enemmistö",
    lahde: "Lähde",
    haettu: "haettu",
    alkaen: "alkaen",
    historia: "Tietojen muutoshistoria",
    virhe: "Ilmoita virheestä",
    virheSelite: "Ilmoitus on julkinen ja vaatii lähteen.",
  },

  tietoa: {
    otsikko: "Tietoa ja lähteet",
  },

  alatunniste: {
    riippumaton:
      "Randokone on yksityinen, riippumaton ja mainokseton hanke. Se ei käytä evästeitä eikä seuraa käyttäjiä.",
    lahdekoodi: "Lähdekoodi ja aineisto",
    rakennettu: "Aineisto rakennettu",
  },
};

export function paiva(iso: string | null | undefined): string {
  if (!iso) return "";
  const [vuosi, kuukausi, pv] = iso.slice(0, 10).split("-").map(Number);
  return `${pv}.${kuukausi}.${vuosi}`;
}

export function jakso(alkaen?: string | null, paattyen?: string | null): string {
  if (!alkaen && !paattyen) return "";
  return paattyen ? `${paiva(alkaen)} - ${paiva(paattyen)}` : `${paiva(alkaen)} ${t.kortti.alkaen}`;
}
