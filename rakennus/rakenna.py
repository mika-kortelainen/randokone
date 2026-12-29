"""Rakentaa sivuston aineiston henkilötiedostoista ja tuoduista aineistoista.

Tuloste (oletuksena hakemistoon ``rakennettu/``, jota ei tallenneta repositorioon):

    meta.json                    rakennuksen tiedot ja aineiston kattavuus
    vaalipiirit.json             vaalipiirit ja henkilömäärät
    vaalipiirit/<tunnus>.json    yhden vaalipiirin henkilöt suodatukseen tarvittavin tiedoin
    henkilot/<tunniste>.json     yhden henkilön kortti: väitteet lähteineen ja johdetut tiedot

Vaalipiiritiedosto on pieni ja riittää listaan, suodatukseen ja arvontaan. Kortin
yksityiskohdat ladataan vasta korttia avattaessa.

Periaatteet:

- Kaikki johdettu tieto lasketaan tässä, ei selaimessa. Laskentasäännöt ovat
  hakemistossa ``laskenta/`` ja dokumentissa docs/02-tietomalli.md.
- Tuntematon on ``null``, ei koskaan oletusarvo. Suodatin päättää, miten sitä kohdellaan.
- Sama syöte tuottaa saman tulosteen. Vain meta.json sisältää rakennushetken.

Käyttö:

    python -m rakennus.rakenna [kohdehakemisto]
"""

from __future__ import annotations

import json
import shutil
import sys
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import UTC, datetime
from pathlib import Path

from laskenta.puolueet import Listat, lataa_listat, puoluehistoria
from laskenta.ryhmalinja import Aanestys, Aani, Tulos, laske_poikkeamat, ryhmien_enemmistot
from tuonti.eduskunta_aanestykset import (
    HAKEMISTO as AANESTYKSET,
)
from tuonti.eduskunta_aanestykset import (
    VAALIKAUDEN_ALKU,
    VAALIKAUDEN_VUODET,
    lue_tiiviit,
)
from tuonti.eduskunta_edustajat import slug
from tyokalut.validoi import lataa_yaml

from .lait import (
    AIHEET,
    ASIAT,
    KUVAUKSET,
    TIIVISTELMAT,
    lataa_aiheet,
    lataa_asiat,
    lataa_kuvaukset,
    lopulliset_aanestykset,
    tarkistusaineisto,
)

JUURI = Path(__file__).resolve().parent.parent
HENKILOT = JUURI / "data" / "henkilot"
TUTKINTOTASOT = JUURI / "laskenta" / "tutkintotasot.yaml"
KOHDE = JUURI / "rakennettu"

VAALIVUOSI = 2027
VAALI = "eduskuntavaalit"
MUOTOVERSIO = 1


