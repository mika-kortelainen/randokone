import json

import pytest

from laskenta.ryhmalinja import laske_poikkeamat
from testit.apu import ValeRajapinta, aanestystietue, vale_api
from tuonti.eduskunta_aanestykset import (
    lue_aanestykset,
    lue_tiiviit,
    lue_vaalikausi,
    tarkista,
    tiivista,
    tuo_vuosi,
    vaalikaudella_aanestaneet,
)
from tuonti.eduskunta_api import VientiVirhe

RIVIT = [("1", "a", "Jaa"), ("2", "a", "Jaa"), ("3", "a", "Ei"), ("4", "b", "Tyhjää"),
         ("5", None, "Poissa")]


def test_tiivis_muoto_sailyttaa_aanet_sellaisinaan():
    tiivis = tiivista(aanestystietue("2026-3-2", RIVIT))
    assert tiivis["tunnus"] == "2026-3-2"
    assert tiivis["pvm"] == "2026-03-01"
    assert tiivis["asia"] == "HE 1/2026 vp"
    assert tiivis["aanet"] == [["1", "a", "jaa"], ["2", "a", "jaa"], ["3", "a", "ei"],
                               ["4", "b", "tyhjaa"], ["5", None, "poissa"]]
    assert tiivis["tulos"] == {"jaa": 2, "ei": 1, "tyhjia": 1, "poissa": 1}
    assert tiivis["lahde"].endswith("/taysistunnot/aanestykset/2026-3-2")


def test_tiivis_muoto_ei_sisalla_nimia():
    tiivis = tiivista(aanestystietue("2026-3-2", RIVIT))
    assert "Sukunimi" not in json.dumps(tiivis, ensure_ascii=False)


def test_tuntematon_kayttaytyminen_hylataan():
    with pytest.raises(ValueError):
        tiivista(aanestystietue("2026-3-2", [("1", "a", "Ehkä")]))


def test_tarkistus_huomaa_ristiriidan_lahteen_tuloksen_kanssa():
    tietue = aanestystietue("2026-3-2", RIVIT)
    assert tarkista(tiivista(tietue)) == []
    tietue["aanestystulos"]["jaa"] = 99
    assert any("jaa" in huomio for huomio in tarkista(tiivista(tietue)))


def test_vuoden_tuonti_kirjoittaa_aineiston_ja_tiedot(tmp_path):
    aanestykset = [
        aanestystietue("2026-2-1", RIVIT),
        aanestystietue("2026-1-10", RIVIT),
        aanestystietue("2026-1-2", RIVIT, aanestysmitatoity=True),
        aanestystietue("2025-1-1", RIVIT),
    ]
    with vale_api(ValeRajapinta(aanestykset=aanestykset)) as api:
        tiedot = tuo_vuosi(api, 2026, tmp_path)
    assert tiedot["aanestyksia"] == 3 and tiedot["odotettu"] == 3
    assert tiedot["mitatoityja"] == 1
    assert tiedot["ryhma_puuttuu_riveja"] == 3
    assert tiedot["huomiot"] == []
    assert len(tiedot["raakaviennin_sha256"]) == 64
    tunnukset = [t["tunnus"] for t in lue_tiiviit(2026, tmp_path)]
    assert tunnukset == ["2026-1-2", "2026-1-10", "2026-2-1"]
    assert json.loads((tmp_path / "2026.json").read_text(encoding="utf-8"))["vuosi"] == 2026


def test_vajaa_vienti_keskeyttaa_tuonnin(tmp_path):
    rajapinta = ValeRajapinta(aanestykset=[aanestystietue("2026-1-1", RIVIT)], laskuri_ero=1)
    with vale_api(rajapinta) as api:
        with pytest.raises(VientiVirhe):
            tuo_vuosi(api, 2026, tmp_path)
    assert not (tmp_path / "2026.ndjson.gz").exists()


def test_tuonti_on_toistettava(tmp_path):
    aanestykset = [aanestystietue("2026-1-1", RIVIT), aanestystietue("2026-1-2", RIVIT)]
    with vale_api(ValeRajapinta(aanestykset=aanestykset)) as api:
        tuo_vuosi(api, 2026, tmp_path)
        ensimmainen = (tmp_path / "2026.ndjson.gz").read_bytes()
        tuo_vuosi(api, 2026, tmp_path)
    assert (tmp_path / "2026.ndjson.gz").read_bytes() == ensimmainen


def test_tuodut_aanestykset_kelpaavat_ryhmalinjalaskentaan(tmp_path):
    aanestykset = [
        aanestystietue("2026-1-1", RIVIT),
        aanestystietue("2026-1-2", RIVIT, aanestysmitatoity=True),
    ]
    with vale_api(ValeRajapinta(aanestykset=aanestykset)) as api:
        tuo_vuosi(api, 2026, tmp_path)
    luetut = list(lue_aanestykset([2026], tmp_path))
    assert [a.tunnus for a in luetut] == ["2026-1-1"]
    tulos = laske_poikkeamat(luetut)
    assert tulos["3"].poikkeamat == ["2026-1-1"]
    assert tulos["4"].tyhjaa == 1 and tulos["4"].vertailtavia == 0
    assert len(list(lue_aanestykset([2026], tmp_path, mitatoidyt=True))) == 2


def test_vaalikausi_rajataan_alkupaivalla_ja_puuttuvat_vuodet_ohitetaan(tmp_path):
    aanestykset = [
        aanestystietue("2023-1-1", [("10", "a", "Jaa"), ("11", "a", "Jaa")],
                       istuntopvm="2023-02-01+02:00"),
        aanestystietue("2023-40-1", [("1", "a", "Jaa"), ("2", "a", "Ei"), ("3", "a", "Jaa")],
                       istuntopvm="2023-04-20+03:00"),
    ]
    with vale_api(ValeRajapinta(aanestykset=aanestykset)) as api:
        tuo_vuosi(api, 2023, tmp_path)
    assert [a.tunnus for a in lue_vaalikausi(tmp_path)] == ["2023-40-1"]
    assert vaalikaudella_aanestaneet(tmp_path) == ["1", "2", "3"]
