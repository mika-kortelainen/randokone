"""Kansanedustajien tietojen tuonti eduskunnan rajapinnasta henkilötiedostoiksi.

Jokaisesta edustajasta haetaan ``GET /kansanedustajat/{henkilonro}`` ja kirjoitetaan
``data/henkilot/<tunniste>.yaml``. Jokainen väite saa alkuperän ``tuotu``, lähdetyypin
``eduskunta``, lähteen osoitteen ja hakupäivän.

Mitä tuodaan: syntymävuosi, kotikunta, ammattinimike, eduskuntaryhmät, edustajakaudet,
tutkinnot, työura, valiokuntien ja muiden toimielinten jäsenyydet.

Edustajantoimen keskeytykset (esimerkiksi Euroopan parlamentin jäsenyyden ajaksi)
vähennetään edustajakausista: kausi päättyy keskeytyksen alkupäivään ja uusi kausi alkaa
keskeytyksen loppupäivästä. Näin avoin edustajakausi tarkoittaa aina, että henkilö
istuu eduskunnassa. Keskeytys tuodaan lisäksi omana väitteenään syineen ja päivineen
sellaisena kuin lähde sen ilmoittaa (päätösloki P43). Tilalle tulleen henkilön nimeä
ei tuoda.

Mitä ei tuoda: sähköposti, puhelinnumero, syntymäpaikka, sukupuoli ja sidonnaisuudet.
Yhteystietoja ei julkaista koskaan (docs/05-toimituksellinen-linja.md), ja muut eivät
kuulu sanastoon.

Tuonti korvaa vain omat aiemmat väitteensä (alkuperä ``tuotu``, lähdetyyppi ``eduskunta``).
Kuratoituihin ja itse ilmoitettuihin väitteisiin se ei koske.

Käyttö:

    python -m tuonti.eduskunta_edustajat            nykyiset edustajat ja vaalikaudella
                                                    äänestäneet (päätösloki P35)
    python -m tuonti.eduskunta_edustajat 1504 1109  nimetyt henkilönumerot
"""

from __future__ import annotations

import logging
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path

import yaml

from tuonti.eduskunta_aanestykset import vaalikaudella_aanestaneet
from tuonti.eduskunta_api import PERUSOSOITE, EduskuntaApi
from tyokalut.validoi import lataa_sanasto, lataa_skeema, lataa_yaml, validoi_henkilo

log = logging.getLogger(__name__)

JUURI = Path(__file__).resolve().parent.parent
HAKEMISTO = JUURI / "data" / "henkilot"
LAHTEEN_NIMI = "Eduskunnan avoin data, kansanedustajat"
PAIVA = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def fi(arvo):
    if isinstance(arvo, dict):
        arvo = arvo.get("fi")
    if isinstance(arvo, str):
        arvo = arvo.strip()
    return arvo or None


def _lista(arvo) -> list:
    """Kielikohtaisen listakentän suomenkielinen lista, tai lista itse."""
    if isinstance(arvo, dict):
        arvo = arvo.get("fi")
    return arvo or []


def slug(teksti: str) -> str:
    teksti = teksti.lower().replace("å", "a").replace("ä", "a").replace("ö", "o")
    teksti = unicodedata.normalize("NFKD", teksti).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", teksti).strip("-")


def etunimi(edustaja: dict) -> str:
    return (edustaja.get("kutsumanimi") or (edustaja.get("etunimet") or "").split(" ")[0]).strip()


def tunniste(edustaja: dict) -> str:
    osat = [slug(edustaja["sukunimi"]), slug(etunimi(edustaja))]
    if edustaja.get("syntymavuosi"):
        osat.append(str(edustaja["syntymavuosi"]))
    return "-".join(osa for osa in osat if osa)


def _paiva(arvo) -> str | None:
    return arvo if isinstance(arvo, str) and PAIVA.match(arvo) else None


Jakso = tuple[str | None, str | None]


