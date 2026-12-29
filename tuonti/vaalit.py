"""Ehdokasrekisterin ja vaalitulosten tuonti oikeusministeriön tieto- ja tulospalvelusta.

Lähde: https://tulospalvelu.vaalit.fi. Palvelun mukaan tiedot ovat julkisia ja maksutta
hyödynnettävissä. Tiedostojen kuvaus: ``<vaali>/ohje/..._CSV-tiedostojen_kuvaus_fi.pdf``.

Kaksi tiedostoa vaalia kohden:

- ehdokasasettelu ``fi/ehd_maa.csv``: yksi rivi ehdokasta kohden (nimi, puolue, numero,
  ikä vaalipäivänä, ammatti, kotikunta)
- tulokset ``..._ehd_maa.csv.zip``: rivi ehdokasta ja aluetta kohden. Vaalipiiritason
  riviltä (alueen tyyppi V) luetaan valintatieto.

Aiempien vaalien koko ehdokasluetteloita ei tallenneta repositorioon. Niissä on tuhansia
henkilöitä, joista suurin osa ei ole ehdolla 2027. Tiedostot haetaan lähteestä, ja
repositorioon tallennetaan

- ``ehdokkuus``-väitteet niille henkilöille, joilla on jo henkilötiedosto
- tuonnin tiedot: lähdeosoitteet, tiedostojen SHA-256-tiivisteet ja yhdistämisen tulos.

Henkilöiden yhdistäminen (päätösloki P13): sukunimi täsmää, etunimi täsmää tai on toisen
etunimistä, ja syntymävuosi sopii ehdokasrekisterin ikään vaalipäivänä. Rekisterissä on
ikä eikä syntymävuosi, joten syntymävuodelle hyväksytään kaksi mahdollista arvoa. Jos
ehdokkaalle tai henkilölle löytyy useampi kuin yksi vastine, yhdistämistä ei tehdä.

Käsin tehdyt yhdistämiset luetaan tiedostosta ``data/yhdistamiset.yaml``. Niitä on kahta
tyyppiä: ``aiempi-nimi`` lisää henkilölle nimen, jolla häntä haetaan (nimenmuutos), ja
``ehdokas`` osoittaa tietyn vaalin tietyn ehdokkaan (kaksi samannimistä ja samanikäistä).
Molemmat tarkistetaan: ikä on yhä sovittava, ja osoitetun ehdokkaan nimen on täsmättävä.

Käyttö:

    python -m tuonti.vaalit eduskuntavaalit-2023
"""

from __future__ import annotations

import csv
import hashlib
import io
import json
import logging
import re
import sys
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import httpx

from tuonti.eduskunta_api import KAYTTAJAAGENTTI
from tuonti.eduskunta_edustajat import kirjoita
from tyokalut.validoi import lataa_sanasto, lataa_skeema, lataa_yaml, validoi_henkilo

log = logging.getLogger(__name__)

JUURI = Path(__file__).resolve().parent.parent
HENKILOT = JUURI / "data" / "henkilot"
TIEDOT = JUURI / "data" / "tuotu" / "vaalit"
YHDISTAMISET = JUURI / "data" / "yhdistamiset.yaml"
VALIMUISTI = JUURI / "data" / "raaka" / "vaalit"
PALVELU = "https://tulospalvelu.vaalit.fi"
MERKISTO = "iso-8859-1"

# Sarakkeet tiedostokuvauksen mukaan (nollasta alkaen).
S_VAALIPIIRINRO, S_ALUETYYPPI, S_PUOLUETUNNISTE, S_PUOLUE, S_NUMERO, S_ALUE = 1, 3, 7, 11, 14, 15
S_ETUNIMI, S_SUKUNIMI, S_IKA, S_AMMATTI, S_KOTIKUNTA = 17, 18, 20, 21, 23
S_VALINTATIETO = 38
TULOKSET = {"1": "valittu", "2": "varasijalla", "3": "ei-valittu"}


@dataclass(frozen=True)
class Vaali:
    tunnus: str
    vaali: str
    vuosi: int
    paiva: str
    ehdokkaat: str  # polku palvelussa
    tulokset: str
    nimi: str

    @property
    def ehdokkaat_url(self) -> str:
        return f"{PALVELU}/{self.ehdokkaat}"

    @property
    def tulokset_url(self) -> str:
        return f"{PALVELU}/{self.tulokset}"


