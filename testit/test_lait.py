"""Lopulliset äänestykset rakennetussa aineistossa ja lakien kuvausten tarkistus.

Kaikki asiat, henkilöt ja äänestykset ovat keksittyjä.
"""

import pytest
import yaml

from rakennus.lait import lataa_kuvaukset, lopulliset_aanestykset, tarkista_kuvaukset
from tuonti.eduskunta_asiat import mietintovaliokunta, tiivista

ASIAT = {
    "HE 1/2024 vp": {
        "tunnus": "HE 1/2024 vp",
        "nimeke": "Keksitty esitys laiksi",
        "valiokunta": "Keksitty valiokunta",
        "antaja": "Keksitty ministeriö",
        "asiasanat": ["keksintö"],
        "paatos": "Hyväksytty",
        "ehdotukset": [
            {"numero": 1, "nimeke": "Laki yhdestä"},
            {"numero": 2, "nimeke": "Laki kahdesta"},
        ],
        "asiakirja": "https://example.invalid/he1",
        "lahde": "https://example.invalid/asia1",
    },
}
KUVAUS = {
    "asia": "HE 1/2024 vp",
    "kuvaus": "Muuttaa keksittyä lakia.",
    "tila": "luonnos",
    "lahde": "https://example.invalid/he1",
}


def _tiivis(tunnus, otsikko, aanet, asia="HE 1/2024 vp", kasittely="Toinen käsittely"):
    return {
        "tunnus": tunnus,
        "pvm": "2024-05-0" + tunnus[-1],
        "otsikko": otsikko,
        "asia": asia,
        "kasittely": kasittely,
        "asian_otsikko": "Keksitty esitys",
        "mitatoity": False,
        "tulos": {"jaa": 2, "ei": 1, "tyhjia": 0, "poissa": 0},
        "aanet": aanet,
        "lahde": f"https://example.invalid/{tunnus}",
    }


def test_lopulliset_poimitaan_ja_omat_aanet_kootaan():
    tiiviit = [
        _tiivis(
            "2024-1-1",
            "Lakiehdotus 2, hyväksyminen / hylkääminen",
            [["1", "x", "jaa"], ["2", "x", "jaa"], ["3", "y", "ei"]],
        ),
        _tiivis(
            "2024-1-2",
            "Mietintö JAA / Etu Sukunimen lausumaehdotus EI",
            [["1", "x", "ei"], ["2", "x", "jaa"], ["3", "y", "jaa"]],
        ),
        _tiivis(
            "2024-1-3",
            "Hyväksyminen / hylkääminen",
            [["1", "x", "ei"], ["2", "x", "jaa"], ["3", "y", "poissa"]],
        ),
    ]
    luettelo, omat = lopulliset_aanestykset(tiiviit, ASIAT, {KUVAUS["asia"]: KUVAUS})

    assert [a["tunnus"] for a in luettelo] == ["2024-1-3", "2024-1-1"]  # uusin ensin
    uusin, vanhin = luettelo
    assert vanhin["osa"] == "2" and vanhin["osan_nimeke"] == "Laki kahdesta"
    assert vanhin["ryhmat_yhtenaiset"] is True
    assert uusin["ryhmat_yhtenaiset"] is False  # ryhmä x hajosi
    assert uusin["ryhmat"]["x"] == {"jaa": 1, "ei": 1, "tyhjaa": 0, "poissa": 0}
    assert uusin["valiokunta"] == "Keksitty valiokunta"
    assert uusin["kuvaus"] == "Muuttaa keksittyä lakia." and uusin["kuvaus_tila"] == "luonnos"

    assert [r["tunnus"] for r in omat["1"]] == ["2024-1-3", "2024-1-1"]
    assert omat["1"][0]["kanta"] == "vastaan" and omat["1"][1]["kanta"] == "puolesta"
    assert omat["3"][0]["kanta"] == "poissa"


def test_asia_ilman_tietoja_ja_kuvausta_on_silti_mukana():
    tiiviit = [
        _tiivis("2024-1-1", "Hyväksyminen / hylkääminen", [["1", "x", "jaa"]], asia="HE 9/2024 vp")
    ]
    luettelo, _ = lopulliset_aanestykset(tiiviit, {}, {})
    assert luettelo[0]["nimeke"] == "Keksitty esitys"
    assert luettelo[0]["kuvaus"] is None and luettelo[0]["valiokunta"] is None


@pytest.mark.parametrize(
    ("muutos", "virhe"),
    [
        ({"kuvaus": ""}, "kuvaus puuttuu"),
        ({"kuvaus": "Ei pistettä lopussa"}, "ei pääty pisteeseen"),
        ({"kuvaus": "x" * 200 + "."}, "yli 200 merkkiä"),
        ({"tila": "valmis"}, "tila ei ole"),
        ({"lahde": "kuulopuhe"}, "lähde puuttuu"),
        ({"asia": "HE 2/2024 vp"}, "asiaa ei ole"),
        ({"tila": "hyvaksytty"}, "puuttuu hyvaksyja"),
        ({"tila": "hyvaksytty", "hyvaksyja": "yllapitaja"}, "puuttuu päivämäärä"),
    ],
)
def test_virheellinen_kuvaus_hylataan(muutos, virhe):
    assert any(virhe in v for v in tarkista_kuvaukset([{**KUVAUS, **muutos}], ASIAT))