def istumajaksot(toimet: list[dict], keskeytykset: list[dict]) -> list[Jakso]:
    """Edustajakaudet, joista keskeytykset on vähennetty. Palauttaa (alkaen, päättyen) -parit."""
    jaksot: list[Jakso] = []
    for toimi in toimet:
        alku, loppu = _paiva(toimi.get("alkupvm")), _paiva(toimi.get("loppupvm"))
        sisalla = sorted(
            (k for k in keskeytykset
             if _paiva(k.get("alkupvm"))
             and (alku is None or k["alkupvm"] >= alku)
             and (loppu is None or k["alkupvm"] <= loppu)),
            key=lambda k: k["alkupvm"],
        )
        for keskeytys in sisalla:
            if alku is None or keskeytys["alkupvm"] > alku:
                jaksot.append((alku, keskeytys["alkupvm"]))
            alku = _paiva(keskeytys.get("loppupvm"))
            if alku is None:  # keskeytys jatkuu edelleen
                break
        else:
            if alku is None or loppu is None or alku < loppu:
                jaksot.append((alku, loppu))
    return jaksot


def vaitteet(edustaja: dict, haettu: str) -> list[dict]:
    """Muuntaa rajapinnan edustajatietueen väitteiksi."""
    lahde = {
        "tyyppi": "eduskunta",
        "nimi": LAHTEEN_NIMI,
        "url": f"{PERUSOSOITE}/kansanedustajat/{edustaja['henkilonro']}",
        "haettu": haettu,
    }
    tulos: list[dict] = []

    def lisaa(ominaisuus: str, arvo, alkaen=None, paattyen=None, ajallinen: bool = False) -> None:
        vaite = {"ominaisuus": ominaisuus, "arvo": arvo}
        if ajallinen:
            vaite["alkaen"] = _paiva(alkaen)
            vaite["paattyen"] = _paiva(paattyen)
        vaite["alkupera"] = "tuotu"
        vaite["lahde"] = dict(lahde)
        tulos.append(vaite)

    if isinstance(edustaja.get("syntymavuosi"), int):
        lisaa("syntymavuosi", edustaja["syntymavuosi"])
    if fi(edustaja.get("kotikunta")):
        lisaa("kotikunta", fi(edustaja["kotikunta"]))
    if fi(edustaja.get("ammatti")):
        lisaa("ammattinimike", fi(edustaja["ammatti"]))

    for ryhma in edustaja.get("eduskuntaryhmat") or []:
        if fi(ryhma.get("nimi")):
            lisaa("eduskuntaryhma", fi(ryhma["nimi"]), ryhma.get("alkupvm"), ryhma.get("loppupvm"),
                  ajallinen=True)

    jaksot = istumajaksot(
        edustaja.get("edustajatoimet") or [], edustaja.get("edustajatoimiKeskeytynyt") or []
    )
    for alkaen, paattyen in jaksot:
        lisaa("edustajakausi", {"toimielin": "eduskunta"}, alkaen, paattyen, ajallinen=True)

    for keskeytys in edustaja.get("edustajatoimiKeskeytynyt") or []:
        arvo = {"toimielin": "eduskunta"}
        if fi(keskeytys.get("selite")):
            arvo["syy"] = fi(keskeytys["selite"])
        lisaa("edustajantoimen_keskeytys", arvo, keskeytys.get("alkupvm"),
              keskeytys.get("loppupvm"), ajallinen=True)

    for koulutus in edustaja.get("koulutukset") or []:
        if not fi(koulutus.get("nimi")):
            continue
        arvo = {"nimi": fi(koulutus["nimi"])}
        if fi(koulutus.get("oppilaitos")):
            arvo["oppilaitos"] = fi(koulutus["oppilaitos"])
        if koulutus.get("vuosi") is not None:
            arvo["vuosi"] = koulutus["vuosi"]
        lisaa("tutkinto", arvo)

    for tyo in _lista(edustaja.get("tyoura")):
        if not fi(tyo.get("tyopaikka")):
            continue
        arvo = {"tyopaikka": fi(tyo["tyopaikka"])}
        if fi(tyo.get("aikajakso")):
            arvo["ajanjakso"] = fi(tyo["aikajakso"])
        lisaa("tyohistoria", arvo)

    for jasenyys in edustaja.get("valiokuntajasenyydet") or []:
        if not fi(jasenyys.get("valiokuntaNimi")):
            continue
        arvo = {"toimielin": fi(jasenyys["valiokuntaNimi"])}
        if fi(jasenyys.get("rooli")):
            arvo["tehtava"] = fi(jasenyys["rooli"])
        lisaa("luottamustehtava", arvo, jasenyys.get("alkupvm"), jasenyys.get("loppupvm"),
              ajallinen=True)

    for jasenyys in _lista(edustaja.get("toimielinjasenyydet")):
        if not fi(jasenyys.get("nimi")):
            continue
        arvo = {"toimielin": fi(jasenyys["nimi"])}
        if fi(jasenyys.get("rooli")):
            arvo["tehtava"] = fi(jasenyys["rooli"])
        lisaa("luottamustehtava", arvo, jasenyys.get("alkupvm"), jasenyys.get("loppupvm"),
              ajallinen=True)

    return tulos