VAALIT = {
    v.tunnus: v
    for v in (
        Vaali("eduskuntavaalit-2023", "eduskuntavaalit", 2023, "2023-04-02",
              "EKV-2023/fi/ehd_maa.csv", "EKV-2023/ekv-2023_ehd_maa.csv.zip",
              "Eduskuntavaalit 2023, ehdokasasettelu ja tulokset (oikeusministeriö)"),
        Vaali("eduskuntavaalit-2019", "eduskuntavaalit", 2019, "2019-04-14",
              "EKV-2019/fi/ehd_maa.csv", "EKV-2019/ekv-2019_ehd_maa.csv.zip",
              "Eduskuntavaalit 2019, ehdokasasettelu ja tulokset (oikeusministeriö)"),
        Vaali("eduskuntavaalit-2015", "eduskuntavaalit", 2015, "2015-04-19",
              "E-2015/fi/ehd_maa.csv", "E-2015/e-2015_ehd_maa.csv.zip",
              "Eduskuntavaalit 2015, ehdokasasettelu ja tulokset (oikeusministeriö)"),
        Vaali("eduskuntavaalit-2011", "eduskuntavaalit", 2011, "2011-04-17",
              "EKV-2011/fi/ehd_maa.csv", "EKV-2011/e-2011_ehd_maa.csv.zip",
              "Eduskuntavaalit 2011, ehdokasasettelu ja tulokset (oikeusministeriö)"),
    )
}


@dataclass(frozen=True)
class Ehdokas:
    vaalipiirinro: str
    alue: str
    puolue: str
    puoluetunniste: str
    numero: int
    etunimi: str
    sukunimi: str
    ika: int | None
    ammatti: str
    kotikunta: str

    @property
    def avain(self) -> tuple[str, int]:
        return self.vaalipiirinro, self.numero


def lue_ehdokkaat(sisalto: bytes) -> list[Ehdokas]:
    """Jäsentää ehdokasasettelutiedoston."""
    ehdokkaat = []
    for rivi in csv.reader(io.StringIO(sisalto.decode(MERKISTO)), delimiter=";"):
        if not rivi or len(rivi) <= S_KOTIKUNTA:
            continue
        ika = rivi[S_IKA].strip()
        ehdokkaat.append(Ehdokas(
            vaalipiirinro=rivi[S_VAALIPIIRINRO].strip(),
            alue=rivi[S_ALUE].strip(),
            puolue=rivi[S_PUOLUE].strip(),
            puoluetunniste=rivi[S_PUOLUETUNNISTE].strip(),
            numero=int(rivi[S_NUMERO]),
            etunimi=rivi[S_ETUNIMI].strip(),
            sukunimi=rivi[S_SUKUNIMI].strip(),
            ika=int(ika) if ika.isdigit() else None,
            ammatti=rivi[S_AMMATTI].strip(),
            kotikunta=rivi[S_KOTIKUNTA].strip(),
        ))
    return ehdokkaat


def lue_valintatiedot(zip_polku: Path) -> dict[tuple[str, int], str]:
    """Lukee tulostiedoston vaalipiiritason riveiltä jokaisen ehdokkaan valintatiedon."""
    tulos: dict[tuple[str, int], str] = {}
    with zipfile.ZipFile(zip_polku) as paketti:
        for nimi in paketti.namelist():
            if not nimi.lower().endswith(".csv"):
                continue
            with paketti.open(nimi) as raaka:
                teksti = io.TextIOWrapper(raaka, encoding=MERKISTO, newline="")
                for rivi in csv.reader(teksti, delimiter=";"):
                    if len(rivi) > S_VALINTATIETO and rivi[S_ALUETYYPPI] == "V":
                        avain = (rivi[S_VAALIPIIRINRO].strip(), int(rivi[S_NUMERO]))
                        tulos[avain] = TULOKSET.get(rivi[S_VALINTATIETO].strip(), "ei-tiedossa")
    return tulos


# -- yhdistäminen ----------------------------------------------------------------------------


