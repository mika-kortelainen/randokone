"""Testien apuvälineet: keksitty eduskunnan rajapinta ilman verkkoyhteyttä.

Kaikki henkilöt ja äänestykset ovat keksittyjä.
"""

from __future__ import annotations

import json

import httpx

from tuonti.eduskunta_api import EduskuntaApi

PERUS = "https://api.eduskunta.fi/api/v1"


def kieli(teksti: str | None) -> dict:
    return {"fi": teksti, "sv": teksti, "en": teksti}


def aanestystietue(tunnus: str, rivit: list[tuple[str, str | None, str]], **muut) -> dict:
    """Rajapinnan muotoinen äänestys. rivit: (henkilonumero, ryhmälyhenne, käyttäytyminen)."""
    vuosi, istunto, numero = tunnus.split("-")
    laskuri = {"Jaa": 0, "Ei": 0, "Tyhjää": 0, "Poissa": 0}
    for _, _, kaytos in rivit:
        if kaytos in laskuri:
            laskuri[kaytos] += 1
    tietue = {
        "id": tunnus,
        "istuntovpvuosi": vuosi,
        "istuntonumero": istunto,
        "aanestysnumero": numero,
        "istuntopvm": f"{vuosi}-03-01+02:00",
        "aanestysotsikko": kieli("Mietinnön hyväksyminen JAA / hylkääminen EI"),
        "aanestysmitatoity": False,
        "kohta": {
            "kasittelyotsikkonimi": kieli("Ainoa käsittely"),
            "otsikko": kieli("Keksitty esitys"),
            "asiakirjat": {"paaasiakirjaEduskuntatunnus": kieli(f"HE 1/{vuosi} vp")},
        },
        "aanestystapahtumat": [
            {
                "henkilonumero": nro,
                "sukunimi": f"Sukunimi{nro}",
                "etunimi": "Etunimi",
                "edkryhmalyhenne": kieli(ryhma) if ryhma else None,
                "kayttaytyminen": kieli(kaytos),
            }
            for nro, ryhma, kaytos in rivit
        ],
        "aanestystulos": {
            "jaa": laskuri["Jaa"],
            "ei": laskuri["Ei"],
            "tyhjia": laskuri["Tyhjää"],
            "poissa": laskuri["Poissa"],
            "yhteensa": len(rivit),
        },
    }
    tietue.update(muut)
    return tietue


def edustajatietue(numero: str = "99999", **muut) -> dict:
    """Rajapinnan muotoinen keksitty kansanedustaja."""
    tietue = {
        "henkilonro": numero,
        "etunimet": "Erkki Olavi",
        "sukunimi": "Esimerkki",
        "kutsumanimi": "Erkki",
        "kotikunta": "Esimerkkilä",
        "syntymavuosi": 1970,
        "syntymapaikka": "Toinenkunta",
        "sukupuolikoodi": "Mies",
        "ammatti": kieli("opettaja"),
        "sahkoposti": "erkki.esimerkki@example.invalid",
        "puhelinnumero": "000 0000000",
        "eduskuntaryhmat": [
            {"nimi": kieli("Esimerkkiryhmä"), "tunnus": "ESIM01", "alkupvm": "2019-04-17",
             "loppupvm": "2023-04-04"},
            {"nimi": kieli("Toinen ryhmä"), "tunnus": "TOIN01", "alkupvm": "2023-04-05",
             "loppupvm": None},
        ],
        "edustajatoimet": [{"alkupvm": "2019-04-17", "loppupvm": None}],
        "koulutukset": [
            {"vuosi": 1996, "nimi": kieli("filosofian maisteri"),
             "oppilaitos": kieli("Esimerkkilän yliopisto")}
        ],
        "tyoura": {
            "fi": [{"tyopaikka": "Esimerkkilän koulu, opettaja", "aikajakso": "1997-2019"}],
            "sv": [],
            "en": [],
        },
        "valiokuntajasenyydet": [
            {"rooli": kieli("Jäsen"), "valiokuntaTunnus": "SIV01",
             "valiokuntaNimi": kieli("Sivistysvaliokunta"), "alkupvm": "2019-06-18",
             "loppupvm": None}
        ],
        "toimielinjasenyydet": {
            "fi": [{"nimi": "Keksitty valtuuskunta", "rooli": "Varajäsen",
                    "alkupvm": "2023-06-28", "loppupvm": None}],
            "sv": [],
            "en": [],
        },
        "sidonnaisuudet": {"fi": [{"sidonta": "Keksitty Oy", "vuosi": "2026"}], "sv": [], "en": []},
    }
    tietue.update(muut)
    return tietue


