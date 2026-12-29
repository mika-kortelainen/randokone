"""Tarkistuksen työkalut: tiivistelmän erotus, päätösten vienti ja tiedoston muotoilu."""

import json

from rakennus.lait import tarkista_kuvaukset, tarkistusaineisto
from tuonti.eduskunta_tiivistelmat import erota, tekstiksi, tuo, valimuistitiedosto
from tyokalut.hyvaksy import alkukommentti, main, muotoile, sovella
from tyokalut.validoi import lataa_yaml

ALKU = "# Keksitty tiedosto\n# toinen rivi"


def _rivi(**muutokset):
    return {
        "asia": "HE 1/2024 vp",
        "kuvaus": "Säätää keksitystä asiasta.",
        "tila": "luonnos",
        "aiheet": ["yksi"],
        "lahde": "https://example.org/he1",
        **muutokset,
    }


def _paatos(**muutokset):
    return {
        "asia": "HE 1/2024 vp",
        "paatos": "hyvaksy",
        "kuvaus": "Säätää keksitystä asiasta.",
        "aiheet": ["yksi"],
        "nahty": {"kuvaus": "Säätää keksitystä asiasta.", "aiheet": ["yksi"]},
        **muutokset,
    }


def test_erota_poimii_jakson_kappaleet():
    html = (
        "<h2>ESITYKSEN PÄÄASIALLINEN SISÄLTÖ</h2><p>Ensimmäinen   kappale.</p>"
        "<p>Toinen\nkappale.</p><h2>PERUSTELUT</h2><p>Ei kuulu.</p>"
    )
    assert erota(tekstiksi(html)) == "Ensimmäinen kappale.\nToinen kappale."
    assert erota("Asiakirja ilman jaksoa") is None


def test_tiivistelmien_tuonti_valimuistista(tmp_path):
    asiat = {
        "HE 1/2024 vp": {"asiakirja": "https://example.org/he1"},
        "KAA 1/2024 vp": {"asiakirja": None},
    }
    valimuisti = tmp_path / "v"
    valimuisti.mkdir()
    valimuistitiedosto("HE 1/2024 vp", valimuisti).write_text(
        "PÄÄASIALLINEN SISÄLTÖ\n Keksitty sisältö. \n\nPERUSTELUT\n", encoding="utf-8"
    )
    tiedosto = tmp_path / "t.json"
    assert tuo(asiat, None, tiedosto, valimuisti, haettu="2027-01-01") == (1, ["KAA 1/2024 vp"])
    assert tuo(asiat, None, tiedosto, valimuisti, haettu="2027-02-02") == (1, ["KAA 1/2024 vp"])
    tulos = json.loads(tiedosto.read_text(encoding="utf-8"))
    assert tulos == {
        "HE 1/2024 vp": {
            "teksti": "Keksitty sisältö.",
            "lahde": "https://example.org/he1",
            "haettu": "2027-01-01",
        }
    }


def test_muotoilu_sailyy_luettuna_samana(tmp_path):
    rivit = [
        _rivi(kuvaus='Säätää "keksitystä" asiasta: 1 \\ 2.', huomio="Tarkista lähde."),
        _rivi(asia="HE 2/2024 vp", aiheet=["yksi", "kaksi"]),
    ]
    teksti = muotoile(rivit, ALKU)
    polku = tmp_path / "lait.yaml"
    polku.write_text(teksti, encoding="utf-8")
    assert lataa_yaml(polku) == rivit
    assert alkukommentti(teksti) == ALKU
    assert muotoile(lataa_yaml(polku), alkukommentti(teksti)) == teksti


def test_hyvaksynta_merkitsee_tilan_ja_poistaa_huomion():
    rivit = [_rivi(huomio="Tarkista lähde.")]
    paatos = _paatos(kuvaus="Säätää korjatusta asiasta.", aiheet=["kaksi"])
    assert sovella(rivit, [paatos], "keksitty-tunnus", "2027-01-02") == (["HE 1/2024 vp"], [], [])
    assert rivit[0] == {
        "asia": "HE 1/2024 vp",
        "kuvaus": "Säätää korjatusta asiasta.",
        "tila": "hyvaksytty",
        "aiheet": ["kaksi"],
        "lahde": "https://example.org/he1",
        "hyvaksyja": "keksitty-tunnus",
        "hyvaksytty": "2027-01-02",
    }
    assert tarkista_kuvaukset(rivit, {}, {"yksi", "kaksi"}) == []


def test_muuttunut_kuvaus_ohitetaan_ja_palautus_ei_muuta_tietoja():
    rivit = [_rivi(kuvaus="Säätää muuttuneesta asiasta."), _rivi(asia="HE 2/2024 vp")]
    paatokset = [
        _paatos(),
        _paatos(asia="HE 2/2024 vp", paatos="palauta", huomautus="Luku puuttuu."),
        _paatos(asia="HE 3/2024 vp"),
    ]
    alkuperaiset = json.loads(json.dumps(rivit))
    hyvaksytyt, palautetut, ohitetut = sovella(rivit, paatokset, "keksitty-tunnus", "2027-01-02")
    assert hyvaksytyt == []
    assert palautetut == [("HE 2/2024 vp", "Luku puuttuu.")]
    assert [asia for asia, _ in ohitetut] == ["HE 1/2024 vp", "HE 3/2024 vp"]
    assert rivit == alkuperaiset


def test_huomio_ei_kelpaa_hyvaksytylle():
    rivi = _rivi(tila="hyvaksytty", hyvaksyja="x", hyvaksytty="2027-01-02", huomio="Tarkista.")
    assert any("huomio" in v for v in tarkista_kuvaukset([rivi], {}, {"yksi"}))


def test_virheellinen_paatos_ei_muuta_tiedostoa(tmp_path, capsys):
    kuvaukset = tmp_path / "lait.yaml"
    kuvaukset.write_text(muotoile([_rivi()], ALKU), encoding="utf-8")
    ennen = kuvaukset.read_text(encoding="utf-8")
    vienti = tmp_path / "p.json"
    vienti.write_text(
        json.dumps({"muoto": 1, "paatokset": [_paatos(kuvaus="Ei pistettä lopussa")]}),
        encoding="utf-8",
    )
    koodi = main([str(vienti), "--hyvaksyja", "keksitty-tunnus", "--kuvaukset", str(kuvaukset)])
    assert koodi == 1
    assert kuvaukset.read_text(encoding="utf-8") == ennen
    assert "ei pääty pisteeseen" in capsys.readouterr().out


def test_tarkistusaineisto_yhdistaa_lahteet():
    kuvaukset = {"HE 1/2024 vp": _rivi(huomio="Tarkista lähde.")}
    asiat = {"HE 1/2024 vp": {"nimeke": "Keksitty esitys", "valiokunta": "Keksitty valiokunta"}}
    rivit = tarkistusaineisto(kuvaukset, asiat, {"HE 1/2024 vp": {"teksti": "Jakso."}})
    assert rivit[0]["nimeke"] == "Keksitty esitys"
    assert rivit[0]["tiivistelma"] == "Jakso."
    assert rivit[0]["huomio"] == "Tarkista lähde."
    assert tarkistusaineisto(kuvaukset, {}, {})[0]["tiivistelma"] is None


def test_tavoite_ei_kelpaa_kuvaukseksi():
    rivi = _rivi(kuvaus="Uudistaa keksityn tuen; tavoitteena on vähentää sen käyttöä.")
    assert any("tavoitteen" in v for v in tarkista_kuvaukset([rivi], {}, {"yksi"}))