def test_kelvollinen_kuvaus_kelpaa_ja_kaksoiskappale_ei():
    hyvaksytty = {
        **KUVAUS,
        "tila": "hyvaksytty",
        "hyvaksyja": "yllapitaja",
        "hyvaksytty": "2027-01-15",
    }
    assert tarkista_kuvaukset([hyvaksytty], ASIAT) == []
    assert any("kahdesti" in v for v in tarkista_kuvaukset([KUVAUS, KUVAUS], ASIAT))


def test_virheellinen_tiedosto_pysayttaa_rakennuksen(tmp_path):
    polku = tmp_path / "lait.yaml"
    polku.write_text(yaml.safe_dump([{**KUVAUS, "tila": "valmis"}], allow_unicode=True))
    with pytest.raises(ValueError, match="tila ei ole"):
        lataa_kuvaukset(polku, ASIAT)
    assert lataa_kuvaukset(tmp_path / "puuttuu.yaml", ASIAT) == {}


def test_asian_tiivistys_ja_valiokunta_mietinnon_tunnuksesta():
    asia = {
        "eduskuntatunnus": {"fi": "HE 1/2024 vp"},
        "nimeke": {"fi": "Keksitty  esitys\nlaiksi"},
        "asiakirjatyyppinimi": {"fi": "Hallituksen esitys"},
        "antaja": {"fi": "Keksitty ministeriö"},
        "kokonaispaatosnimi": {"fi": "Hyväksytty"},
        "asiasanat": {
            "fi": [
                {"aiheteksti": "toinen", "asiasanaJarjestys": 2},
                {"aiheteksti": "ensimmäinen", "asiasanaJarjestys": 1},
            ]
        },
        "ehdotukset": {
            "fi": [
                {
                    "ehdotusnumero": 1,
                    "nimeke": "Laki yhdestä",
                    "paatosnimi": "Hyväksytty",
                    "saadoskokoelmaviite": "1/2025",
                }
            ]
        },
        "keskeisetAsiakirjat": {
            "fi": [
                {
                    "eduskuntatunnus": "HE 1/2024 vp",
                    "asiakirjatyyppikoodi": "HE",
                    "asiakirjatyyppinimi": "Hallituksen esitys",
                    "edktunnus": "EDK-2024-AK-1",
                    "htmlSaatavilla": True,
                    "valiokuntanimi": None,
                },
                {
                    "eduskuntatunnus": "YmVM 1/2024 vp",
                    "asiakirjatyyppikoodi": "YmVM",
                    "asiakirjatyyppinimi": "Valiokunnan mietintö",
                    "valiokuntanimi": None,
                },
            ]
        },
    }
    assert mietintovaliokunta(asia) == "Ympäristövaliokunta"
    tiivis = tiivista(asia, "2027-01-01")
    assert tiivis["nimeke"] == "Keksitty esitys laiksi"
    assert tiivis["asiasanat"] == ["ensimmäinen", "toinen"]
    assert tiivis["asiakirja"].endswith("/asiakirjat/edktunnus/EDK-2024-AK-1/html")
    assert tiivis["lahde"].endswith("/valtiopaivaasiat/HE%201%2F2024%20vp")
    assert tiivis["ehdotukset"][0]["saadoskokoelma"] == "1/2025"
    assert mietintovaliokunta({"keskeisetAsiakirjat": {"fi": []}}) is None


def test_aiheet_tarkistetaan_kun_luokitus_on_annettu():
    aiheet = {"yksi", "kaksi", "kolme", "nelja"}
    assert tarkista_kuvaukset([{**KUVAUS, "aiheet": ["yksi", "kaksi"]}], ASIAT, aiheet) == []
    for huono in (None, [], ["yksi", "kaksi", "kolme", "nelja"], ["yksi", "yksi"], ["outo"]):
        virheet = tarkista_kuvaukset([{**KUVAUS, "aiheet": huono}], ASIAT, aiheet)
        assert any("aihe" in v for v in virheet), huono


def test_aiheet_tulevat_aanestykseen():
    tiiviit = [_tiivis("2024-1-1", "Hyväksyminen / hylkääminen", [["1", "x", "jaa"]])]
    kuvaus = {**KUVAUS, "aiheet": ["yksi", "kaksi"]}
    luettelo, _ = lopulliset_aanestykset(tiiviit, ASIAT, {kuvaus["asia"]: kuvaus})
    assert luettelo[0]["aiheet"] == ["yksi", "kaksi"]