def _normalisoi(nimi: str) -> str:
    return " ".join(nimi.lower().split())


def _etunimet(nimi: str) -> set[str]:
    """Etunimen osat. Ehdokasrekisterissä on muotoja kuten 'Kike (Ritva)' ja 'Ritva "Kike"'."""
    osat = re.sub(r"[^\w\s-]", " ", nimi.lower()).split()
    return set(osat) | {osa for nimi_ in osat for osa in nimi_.split("-") if osa}


def syntymavuosi(henkilo: dict) -> int | None:
    for vaite in henkilo.get("vaitteet", []):
        if vaite["ominaisuus"] == "syntymavuosi" and isinstance(vaite["arvo"], int):
            return vaite["arvo"]
    return None


def _ika_sopii(ehdokas: Ehdokas, henkilo: dict, vaalivuosi: int) -> bool:
    vuosi = syntymavuosi(henkilo)
    if vuosi is None or ehdokas.ika is None:
        return False
    return vuosi in (vaalivuosi - ehdokas.ika, vaalivuosi - ehdokas.ika - 1)


def sopii(
    ehdokas: Ehdokas, henkilo: dict, vaalivuosi: int, aiemmat_nimet: list[dict] | None = None
) -> bool:
    """Onko ehdokas nimen ja iän perusteella sama henkilö kuin henkilötiedostossa."""
    if not _ika_sopii(ehdokas, henkilo, vaalivuosi):
        return False
    for nimi in [henkilo["nimi"], *(aiemmat_nimet or [])]:
        if _normalisoi(ehdokas.sukunimi) == _normalisoi(nimi["sukunimi"]) and (
            _etunimet(ehdokas.etunimi) & _etunimet(nimi["etunimi"])
        ):
            return True
    return False


def lataa_yhdistamiset(polku: Path = YHDISTAMISET) -> list[dict]:
    if not polku.exists():
        return []
    return (lataa_yaml(polku) or {}).get("yhdistamiset") or []


def yhdista(
    ehdokkaat: list[Ehdokas],
    henkilot: dict[str, dict],
    vaali: Vaali,
    kasin: list[dict] | None = None,
) -> tuple[dict[str, Ehdokas], list[str], list[str]]:
    """Palauttaa yksiselitteiset parit, epäselvät tapaukset ja käsin tehtyjen virheet."""
    kasin = kasin or []
    virheet: list[str] = []
    aiemmat: dict[str, list[dict]] = defaultdict(list)
    for merkinta in kasin:
        if merkinta.get("tyyppi") == "aiempi-nimi":
            aiemmat[merkinta["tunniste"]].append(
                {"etunimi": merkinta["etunimi"], "sukunimi": merkinta["sukunimi"]}
            )

    avaimittain = {e.avain: e for e in ehdokkaat}
    parit: dict[str, Ehdokas] = {}
    for merkinta in kasin:
        if merkinta.get("tyyppi") != "ehdokas" or merkinta.get("vaali") != vaali.tunnus:
            continue
        tunniste = merkinta["tunniste"]
        ehdokas = avaimittain.get((str(merkinta["vaalipiirinro"]), int(merkinta["numero"])))
        if tunniste not in henkilot:
            virheet.append(f"{tunniste}: käsin yhdistetyllä ei ole henkilötiedostoa")
        elif ehdokas is None:
            virheet.append(f"{tunniste}: käsin osoitettua ehdokasta ei ole aineistossa")
        elif not sopii(ehdokas, henkilot[tunniste], vaali.vuosi, aiemmat[tunniste]):
            virheet.append(f"{tunniste}: käsin osoitetun ehdokkaan nimi tai ikä ei täsmää")
        else:
            parit[tunniste] = ehdokas
    varatut = {e.avain for e in parit.values()}

    sukunimittain: dict[str, list[Ehdokas]] = defaultdict(list)
    for ehdokas in ehdokkaat:
        if ehdokas.avain not in varatut:
            sukunimittain[_normalisoi(ehdokas.sukunimi)].append(ehdokas)
    osumat: dict[str, list[Ehdokas]] = {}
    for tunniste, henkilo in henkilot.items():
        if tunniste in parit:
            continue
        sukunimet = {_normalisoi(n["sukunimi"]) for n in [henkilo["nimi"], *aiemmat[tunniste]]}
        ehdolla = [e for sukunimi in sorted(sukunimet) for e in sukunimittain.get(sukunimi, [])
                   if sopii(e, henkilo, vaali.vuosi, aiemmat[tunniste])]
        if ehdolla:
            osumat[tunniste] = ehdolla
    kaytto: dict[tuple[str, int], list[str]] = defaultdict(list)
    for tunniste, lista in osumat.items():
        for ehdokas in lista:
            kaytto[ehdokas.avain].append(tunniste)
    epaselvat: list[str] = []
    for tunniste, lista in sorted(osumat.items()):
        if len(lista) == 1 and len(kaytto[lista[0].avain]) == 1:
            parit[tunniste] = lista[0]
        else:
            epaselvat.append(tunniste)
    return parit, epaselvat, virheet


