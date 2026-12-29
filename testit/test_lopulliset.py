"""Lopullisten äänestysten valintasääntö (laskenta.lopulliset)."""

import pytest

from laskenta.lopulliset import Lopullinen, kanta, lopullinen


@pytest.mark.parametrize(
    ("asia", "kasittely", "otsikko", "odotettu"),
    [
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "Lakiehdotuksen hyväksyminen JAA / hylkääminen EI",
            Lopullinen("hyvaksyy"),
        ),
        ("HE 1/2024 vp", "Toinen käsittely", "Hyväksyminen/hylkääminen", Lopullinen("hyvaksyy")),
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "Lakiehdotusten hyväksyminen JA / hylkääminen EI",
            Lopullinen("hyvaksyy"),
        ),
        (
            "HE 1/2024 vp",
            "Ainoa käsittely",
            "Lakiehdotusten hyväksyminen JAA / hylkääminen EI",
            Lopullinen("hyvaksyy"),
        ),
        (
            "KAA 1/2024 vp",
            "Ainoa käsittely",
            "Kansalaisaloitteen hylkääminen JAA / hyväksyminen EI",
            Lopullinen("hylkaa"),
        ),
        # Lakiehdotuksen numero poimitaan otsikosta.
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "Lakiehdotus 3, hyväksyminen / hylkääminen",
            Lopullinen("hyvaksyy", "3"),
        ),
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "2. lakiehdotuksen hyväksyminen JAA / hylkääminen EI",
            Lopullinen("hyvaksyy", "2"),
        ),
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "1.-6. lakiehdotuksen hyväksyminen / hylkääminen",
            Lopullinen("hyvaksyy", "1-6"),
        ),
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "1. ja 2. lakiehdotuksen hyväksyminen JAA / hylkääminen EI",
            Lopullinen("hyvaksyy", "1,2"),
        ),
        # Lähteen kirjoitusvirhe ei pudota äänestystä pois.
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "Lakiehdotus 1, hyväkyminen / hylkääminen",
            Lopullinen("hyvaksyy", "1"),
        ),
    ],
)
def test_lopullinen_aanestys_tunnistetaan(asia, kasittely, otsikko, odotettu):
    assert lopullinen(asia, kasittely, otsikko) == odotettu


@pytest.mark.parametrize(
    ("asia", "kasittely", "otsikko"),
    [
        (
            "HE 1/2024 vp",
            "Toinen käsittely",
            "Mietinnön lausumaehdotuksen hyväksyminen JAA / hylkääminen EI",
        ),
        ("HE 1/2024 vp", "Toinen käsittely", "Mietintö JAA / Etu Sukunimen lausumaehdotus EI"),
        ("HE 1/2024 vp", "Ainoa käsittely", "Mietinnön hyväksyminen JAA / hylkääminen EI"),
        ("HE 1/2024 vp", "Ensimmäinen käsittely", "Hyväksyminen / hylkääminen"),
        ("HE 1/2024 vp", "Kokous", "32.30, lausumaehdotus, mietintö / 33"),
        (
            "M 2/2023 vp",
            "Ainoa käsittely, muut asiat",
            "Etu Sukunimen pääministeriksi valinnan hyväksyminen / hylkääminen",
        ),
        ("PNE 2/2024 vp", "Toinen käsittely", "Päätösehdotuksen hyväksyminen JAA / hylkääminen EI"),
        ("VK 1/2024 vp", "Ainoa käsittely", "Hyväksyminen / hylkääminen"),
        ("HE 1/2024 vp", "Toinen käsittely", None),
        (None, "Toinen käsittely", "Hyväksyminen / hylkääminen"),
        # Suunta jää epäselväksi: vain toinen puoli on nimetty.
        ("HE 1/2024 vp", "Toinen käsittely", "Hyväksyminen JAA / hylkääminen"),
    ],
)
def test_muu_aanestys_jaa_pois(asia, kasittely, otsikko):
    assert lopullinen(asia, kasittely, otsikko) is None


def test_kanta_kaantyy_kun_jaa_tarkoittaa_hylkaamista():
    assert kanta("jaa", "hyvaksyy") == "puolesta"
    assert kanta("ei", "hyvaksyy") == "vastaan"
    assert kanta("jaa", "hylkaa") == "vastaan"
    assert kanta("ei", "hylkaa") == "puolesta"
    assert kanta("tyhjaa", "hylkaa") == "tyhjaa"
    assert kanta("poissa", "hyvaksyy") == "poissa"
