"""Henkilötiedostojen validointi.

Tarkistaa jokaisen tiedoston hakemistossa data/henkilot/:

1. tiedosto noudattaa skeemaa (skeema/henkilo.schema.json)
2. tunniste vastaa tiedoston nimeä
3. ominaisuus, alkuperä ja lähdetyyppi kuuluvat sanastoon (skeema/sanasto.yaml)
4. arvon muoto vastaa ominaisuuden määrittelyä
5. itse ilmoitetun väitteen lähdetyyppi on oma-ilmoitus ja päinvastoin
6. alkaen ei ole päättyen-päivän jälkeen

Käyttö:

    python -m tyokalut.validoi [hakemisto]

Paluukoodi on 0, jos virheitä ei ole, muuten 1.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml
from jsonschema import Draft202012Validator

JUURI = Path(__file__).resolve().parent.parent
SKEEMA = JUURI / "skeema" / "henkilo.schema.json"
SANASTO = JUURI / "skeema" / "sanasto.yaml"
HENKILOT = JUURI / "data" / "henkilot"


class _Lataaja(yaml.SafeLoader):
    """YAML-lataaja, joka jättää päivämäärät merkkijonoiksi."""


_Lataaja.yaml_implicit_resolvers = {
    avain: [(tagi, lauseke) for tagi, lauseke in arvot if tagi != "tag:yaml.org,2002:timestamp"]
    for avain, arvot in yaml.SafeLoader.yaml_implicit_resolvers.items()
}


def lataa_yaml(polku: Path):
    with polku.open(encoding="utf-8") as tiedosto:
        return yaml.load(tiedosto, Loader=_Lataaja)  # noqa: S506 (SafeLoaderin aliluokka)


def lataa_sanasto(polku: Path = SANASTO) -> dict:
    return lataa_yaml(polku)


def lataa_skeema(polku: Path = SKEEMA) -> dict:
    with polku.open(encoding="utf-8") as tiedosto:
        return json.load(tiedosto)


def _tarkista_arvo(ominaisuus: str, arvo, maarittely: dict) -> list[str]:
    virheet: list[str] = []
    tyyppi = maarittely["tyyppi"]
    if tyyppi == "kokonaisluku":
        if not isinstance(arvo, int) or isinstance(arvo, bool):
            virheet.append(f"{ominaisuus}: arvon on oltava kokonaisluku")
    elif tyyppi == "merkkijono":
        if not isinstance(arvo, str) or not arvo.strip():
            virheet.append(f"{ominaisuus}: arvon on oltava ei-tyhjä merkkijono")
    elif tyyppi == "tietue":
        if not isinstance(arvo, dict):
            return [f"{ominaisuus}: arvon on oltava tietue"]
        kentat = maarittely.get("kentat", {})
        for nimi in arvo:
            if nimi not in kentat:
                virheet.append(f"{ominaisuus}: tuntematon kenttä '{nimi}'")
        for nimi, saanto in kentat.items():
            if saanto.get("pakollinen") and nimi not in arvo:
                virheet.append(f"{ominaisuus}: pakollinen kenttä '{nimi}' puuttuu")
            sallitut = saanto.get("arvot")
            if sallitut and nimi in arvo and arvo[nimi] not in sallitut:
                virheet.append(
                    f"{ominaisuus}: kentän '{nimi}' arvo '{arvo[nimi]}' ei ole sallittu"
                )
    return virheet


def validoi_henkilo(tiedot, tiedoston_nimi: str, skeema: dict, sanasto: dict) -> list[str]:
    """Palauttaa listan virheistä. Tyhjä lista tarkoittaa kelvollista tiedostoa."""
    virheet = [
        f"skeema: {'/'.join(str(osa) for osa in virhe.path) or '(juuri)'}: {virhe.message}"
        for virhe in sorted(Draft202012Validator(skeema).iter_errors(tiedot), key=str)
    ]
    if virheet:
        return virheet

    if tiedot["tunniste"] != tiedoston_nimi:
        virheet.append(
            f"tunniste '{tiedot['tunniste']}' ei vastaa tiedoston nimeä '{tiedoston_nimi}'"
        )

    ominaisuudet = sanasto["ominaisuudet"]
    for numero, vaite in enumerate(tiedot["vaitteet"], start=1):
        etuliite = f"väite {numero}"
        ominaisuus = vaite["ominaisuus"]
        if ominaisuus not in ominaisuudet:
            virheet.append(f"{etuliite}: ominaisuus '{ominaisuus}' ei kuulu sanastoon")
        else:
            virheet += [
                f"{etuliite}: {virhe}"
                for virhe in _tarkista_arvo(ominaisuus, vaite["arvo"], ominaisuudet[ominaisuus])
            ]

        tyyppi = vaite["lahde"]["tyyppi"]
        if tyyppi not in sanasto["lahdetyypit"]:
            virheet.append(f"{etuliite}: lähdetyyppi '{tyyppi}' ei kuulu sanastoon")

        oma_ilmoitus = vaite["alkupera"] == "itse-ilmoitettu"
        if oma_ilmoitus != (tyyppi == "oma-ilmoitus"):
            virheet.append(
                f"{etuliite}: alkuperä 'itse-ilmoitettu' ja lähdetyyppi 'oma-ilmoitus' "
                "kuuluvat aina yhteen"
            )

        alkaen, paattyen = vaite.get("alkaen"), vaite.get("paattyen")
        if alkaen and paattyen and alkaen > paattyen:
            virheet.append(f"{etuliite}: alkaen ({alkaen}) on päättyen-päivän ({paattyen}) jälkeen")

    return virheet


def validoi_hakemisto(hakemisto: Path = HENKILOT) -> dict[str, list[str]]:
    """Validoi kaikki hakemiston YAML-tiedostot. Palauttaa virheet tiedostoittain."""
    skeema, sanasto = lataa_skeema(), lataa_sanasto()
    tulos: dict[str, list[str]] = {}
    for polku in sorted(hakemisto.glob("*.yaml")):
        try:
            tiedot = lataa_yaml(polku)
        except yaml.YAMLError as virhe:
            tulos[polku.name] = [f"YAML-virhe: {virhe}"]
            continue
        virheet = validoi_henkilo(tiedot, polku.stem, skeema, sanasto)
        if virheet:
            tulos[polku.name] = virheet
    return tulos


def main(argumentit: list[str] | None = None) -> int:
    argumentit = sys.argv[1:] if argumentit is None else argumentit
    hakemisto = Path(argumentit[0]) if argumentit else HENKILOT
    maara = len(list(hakemisto.glob("*.yaml")))
    virheet = validoi_hakemisto(hakemisto)
    for tiedosto, lista in virheet.items():
        for virhe in lista:
            print(f"{tiedosto}: {virhe}")
    print(f"Tarkistettu {maara} tiedostoa, virheellisiä {len(virheet)}.")
    return 1 if virheet else 0


if __name__ == "__main__":
    raise SystemExit(main())