# -- väitteet ja tiedostot -------------------------------------------------------------------


def valittu_ilman_ehdokkuutta(
    henkilot: dict[str, dict], parit: dict[str, Ehdokas], vaali: Vaali
) -> list[str]:
    """Henkilöt, joiden edustajakausi alkoi heti vaalien jälkeen mutta ehdokkuutta ei löytynyt.

    Tällainen henkilö on ollut ehdolla, joten puuttuva pari kertoo yleensä nimenmuutoksesta
    tai poikkeavasta nimen kirjoitusasusta. Tapaus ratkaistaan käsin.
    """
    alku = date.fromisoformat(vaali.paiva)
    loppu = (alku + timedelta(days=30)).isoformat()
    tulos = []
    for tunniste, henkilo in henkilot.items():
        if tunniste in parit:
            continue
        for vaite in henkilo["vaitteet"]:
            alkaen = vaite.get("alkaen")
            if vaite["ominaisuus"] == "edustajakausi" and alkaen and vaali.paiva <= alkaen <= loppu:
                tulos.append(tunniste)
                break
    return sorted(tulos)


def ehdokkuusvaite(vaali: Vaali, ehdokas: Ehdokas, tulos: str, haettu: str) -> dict:
    return {
        "ominaisuus": "ehdokkuus",
        "arvo": {
            "vaali": vaali.vaali,
            "vuosi": vaali.vuosi,
            "alue": ehdokas.alue,
            "puolue": ehdokas.puolue,
            "puoluetunniste": ehdokas.puoluetunniste,
            "numero": ehdokas.numero,
            "tulos": tulos,
        },
        "alkupera": "tuotu",
        "lahde": {
            "tyyppi": "virallinen-rekisteri",
            "nimi": vaali.nimi,
            "url": vaali.ehdokkaat_url,
            "haettu": haettu,
        },
    }


def _on_saman_vaalin(vaite: dict, vaali: Vaali) -> bool:
    arvo = vaite.get("arvo")
    return (
        vaite.get("ominaisuus") == "ehdokkuus"
        and vaite.get("alkupera") == "tuotu"
        and isinstance(arvo, dict)
        and arvo.get("vaali") == vaali.vaali
        and arvo.get("vuosi") == vaali.vuosi
    )


def lataa_henkilot(hakemisto: Path) -> dict[str, dict]:
    return {polku.stem: lataa_yaml(polku) for polku in sorted(hakemisto.glob("*.yaml"))}