def _kirjoita(polku: Path, tiedot) -> None:
    polku.parent.mkdir(parents=True, exist_ok=True)
    polku.write_text(
        json.dumps(tiedot, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n",
        encoding="utf-8",
    )


def _arvot(henkilo: dict, ominaisuus: str) -> list[dict]:
    return [v for v in henkilo["vaitteet"] if v["ominaisuus"] == ominaisuus]


def _ensimmainen(henkilo: dict, ominaisuus: str):
    vaitteet = _arvot(henkilo, ominaisuus)
    return vaitteet[0]["arvo"] if vaitteet else None


def _voimassa(vaitteet: list[dict]) -> list[dict]:
    return [v for v in vaitteet if v.get("paattyen") is None]


# -- johdetut tiedot -------------------------------------------------------------------------


def ehdokkuudet(henkilo: dict) -> list[dict]:
    omat = [v["arvo"] for v in _arvot(henkilo, "ehdokkuus") if v["arvo"]["vaali"] == VAALI]
    return sorted(omat, key=lambda e: e["vuosi"])


def _eduskuntakaudet(henkilo: dict) -> list[dict]:
    return [
        v for v in _arvot(henkilo, "edustajakausi") if v["arvo"].get("toimielin") == "eduskunta"
    ]


def istuva(henkilo: dict) -> bool:
    return bool(_voimassa(_eduskuntakaudet(henkilo)))


def kokemus(henkilo: dict) -> str:
    """Kokemus eduskuntavaaleista ennen vuoden 2027 vaaleja.

    Luokat perustuvat vaalituloksiin. Varasijalta eduskuntaan noussut entinen edustaja
    on "aiemmin-ehdolla", ja tieto edustajuudesta on kentässä ``ollut_kansanedustaja``.
    """
    aiemmat = [e for e in ehdokkuudet(henkilo) if e["vuosi"] < VAALIVUOSI]
    if istuva(henkilo):
        return "istuva-kansanedustaja"
    if any(e["tulos"] == "valittu" for e in aiemmat):
        return "aiemmin-valittu"
    if aiemmat:
        return "aiemmin-ehdolla"
    return "ensikertalainen"


def _nimi(teksti: str) -> str:
    return " ".join(teksti.lower().split())


@dataclass(frozen=True)
class Tutkintotasot:
    tasot: list[str]
    vastaavuudet: dict[str, str]
    ei_tutkintoja: frozenset[str]
    ylarajat: dict[str, str] = field(default_factory=dict)


def lataa_tutkintotasot(polku: Path = TUTKINTOTASOT) -> Tutkintotasot:
    tiedot = lataa_yaml(polku) or {}
    return Tutkintotasot(
        tasot=[taso["tunnus"] for taso in tiedot.get("tasot") or []],
        vastaavuudet={_nimi(n): t for n, t in (tiedot.get("vastaavuudet") or {}).items()},
        ei_tutkintoja=frozenset(_nimi(n) for n in tiedot.get("ei_tutkintoja") or []),
        ylarajat={_nimi(n): t for n, t in (tiedot.get("ylarajat") or {}).items()},
    )


def koulutustaso(henkilo: dict, taulukko: Tutkintotasot) -> tuple[str | None, bool]:
    """Palauttaa (taso, epävarma).

    Taso on korkein luokiteltu koulutusaste, "ei-luokiteltu", jos tutkintoja on mutta
    yhtään ei ole luokiteltu, tai None, jos tutkintotietoa ei ole. Epävarma on tosi, jos
    henkilöllä on luokittelematon tutkinto, joka voisi olla ilmoitettua tasoa korkeampi.
    Luokittelematon tutkinto ei tee tasosta epävarmaa, jos sen korkein mahdollinen aste
    (``ylarajat``) ei ylitä henkilön luokiteltua tasoa, eikä silloin, kun luokiteltu taso
    on jo korkein mahdollinen.
    """
    nimet = [_nimi(v["arvo"]["nimi"]) for v in _arvot(henkilo, "tutkinto")]
    tutkinnot = [nimi for nimi in nimet if nimi not in taulukko.ei_tutkintoja]
    if not tutkinnot:
        return None, False
    luokitellut = [taulukko.vastaavuudet[n] for n in tutkinnot if n in taulukko.vastaavuudet]
    if not luokitellut:
        return "ei-luokiteltu", True
    taso = max(luokitellut, key=taulukko.tasot.index)
    jarjestys = taulukko.tasot.index
    korkein = taulukko.tasot[-1]
    epavarma = taso != korkein and any(
        nimi not in taulukko.ylarajat or jarjestys(taulukko.ylarajat[nimi]) > jarjestys(taso)
        for nimi in tutkinnot
        if nimi not in taulukko.vastaavuudet
    )
    return taso, epavarma


def ryhmalinja_yhteenveto(tulos: Tulos | None) -> dict | None:
    if tulos is None or tulos.aanestyksia == 0:
        return None
    osuus = tulos.poikkeamaosuus
    return {
        "aanestyksia": tulos.aanestyksia,
        "jaa": tulos.jaa,
        "ei": tulos.ei,
        "tyhjaa": tulos.tyhjaa,
        "poissa": tulos.poissa,
        "vertailtavia": tulos.vertailtavia,
        "poikkeamia": tulos.poikkeamia if tulos.vertailtavia else None,
        "poikkeamaosuus": round(osuus, 4) if osuus is not None else None,
    }


# -- äänestykset -----------------------------------------------------------------------------


def lue_vaalikauden_tiiviit(hakemisto: Path) -> list[dict]:
    tiiviit = []
    for vuosi in VAALIKAUDEN_VUODET:
        if not (hakemisto / f"{vuosi}.ndjson.gz").exists():
            continue
        for tiivis in lue_tiiviit(vuosi, hakemisto):
            if not tiivis["mitatoity"] and (tiivis["pvm"] or "") >= VAALIKAUDEN_ALKU:
                tiiviit.append(tiivis)
    return tiiviit


def poikkeamien_tiedot(tiiviit: list[dict], tulokset: dict[str, Tulos]) -> dict[str, list[dict]]:
    """Jokaisen edustajan poikkeamat äänestyksen tiedoin, uusin ensin."""
    tarvitaan = {tunnus for tulos in tulokset.values() for tunnus in tulos.poikkeamat}
    tunnuksittain = {t["tunnus"]: t for t in tiiviit if t["tunnus"] in tarvitaan}
    enemmistot = {
        tunnus: ryhmien_enemmistot(Aanestys(tunnus, tuple(Aani(*a) for a in t["aanet"])))
        for tunnus, t in tunnuksittain.items()
    }
    omat = {tunnus: {a[0]: (a[1], a[2]) for a in t["aanet"]} for tunnus, t in tunnuksittain.items()}
    tulos: dict[str, list[dict]] = {}
    for henkilonro, laskettu in tulokset.items():
        rivit = []
        for tunnus in laskettu.poikkeamat:
            tiivis = tunnuksittain[tunnus]
            ryhma, aani = omat[tunnus][henkilonro]
            rivit.append(
                {
                    "tunnus": tunnus,
                    "pvm": tiivis["pvm"],
                    "asia": tiivis["asia"],
                    "asian_otsikko": tiivis["asian_otsikko"],
                    "aanestysotsikko": tiivis["otsikko"],
                    "kasittely": tiivis["kasittely"],
                    "oma_aani": aani,
                    "ryhma": ryhma,
                    "ryhman_enemmisto": enemmistot[tunnus].get(ryhma),
                    "lahde": tiivis["lahde"],
                }
            )
        rivit.sort(key=lambda r: (r["pvm"] or "", r["tunnus"]), reverse=True)
        tulos[henkilonro] = rivit
    return tulos


# -- henkilön tiedot -------------------------------------------------------------------------


def tiivistelma(
    henkilo: dict, listat: Listat, taulukko: Tutkintotasot, linja: Tulos | None
) -> dict:
    """Suodatukseen ja listaan tarvittavat tiedot yhdestä henkilöstä."""
    omat = ehdokkuudet(henkilo)
    viimeisin = omat[-1] if omat else None
    syntymavuosi = _ensimmainen(henkilo, "syntymavuosi")
    ryhmat = _voimassa(_arvot(henkilo, "eduskuntaryhma"))
    historia = puoluehistoria([v["arvo"] for v in _arvot(henkilo, "ehdokkuus")], listat, VAALI)
    taso, taso_epavarma = koulutustaso(henkilo, taulukko)
    return {
        "tunniste": henkilo["tunniste"],
        "etunimi": henkilo["nimi"]["etunimi"],
        "sukunimi": henkilo["nimi"]["sukunimi"],
        "syntymavuosi": syntymavuosi,
        "ika_vaalivuonna": VAALIVUOSI - syntymavuosi if syntymavuosi else None,
        "kotikunta": _ensimmainen(henkilo, "kotikunta"),
        "ammattinimike": _ensimmainen(henkilo, "ammattinimike"),
        "lista": viimeisin["puolue"] if viimeisin else None,
        "listan_vuosi": viimeisin["vuosi"] if viimeisin else None,
        "ehdokasnumero": viimeisin["numero"]
        if viimeisin and viimeisin["vuosi"] == VAALIVUOSI
        else None,
        "eduskuntaryhma": ryhmat[0]["arvo"] if ryhmat and istuva(henkilo) else None,
        "istuva": istuva(henkilo),
        "ollut_kansanedustaja": bool(_eduskuntakaudet(henkilo)),
        "kokemus": kokemus(henkilo),
        "ehdokkuuksia": len(omat),
        "valittu_kertaa": sum(1 for e in omat if e["tulos"] == "valittu"),
        "puoluetta_vaihtanut": historia.vaihtanut,
        "koulutustaso": taso,
        "koulutustaso_epavarma": taso_epavarma,
        "ryhmalinja": ryhmalinja_yhteenveto(linja),
    }


def kortti(
    henkilo: dict,
    yhteenveto: dict,
    listat: Listat,
    poikkeamat: list[dict],
    lopulliset: list[dict] | None = None,
) -> dict:
    """Henkilön koko kortti: väitteet lähteineen ja johdetut tiedot."""
    historia = puoluehistoria([v["arvo"] for v in _arvot(henkilo, "ehdokkuus")], listat, VAALI)
    return {
        "muotoversio": MUOTOVERSIO,
        "yhteenveto": yhteenveto,
        "puolueen_vaihdot": [
            {
                "vuodesta": v.vuodesta,
                "listalta": v.listalta,
                "vuoteen": v.vuoteen,
                "listalle": v.listalle,
            }
            for v in historia.vaihdot
        ],
        "ryhmalinjan_poikkeamat": poikkeamat,
        "lopulliset_aanestykset": lopulliset or [],
        "ulkoiset_tunnisteet": henkilo.get("ulkoiset_tunnisteet") or {},
        "vaitteet": henkilo["vaitteet"],
    }


def vaalipiiri(henkilo: dict) -> str | None:
    omat = ehdokkuudet(henkilo)
    return omat[-1]["alue"] if omat else None


# -- rakennus --------------------------------------------------------------------------------


def rakenna(
    kohde: Path = KOHDE,
    henkilot_hakemisto: Path = HENKILOT,
    aanestykset_hakemisto: Path = AANESTYKSET,
    listat: Listat | None = None,
    tutkintotasot: Path = TUTKINTOTASOT,
    rakennettu: str | None = None,
    asiat_tiedosto: Path = ASIAT,
    kuvaukset_tiedosto: Path = KUVAUKSET,
    aiheet_tiedosto: Path = AIHEET,
    tiivistelmat_tiedosto: Path = TIIVISTELMAT,
) -> dict:
    """Rakentaa koko aineiston. Palauttaa meta.json-tiedoston sisällön."""
    listat = listat or lataa_listat()
    taulukko = lataa_tutkintotasot(tutkintotasot)
    henkilot = [lataa_yaml(p) for p in sorted(henkilot_hakemisto.glob("*.yaml"))]

    tiiviit = lue_vaalikauden_tiiviit(aanestykset_hakemisto)
    linjat = laske_poikkeamat(
        Aanestys(t["tunnus"], tuple(Aani(*a) for a in t["aanet"])) for t in tiiviit
    )
    poikkeamat = poikkeamien_tiedot(tiiviit, linjat)
    asiat = lataa_asiat(asiat_tiedosto)
    aiheet = lataa_aiheet(aiheet_tiedosto)
    kuvaukset = lataa_kuvaukset(kuvaukset_tiedosto, asiat, aiheet)
    lopulliset, omat_lopulliset = lopulliset_aanestykset(tiiviit, asiat, kuvaukset)

    if kohde.exists():
        shutil.rmtree(kohde)
    piireittain: dict[str, list[dict]] = defaultdict(list)
    ilman_piiria: list[str] = []
    for henkilo in henkilot:
        numero = (henkilo.get("ulkoiset_tunnisteet") or {}).get("eduskunta")
        yhteenveto = tiivistelma(henkilo, listat, taulukko, linjat.get(numero))
        _kirjoita(
            kohde / "henkilot" / f"{henkilo['tunniste']}.json",
            kortti(
                henkilo,
                yhteenveto,
                listat,
                poikkeamat.get(numero, []),
                omat_lopulliset.get(numero, []),
            ),
        )
        piiri = vaalipiiri(henkilo)
        if piiri is None:
            ilman_piiria.append(henkilo["tunniste"])
        else:
            piireittain[piiri].append(yhteenveto)

    luettelo = []
    for nimi in sorted(piireittain):
        rivit = sorted(
            piireittain[nimi], key=lambda h: (h["sukunimi"], h["etunimi"], h["tunniste"])
        )
        tunnus = slug(nimi)
        sisalto = {"muotoversio": MUOTOVERSIO, "tunnus": tunnus, "nimi": nimi, "henkilot": rivit}
        _kirjoita(kohde / "vaalipiirit" / f"{tunnus}.json", sisalto)
        luettelo.append(
            {
                "tunnus": tunnus,
                "nimi": nimi,
                "henkiloita": len(rivit),
                "istuvia": sum(1 for h in rivit if h["istuva"]),
            }
        )
    _kirjoita(kohde / "vaalipiirit.json", {"muotoversio": MUOTOVERSIO, "vaalipiirit": luettelo})
    _kirjoita(
        kohde / "aanestykset.json",
        {"muotoversio": MUOTOVERSIO, "aiheet": aiheet, "aanestykset": lopulliset},
    )
    tiivistelmat = lataa_asiat(tiivistelmat_tiedosto)
    _kirjoita(
        kohde / "tarkistus.json",
        {
            "muotoversio": MUOTOVERSIO,
            "kuvaukset": tarkistusaineisto(kuvaukset, asiat, tiivistelmat),
        },
    )

    paivat = sorted(t["pvm"] for t in tiiviit if t["pvm"])
    vaalivuodet = sorted({e["vuosi"] for h in henkilot for e in ehdokkuudet(h)})
    meta = {
        "muotoversio": MUOTOVERSIO,
        "rakennettu": rakennettu or datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "vaali": {"laji": VAALI, "vuosi": VAALIVUOSI},
        "henkiloita": len(henkilot),
        "istuvia": sum(1 for h in henkilot if istuva(h)),
        "vaalipiireja": len(luettelo),
        "ilman_vaalipiiria": ilman_piiria,
        "kattavuus": {
            "aanestykset": {
                "maara": len(tiiviit),
                "alkaen": paivat[0] if paivat else None,
                "asti": paivat[-1] if paivat else None,
            },
            "lopulliset_aanestykset": {
                "maara": len(lopulliset),
                "asioita": len({a["asia"] for a in lopulliset}),
                "kuvauksia": sum(1 for a in lopulliset if a["kuvaus"]),
                "kuvauksia_hyvaksytty": sum(
                    1 for a in lopulliset if a["kuvaus_tila"] == "hyvaksytty"
                ),
            },
            "eduskuntavaalit": vaalivuodet,
            "ehdokkaat_2027": VAALIVUOSI in vaalivuodet,
            "tutkintotasoja_luokiteltu": len(taulukko.vastaavuudet),
        },
    }
    _kirjoita(kohde / "meta.json", meta)
    return meta


def main(argumentit: list[str] | None = None) -> int:
    argumentit = sys.argv[1:] if argumentit is None else argumentit
    kohde = Path(argumentit[0]) if argumentit else KOHDE
    meta = rakenna(kohde)
    print(
        f"Rakennettu {meta['henkiloita']} henkilöä {meta['vaalipiireja']} vaalipiiriin, "
        f"istuvia {meta['istuvia']}, äänestyksiä {meta['kattavuus']['aanestykset']['maara']}."
    )
    if meta["ilman_vaalipiiria"]:
        print("Ilman vaalipiiriä:", ", ".join(meta["ilman_vaalipiiria"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