class ValeRajapinta:
    """Vastaa pyyntöihin muistissa olevilla keksityillä tiedoilla."""

    def __init__(self, *, aanestykset=None, edustajat=None, laskuri_ero: int = 0,
                 tilat=("RUNNING", "COMPLETED"), virheita_ensin: int = 0):
        self.aanestykset = {a["id"]: a for a in (aanestykset or [])}
        self.edustajat = {e["henkilonro"]: e for e in (edustajat or [])}
        self.laskuri_ero = laskuri_ero
        self.tilat = list(tilat)
        self.virheita_ensin = virheita_ensin
        self.pyynnot: list[tuple[str, str]] = []
        self._tyot: dict[str, dict] = {}

    def _valitse(self, runko: dict) -> list[dict]:
        ehto = runko.get("expression") or {}
        vuosi = ehto.get("stringValue")
        return [a for a in self.aanestykset.values() if not vuosi or a["istuntovpvuosi"] == vuosi]

    def __call__(self, pyynto: httpx.Request) -> httpx.Response:
        polku = pyynto.url.path
        self.pyynnot.append((pyynto.method, polku))
        if self.virheita_ensin > 0:
            self.virheita_ensin -= 1
            return httpx.Response(503)
        if polku.endswith("/search/count"):
            runko = json.loads(pyynto.content)
            return httpx.Response(200, json={"count": len(self._valitse(runko)) + self.laskuri_ero})
        if polku.endswith("/search/dataset"):
            tyo = f"tyo{len(self._tyot) + 1}"
            self._tyot[tyo] = {"runko": json.loads(pyynto.content), "tilat": list(self.tilat)}
            return httpx.Response(202, json={"jobId": tyo})
        if "/search/dataset/status/" in polku:
            tyo = polku.rsplit("/", 1)[1]
            tila = self._tyot[tyo]["tilat"].pop(0)
            valmis = tila == "COMPLETED"
            return httpx.Response(200, json={
                "jobId": tyo, "status": tila, "updatedAt": "2027-01-01T00:00:00Z",
                "progressPercent": 100 if valmis else 50,
                "resultUrl": f"https://tulokset.example.invalid/{tyo}" if valmis else None,
            })
        if pyynto.url.host == "tulokset.example.invalid":
            tyo = polku.strip("/")
            rivit = self._valitse(self._tyot[tyo]["runko"])
            sisalto = "".join(
                json.dumps({"id": a["id"], "type": "Aanestys", "aanestys": a}, ensure_ascii=False)
                + "\n" for a in rivit
            )
            return httpx.Response(200, content=sisalto.encode())
        if "/taysistunnot/aanestykset/" in polku:
            tunnus = polku.rsplit("/", 1)[1]
            if tunnus in self.aanestykset:
                return httpx.Response(200, json=self.aanestykset[tunnus])
            return httpx.Response(404)
        if polku.endswith("/reference-data/kansanedustajat"):
            return httpx.Response(200, json=[
                {"tunnus": numero, "nimi": e["kutsumanimi"], "sukunimi": e["sukunimi"],
                 "aktiivinen": e.get("edustajantoimenTila", "Nykyinen") == "Nykyinen"}
                for numero, e in self.edustajat.items()
            ])
        if "/kansanedustajat/" in polku:
            numero = polku.rsplit("/", 1)[1]
            if numero in self.edustajat:
                return httpx.Response(200, json=self.edustajat[numero])
            return httpx.Response(404)
        return httpx.Response(404)


def vale_api(rajapinta: ValeRajapinta) -> EduskuntaApi:
    """Asiakas, joka ei odota pyyntöjen välillä ja käyttää valerajapintaa."""
    return EduskuntaApi(get_vali=0, post_vali=0, kyselyvali=0, uusintaviiveet=(0, 0),
                        transport=httpx.MockTransport(rajapinta))