def tuo(
    vaali: Vaali,
    ehdokkaat_sisalto: bytes,
    tulokset_polku: Path,
    henkilot_hakemisto: Path = HENKILOT,
    tiedot_hakemisto: Path = TIEDOT,
    haettu: str | None = None,
    kasin: list[dict] | None = None,
) -> dict:
    """Lisää vaalin ehdokkuusväitteet olemassa oleviin henkilötiedostoihin."""
    haettu = haettu or date.today().isoformat()
    ehdokkaat = lue_ehdokkaat(ehdokkaat_sisalto)
    valinnat = lue_valintatiedot(tulokset_polku)
    henkilot = lataa_henkilot(henkilot_hakemisto)
    kasin = lataa_yhdistamiset() if kasin is None else kasin
    parit, epaselvat, kasin_virheet = yhdista(ehdokkaat, henkilot, vaali, kasin)
    skeema, sanasto = lataa_skeema(), lataa_sanasto()

    virheet: dict[str, list[str]] = {}
    for tunniste, henkilo in henkilot.items():
        muut = [v for v in henkilo["vaitteet"] if not _on_saman_vaalin(v, vaali)]
        uudet = []
        if tunniste in parit:
            ehdokas = parit[tunniste]
            tulos = valinnat.get(ehdokas.avain, "ei-tiedossa")
            uudet = [ehdokkuusvaite(vaali, ehdokas, tulos, haettu)]
        if len(muut) == len(henkilo["vaitteet"]) and not uudet:
            continue
        henkilo["vaitteet"] = muut + uudet
        ongelmat = validoi_henkilo(henkilo, tunniste, skeema, sanasto)
        if ongelmat:
            virheet[tunniste] = ongelmat
            continue
        kirjoita(henkilo, henkilot_hakemisto / f"{tunniste}.yaml")

    tulosjakauma: dict[str, int] = defaultdict(int)
    for arvo in valinnat.values():
        tulosjakauma[arvo] += 1
    tiedot = {
        "vaali": vaali.tunnus,
        "nimi": vaali.nimi,
        "vaalipaiva": vaali.paiva,
        "haettu": datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "ehdokkaat_url": vaali.ehdokkaat_url,
        "ehdokkaat_sha256": hashlib.sha256(ehdokkaat_sisalto).hexdigest(),
        "tulokset_url": vaali.tulokset_url,
        "tulokset_sha256": hashlib.sha256(tulokset_polku.read_bytes()).hexdigest(),
        "ehdokkaita": len(ehdokkaat),
        "tulosjakauma": dict(sorted(tulosjakauma.items())),
        "henkilotiedostoja": len(henkilot),
        "yhdistetty": len(parit),
        "epaselvat": epaselvat,
        "valittu_ilman_ehdokkuutta": valittu_ilman_ehdokkuutta(henkilot, parit, vaali),
        "kasin_yhdistettyjen_virheet": kasin_virheet,
        "virheet": virheet,
    }
    tiedot_hakemisto.mkdir(parents=True, exist_ok=True)
    (tiedot_hakemisto / f"{vaali.tunnus}.json").write_text(
        json.dumps(tiedot, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return tiedot


def hae(url: str, kohde: Path) -> Path:
    """Lataa tiedoston välimuistiin, jos sitä ei vielä ole."""
    if kohde.exists():
        return kohde
    kohde.parent.mkdir(parents=True, exist_ok=True)
    with httpx.Client(headers={"User-Agent": KAYTTAJAAGENTTI}, timeout=600.0,
                      follow_redirects=True) as asiakas:
        vastaus = asiakas.get(url)
        vastaus.raise_for_status()
        kohde.write_bytes(vastaus.content)
    return kohde


def main(argumentit: list[str] | None = None) -> int:
    argumentit = sys.argv[1:] if argumentit is None else argumentit
    tuntemattomat = [a for a in argumentit if a not in VAALIT]
    if not argumentit or tuntemattomat:
        print("Anna tuotavat vaalit. Tuetut:", ", ".join(VAALIT))
        return 2
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    paluu = 0
    for tunnus in argumentit:
        vaali = VAALIT[tunnus]
        ehdokkaat = hae(vaali.ehdokkaat_url, VALIMUISTI / tunnus / "ehd_maa.csv")
        tulokset = hae(vaali.tulokset_url, VALIMUISTI / tunnus / "tulokset.zip")
        tiedot = tuo(vaali, ehdokkaat.read_bytes(), tulokset)
        print(f"{tunnus}: ehdokkaita {tiedot['ehdokkaita']}, yhdistetty {tiedot['yhdistetty']}, "
              f"epäselviä {len(tiedot['epaselvat'])}, "
              f"valittu ilman ehdokkuutta {len(tiedot['valittu_ilman_ehdokkuutta'])}, "
              f"virheitä {len(tiedot['virheet'])}")
        if tiedot["virheet"] or tiedot["kasin_yhdistettyjen_virheet"]:
            paluu = 1
    return paluu


if __name__ == "__main__":
    raise SystemExit(main())
