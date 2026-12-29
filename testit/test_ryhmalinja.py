import pytest

from laskenta.ryhmalinja import Aanestys, Aani, laske_poikkeamat, ryhmien_enemmistot


def aanestys(tunnus: str, *rivit: tuple[str, str | None, str]) -> Aanestys:
    return Aanestys(tunnus, tuple(Aani(nro, ryhma, aani) for nro, ryhma, aani in rivit))


def test_enemmisto_lasketaan_vain_jaa_ja_ei_aanista():
    a = aanestys(
        "2026-1-1",
        ("1", "a", "jaa"),
        ("2", "a", "jaa"),
        ("3", "a", "ei"),
        ("4", "a", "tyhjaa"),
        ("5", "a", "poissa"),
    )
    assert ryhmien_enemmistot(a) == {"a": "jaa"}


def test_enemmiston_vastainen_aani_on_poikkeama():
    tulos = laske_poikkeamat(
        [aanestys("2026-1-1", ("1", "a", "jaa"), ("2", "a", "jaa"), ("3", "a", "ei"))]
    )
    assert tulos["3"].poikkeamia == 1
    assert tulos["3"].poikkeamat == ["2026-1-1"]
    assert tulos["3"].vertailtavia == 1
    assert tulos["1"].poikkeamia == 0
    assert tulos["1"].vertailtavia == 1


def test_tyhjaa_ja_poissa_eivat_ole_poikkeamia():
    tulos = laske_poikkeamat(
        [
            aanestys(
                "2026-1-1",
                ("1", "a", "jaa"),
                ("2", "a", "jaa"),
                ("3", "a", "tyhjaa"),
                ("4", "a", "poissa"),
            )
        ]
    )
    assert tulos["3"].poikkeamia == 0 and tulos["3"].vertailtavia == 0
    assert tulos["3"].tyhjaa == 1
    assert tulos["4"].poikkeamia == 0 and tulos["4"].vertailtavia == 0
    assert tulos["4"].poissa == 1


def test_tasatilanne_jaa_laskennasta_pois():
    tulos = laske_poikkeamat([aanestys("2026-1-1", ("1", "a", "jaa"), ("2", "a", "ei"))])
    assert tulos["1"].vertailtavia == 0
    assert tulos["1"].tasatilanne == 1
    assert tulos["2"].poikkeamia == 0


def test_yhden_hengen_ryhmaa_ei_lasketa():
    tulos = laske_poikkeamat(
        [aanestys("2026-1-1", ("1", "yksin", "ei"), ("2", "a", "jaa"), ("3", "a", "jaa"))]
    )
    assert tulos["1"].vertailtavia == 0
    assert tulos["1"].yhden_hengen_ryhma == 1
    assert tulos["1"].poikkeamaosuus is None


def test_puuttuva_ryhma_raportoidaan_eika_vertailla():
    tulos = laske_poikkeamat(
        [aanestys("2026-1-1", ("1", None, "ei"), ("2", "a", "jaa"), ("3", "a", "jaa"))]
    )
    assert tulos["1"].ryhma_puuttuu == 1
    assert tulos["1"].vertailtavia == 0


def test_ryhma_maaraytyy_aanestyshetken_mukaan():
    tulos = laske_poikkeamat(
        [
            aanestys("2026-1-1", ("1", "a", "ei"), ("2", "a", "jaa"), ("3", "a", "jaa")),
            aanestys("2026-1-2", ("1", "b", "ei"), ("4", "b", "ei"), ("5", "b", "ei")),
        ]
    )
    assert tulos["1"].vertailtavia == 2
    assert tulos["1"].poikkeamia == 1
    assert tulos["1"].poikkeamaosuus == 0.5


def test_aanijakauma_kertyy_kaikista_aanestyksista():
    tulos = laske_poikkeamat(
        [
            aanestys("2026-1-1", ("1", "a", "jaa"), ("2", "a", "jaa")),
            aanestys("2026-1-2", ("1", "a", "poissa"), ("2", "a", "ei")),
        ]
    )
    assert (tulos["1"].jaa, tulos["1"].poissa, tulos["1"].aanestyksia) == (1, 1, 2)


def test_tuntematon_aani_hylataan():
    with pytest.raises(ValueError):
        Aani("1", "a", "ehka")
