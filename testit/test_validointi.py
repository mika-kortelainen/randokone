from pathlib import Path

from tyokalut.validoi import (
    lataa_sanasto,
    lataa_skeema,
    lataa_yaml,
    validoi_hakemisto,
    validoi_henkilo,
)

FIXTURET = Path(__file__).parent / "fixtures"


def _validoi(polku: Path) -> list[str]:
    return validoi_henkilo(lataa_yaml(polku), polku.stem, lataa_skeema(), lataa_sanasto())


def test_kelvollinen_tiedosto_lapaisee():
    assert validoi_hakemisto(FIXTURET / "kelvolliset") == {}


def test_paivamaarat_pysyvat_merkkijonoina():
    tiedot = lataa_yaml(FIXTURET / "kelvolliset" / "esimerkki-erkki-1970.yaml")
    assert tiedot["vaitteet"][0]["lahde"]["haettu"] == "2027-01-15"


def test_vaite_ilman_lahdetta_hylataan():
    virheet = _validoi(FIXTURET / "virheelliset" / "lahteeton-liisa-1980.yaml")
    assert any("lahde" in virhe for virhe in virheet)


def test_sanaston_ulkopuolinen_ominaisuus_hylataan():
    virheet = _validoi(FIXTURET / "virheelliset" / "sanaston-ulkopuolinen-1975.yaml")
    assert any("'mielipide' ei kuulu sanastoon" in virhe for virhe in virheet)


def test_kielletty_tulosarvo_hylataan():
    virheet = _validoi(FIXTURET / "virheelliset" / "sanaston-ulkopuolinen-1975.yaml")
    assert any("'melkein' ei ole sallittu" in virhe for virhe in virheet)


def test_oma_ilmoitus_vaatii_oikean_lahdetyypin():
    virheet = _validoi(FIXTURET / "virheelliset" / "sanaston-ulkopuolinen-1975.yaml")
    assert any("kuuluvat aina yhteen" in virhe for virhe in virheet)


def test_tunniste_vastaa_tiedoston_nimea():
    polku = FIXTURET / "kelvolliset" / "esimerkki-erkki-1970.yaml"
    virheet = validoi_henkilo(lataa_yaml(polku), "vaara-nimi", lataa_skeema(), lataa_sanasto())
    assert any("ei vastaa tiedoston nimeä" in virhe for virhe in virheet)


def test_alkaen_ei_saa_olla_paattyen_jalkeen():
    tiedot = lataa_yaml(FIXTURET / "kelvolliset" / "esimerkki-erkki-1970.yaml")
    tiedot["vaitteet"][1]["paattyen"] = "2018-01-01"
    virheet = validoi_henkilo(tiedot, "esimerkki-erkki-1970", lataa_skeema(), lataa_sanasto())
    assert any("jälkeen" in virhe for virhe in virheet)


def test_varsinainen_aineisto_on_kelvollinen():
    assert validoi_hakemisto() == {}
