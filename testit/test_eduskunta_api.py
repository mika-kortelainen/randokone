import httpx
import pytest

from testit.apu import ValeRajapinta, aanestystietue, vale_api
from tuonti.eduskunta_api import VientiVirhe, tasmalleen

JARJESTYS = [{"property": "aanestysalkuaika", "ascending": True}]
AANESTYKSET = [
    aanestystietue("2026-1-1", [("1", "a", "Jaa"), ("2", "a", "Ei")]),
    aanestystietue("2026-1-2", [("1", "a", "Jaa"), ("2", "a", "Jaa")]),
    aanestystietue("2025-9-1", [("1", "a", "Poissa"), ("2", "a", "Jaa")]),
]


def test_laske_palauttaa_hakuehdon_mukaisen_maaran():
    with vale_api(ValeRajapinta(aanestykset=AANESTYKSET)) as api:
        assert api.laske("aanestys", tasmalleen("istuntovpvuosi", "2026")) == 2
        assert api.laske("aanestys") == 3


def test_vienti_odottaa_tyon_valmistumista_ja_lukee_rivit():
    rajapinta = ValeRajapinta(aanestykset=AANESTYKSET, tilat=("PENDING", "RUNNING", "COMPLETED"))
    with vale_api(rajapinta) as api:
        vienti = api.vie("aanestys", tasmalleen("istuntovpvuosi", "2026"), jarjestys=JARJESTYS)
    assert set(vienti.rivit) == {"2026-1-1", "2026-1-2"}
    assert vienti.taydellinen
    tilakyselyt = [p for p in rajapinta.pyynnot if "/status/" in p[1]]
    assert len(tilakyselyt) == 3


def test_vajaa_vienti_ei_ole_taydellinen():
    with vale_api(ValeRajapinta(aanestykset=AANESTYKSET, laskuri_ero=1)) as api:
        vienti = api.vie("aanestys", tasmalleen("istuntovpvuosi", "2026"), jarjestys=JARJESTYS)
    assert not vienti.taydellinen
    assert vienti.odotettu == 3 and len(vienti.rivit) == 2


def test_epaonnistunut_tyo_nostaa_virheen():
    with vale_api(ValeRajapinta(aanestykset=AANESTYKSET, tilat=("FAILED",))) as api:
        with pytest.raises(VientiVirhe):
            api.vie("aanestys", None, jarjestys=JARJESTYS)


def test_puuttuva_kohde_palauttaa_none():
    with vale_api(ValeRajapinta(aanestykset=AANESTYKSET)) as api:
        assert api.aanestys("2026-99-99") is None
        assert api.aanestys("2026-1-1")["id"] == "2026-1-1"


def test_ohimeneva_virhe_yritetaan_uudelleen():
    rajapinta = ValeRajapinta(aanestykset=AANESTYKSET, virheita_ensin=2)
    with vale_api(rajapinta) as api:
        assert api.laske("aanestys") == 3
    assert len(rajapinta.pyynnot) == 3


def test_pysyva_virhe_nousee_lopulta():
    rajapinta = ValeRajapinta(aanestykset=AANESTYKSET, virheita_ensin=10)
    with vale_api(rajapinta) as api:
        with pytest.raises(httpx.HTTPStatusError):
            api.laske("aanestys")