def _on_oma(vaite: dict) -> bool:
    return vaite.get("alkupera") == "tuotu" and vaite.get("lahde", {}).get("tyyppi") == "eduskunta"


def hakemisto_henkilonumeroittain(hakemisto: Path) -> dict[str, Path]:
    """Olemassa olevat henkilötiedostot eduskunnan henkilönumeron mukaan."""
    tulos: dict[str, Path] = {}
    for polku in hakemisto.glob("*.yaml"):
        numero = (lataa_yaml(polku).get("ulkoiset_tunnisteet") or {}).get("eduskunta")
        if numero:
            tulos[str(numero)] = polku
    return tulos


def henkilotiedosto(edustaja: dict, haettu: str, olemassa: dict | None, tunnus: str) -> dict:
    """Rakentaa henkilötiedoston sisällön ja säilyttää muiden lähteiden väitteet."""
    muut = [v for v in (olemassa or {}).get("vaitteet", []) if not _on_oma(v)]
    tunnisteet = dict((olemassa or {}).get("ulkoiset_tunnisteet") or {})
    tunnisteet["eduskunta"] = str(edustaja["henkilonro"])
    return {
        "tunniste": tunnus,
        "nimi": {"etunimi": etunimi(edustaja), "sukunimi": edustaja["sukunimi"].strip()},
        "ulkoiset_tunnisteet": tunnisteet,
        "vaitteet": vaitteet(edustaja, haettu) + muut,
    }


def kirjoita(tiedot: dict, polku: Path) -> None:
    polku.write_text(
        yaml.safe_dump(tiedot, allow_unicode=True, sort_keys=False, width=100), encoding="utf-8"
    )


def tuo(
    api: EduskuntaApi,
    henkilonumerot: list[str],
    hakemisto: Path = HAKEMISTO,
    haettu: str | None = None,
) -> dict[str, list[str]]:
    """Tuo annetut edustajat. Palauttaa virheet henkilönumeroittain."""
    haettu = haettu or date.today().isoformat()
    hakemisto.mkdir(parents=True, exist_ok=True)
    skeema, sanasto = lataa_skeema(), lataa_sanasto()
    olemassa = hakemisto_henkilonumeroittain(hakemisto)
    virheet: dict[str, list[str]] = {}
    for numero in henkilonumerot:
        edustaja = api.kansanedustaja(numero)
        if not edustaja:
            virheet[numero] = ["rajapinta ei palauttanut edustajaa"]
            continue
        polku = olemassa.get(str(numero))
        if polku is None:
            tunnus = tunniste(edustaja)
            polku = hakemisto / f"{tunnus}.yaml"
            if polku.exists():  # sama nimi ja syntymävuosi, eri henkilö
                tunnus = f"{tunnus}-{numero}"
                polku = hakemisto / f"{tunnus}.yaml"
        aiempi = lataa_yaml(polku) if polku.exists() else None
        tiedot = henkilotiedosto(edustaja, haettu, aiempi, polku.stem)
        ongelmat = validoi_henkilo(tiedot, polku.stem, skeema, sanasto)
        if ongelmat:
            virheet[numero] = ongelmat
            continue
        kirjoita(tiedot, polku)
        olemassa[str(numero)] = polku
    return virheet


def nykyiset(api: EduskuntaApi) -> list[str]:
    return [str(e["tunnus"]) for e in api.kansanedustajaluettelo() if e.get("aktiivinen")]


def main(argumentit: list[str] | None = None) -> int:
    argumentit = sys.argv[1:] if argumentit is None else argumentit
    logging.basicConfig(level=logging.WARNING, format="%(message)s")
    with EduskuntaApi() as api:
        numerot = argumentit or sorted(
            set(nykyiset(api)) | set(vaalikaudella_aanestaneet()), key=int
        )
        virheet = tuo(api, numerot)
    for numero, lista in virheet.items():
        for virhe in lista:
            print(f"{numero}: {virhe}")
    print(f"Tuotu {len(numerot) - len(virheet)} edustajaa, virheitä {len(virheet)}.")
    return 1 if virheet else 0


if __name__ == "__main__":
    raise SystemExit(main())
