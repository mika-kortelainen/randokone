import io
import json
import zipfile

import yaml

from tuonti.vaalit import (
    S_ALUE,
    S_ALUETYYPPI,
    S_AMMATTI,
    S_ETUNIMI,
    S_IKA,
    S_KOTIKUNTA,
    S_NUMERO,
    S_PUOLUE,
    S_PUOLUETUNNISTE,
    S_SUKUNIMI,
    S_VAALIPIIRINRO,
    S_VALINTATIETO,
    Vaali,
    lue_ehdokkaat,
    lue_valintatiedot,
    tuo,
    yhdista,
)
from tyokalut.validoi import lataa_yaml, validoi_hakemisto

VAALI = Vaali("eduskuntavaalit-2023", "eduskuntavaalit", 2023, "2023-04-02",
              "EKV-2023/fi/ehd_maa.csv", "EKV-2023/ekv-2023_ehd_maa.csv.zip",
              "Keksityt eduskuntavaalit 2023")

# Kaikki ehdokkaat ovat keksittyjä: (piiri, numero, etunimi, sukunimi, ikä, puolue, valintatieto)
EHDOKKAAT = [
    ("01", 2, "Erkki", "Esimerkki", 52, "ESIM", "1"),
    ("01", 3, "Äänekäs", "Öhman", 40, "TOIN", "3"),
    ("02", 4, "Matti", "Meikäläinen", 30, "ESIM", "2"),
    ("02", 5, "Matti", "Meikäläinen", 30, "TOIN", "3"),
    ("02", 6, 'Liisa "Lissu"', "Lempinimi", 45, "ESIM", "3"),
    ("03", 7, "Maija", "Entinen", 38, "ESIM", "1"),
]


def _rivi(piiri, numero, etunimi, sukunimi, ika, puolue, valinta, tyyppi="V", sarakkeita=45):
    rivi = [""] * sarakkeita
    rivi[0] = "E"
    rivi[S_VAALIPIIRINRO] = piiri
    rivi[S_ALUETYYPPI] = tyyppi
    rivi[S_PUOLUE] = f"{puolue}  "
    rivi[S_PUOLUETUNNISTE] = "23" if puolue == "ESIM" else "0451"
    rivi[S_NUMERO] = f"{numero:04d}"
    rivi[S_ALUE] = f"Vaalipiiri {piiri}          "
    rivi[S_ETUNIMI] = f"{etunimi}   "
    rivi[S_SUKUNIMI] = f"{sukunimi}   "
    rivi[S_IKA] = f"{ika:03d}"
    rivi[S_AMMATTI] = "keksitty ammatti"
    rivi[S_KOTIKUNTA] = "Esimerkkilä"
    if sarakkeita > S_VALINTATIETO:
        rivi[S_VALINTATIETO] = valinta
    return ";".join(rivi)


def ehdokastiedosto(ehdokkaat=EHDOKKAAT) -> bytes:
    return "\n".join(_rivi(*e, sarakkeita=33) for e in ehdokkaat).encode("iso-8859-1")


def tulostiedosto(polku, ehdokkaat=EHDOKKAAT):
    rivit = []
    for e in ehdokkaat:
        rivit.append(_rivi(*e, tyyppi="V"))
        rivit.append(_rivi(*e[:6], "", tyyppi="K"))  # kuntatason rivillä ei ole valintatietoa
    puskuri = io.BytesIO()
    with zipfile.ZipFile(puskuri, "w") as paketti:
        paketti.writestr("tulokset.csv", "\n".join(rivit).encode("iso-8859-1"))
    polku.write_bytes(puskuri.getvalue())
    return polku


def henkilo(tunniste, etunimi, sukunimi, syntymavuosi, kausi_alkaen=None):
    lahde = {"tyyppi": "eduskunta", "nimi": "Keksitty lähde",
             "url": "https://example.invalid/henkilo", "haettu": "2027-01-15"}
    vaitteet = [{"ominaisuus": "syntymavuosi", "arvo": syntymavuosi, "alkupera": "tuotu",
                 "lahde": dict(lahde)}]
    if kausi_alkaen:
        vaitteet.append({"ominaisuus": "edustajakausi", "arvo": {"toimielin": "eduskunta"},
                         "alkaen": kausi_alkaen, "paattyen": None, "alkupera": "tuotu",
                         "lahde": dict(lahde)})
    return {"tunniste": tunniste, "nimi": {"etunimi": etunimi, "sukunimi": sukunimi},
            "vaitteet": vaitteet}


def kirjoita_henkilot(hakemisto, henkilot):
    hakemisto.mkdir(parents=True, exist_ok=True)
    for h in henkilot:
        (hakemisto / f"{h['tunniste']}.yaml").write_text(
            yaml.safe_dump(h, allow_unicode=True, sort_keys=False), encoding="utf-8")


def _yhdista(henkilot, kasin=None):
    return yhdista(lue_ehdokkaat(ehdokastiedosto()), {h["tunniste"]: h for h in henkilot},
                   VAALI, kasin)


def test_ehdokastiedosto_jasentyy_ja_aakkoset_sailyvat():
    ehdokkaat = lue_ehdokkaat(ehdokastiedosto())
    assert len(ehdokkaat) == 6
    toinen = ehdokkaat[1]
    assert (toinen.etunimi, toinen.sukunimi, toinen.ika) == ("Äänekäs", "Öhman", 40)
    assert (toinen.puolue, toinen.numero, toinen.alue) == ("TOIN", 3, "Vaalipiiri 01")


def test_valintatieto_luetaan_vain_vaalipiiritason_riveilta(tmp_path):
    valinnat = lue_valintatiedot(tulostiedosto(tmp_path / "t.zip"))
    assert valinnat[("01", 2)] == "valittu"
    assert valinnat[("02", 4)] == "varasijalla"
    assert valinnat[("01", 3)] == "ei-valittu"
    assert len(valinnat) == 6


def test_nimi_ja_ika_yhdistavat_yksiselitteisen_henkilon():
    parit, epaselvat, _ = _yhdista([henkilo("esimerkki-erkki-1970", "Erkki", "Esimerkki", 1970)])
    assert parit["esimerkki-erkki-1970"].numero == 2 and epaselvat == []


def test_ika_hyvaksytaan_kahdella_mahdollisella_syntymavuodella():
    for vuosi, odotettu in ((1970, True), (1971, True), (1969, False), (1972, False)):
        parit, _, _ = _yhdista([henkilo("x", "Erkki", "Esimerkki", vuosi)])
        assert ("x" in parit) is odotettu


def test_sama_nimi_ilman_sopivaa_ikaa_ei_yhdisty():
    parit, epaselvat, _ = _yhdista([henkilo("x", "Erkki", "Esimerkki", 1950)])
    assert parit == {} and epaselvat == []


def test_kaksi_samannimista_ja_samanikaista_jaa_yhdistamatta():
    matti = henkilo("meikalainen-matti-1992", "Matti", "Meikäläinen", 1992)
    parit, epaselvat, _ = _yhdista([matti])
    assert parit == {} and epaselvat == ["meikalainen-matti-1992"]


def test_lempinimimuodot_tunnistetaan():
    parit, _, _ = _yhdista([henkilo("lempinimi-liisa-1977", "Liisa", "Lempinimi", 1977)])
    assert parit["lempinimi-liisa-1977"].numero == 6


def test_aiempi_nimi_yhdistaa_nimenmuutoksen():
    uusi = henkilo("uusi-maija-1984", "Maija", "Uusi", 1984)
    assert _yhdista([uusi])[0] == {}
    kasin = [{"tyyppi": "aiempi-nimi", "tunniste": "uusi-maija-1984", "etunimi": "Maija",
              "sukunimi": "Entinen"}]
    parit, _, virheet = _yhdista([uusi], kasin)
    assert parit["uusi-maija-1984"].numero == 7 and virheet == []


def test_kasin_osoitettu_ehdokas_ratkaisee_epaselvan():
    matti = henkilo("meikalainen-matti-1992", "Matti", "Meikäläinen", 1992)
    kasin = [{"tyyppi": "ehdokas", "tunniste": "meikalainen-matti-1992",
              "vaali": "eduskuntavaalit-2023", "vaalipiirinro": "02", "numero": 4}]
    parit, epaselvat, virheet = _yhdista([matti], kasin)
    assert parit["meikalainen-matti-1992"].puolue == "ESIM"
    assert epaselvat == [] and virheet == []


def test_vaarin_osoitettu_ehdokas_hylataan():
    matti = henkilo("meikalainen-matti-1992", "Matti", "Meikäläinen", 1992)
    kasin = [{"tyyppi": "ehdokas", "tunniste": "meikalainen-matti-1992",
              "vaali": "eduskuntavaalit-2023", "vaalipiirinro": "01", "numero": 2}]
    parit, _, virheet = _yhdista([matti], kasin)
    assert "meikalainen-matti-1992" not in parit
    assert any("ei täsmää" in virhe for virhe in virheet)


def test_toisen_vaalin_osoitus_ei_vaikuta():
    matti = henkilo("meikalainen-matti-1992", "Matti", "Meikäläinen", 1992)
    kasin = [{"tyyppi": "ehdokas", "tunniste": "meikalainen-matti-1992",
              "vaali": "eduskuntavaalit-2019", "vaalipiirinro": "02", "numero": 4}]
    parit, epaselvat, _ = _yhdista([matti], kasin)
    assert parit == {} and epaselvat == ["meikalainen-matti-1992"]


def test_tuonti_lisaa_ehdokkuuden_ja_sailyttaa_muut_vaitteet(tmp_path):
    henkilot = tmp_path / "henkilot"
    kirjoita_henkilot(henkilot, [
        henkilo("esimerkki-erkki-1970", "Erkki", "Esimerkki", 1970, "2023-04-05"),
        henkilo("ei-ehdolla-1960", "Eero", "Ei-Ehdolla", 1960),
    ])
    tiedot = tuo(VAALI, ehdokastiedosto(), tulostiedosto(tmp_path / "t.zip"), henkilot,
                 tmp_path / "tiedot", "2027-01-20", kasin=[])
    assert tiedot["ehdokkaita"] == 6 and tiedot["yhdistetty"] == 1
    assert tiedot["tulosjakauma"] == {"ei-valittu": 3, "valittu": 2, "varasijalla": 1}
    erkki = lataa_yaml(henkilot / "esimerkki-erkki-1970.yaml")
    ehdokkuudet = [v for v in erkki["vaitteet"] if v["ominaisuus"] == "ehdokkuus"]
    assert ehdokkuudet[0]["arvo"] == {"vaali": "eduskuntavaalit", "vuosi": 2023,
                                      "alue": "Vaalipiiri 01", "puolue": "ESIM",
                                      "puoluetunniste": "23", "numero": 2,
                                      "tulos": "valittu"}
    assert ehdokkuudet[0]["lahde"]["tyyppi"] == "virallinen-rekisteri"
    assert ehdokkuudet[0]["lahde"]["url"].endswith("EKV-2023/fi/ehd_maa.csv")
    assert len(erkki["vaitteet"]) == 3
    eero = lataa_yaml(henkilot / "ei-ehdolla-1960.yaml")
    assert all(v["ominaisuus"] != "ehdokkuus" for v in eero["vaitteet"])
    assert validoi_hakemisto(henkilot) == {}


def test_tuonnin_toisto_ei_monista_vaitteita(tmp_path):
    henkilot = tmp_path / "henkilot"
    kirjoita_henkilot(henkilot, [henkilo("esimerkki-erkki-1970", "Erkki", "Esimerkki", 1970)])
    for _ in range(2):
        tuo(VAALI, ehdokastiedosto(), tulostiedosto(tmp_path / "t.zip"), henkilot,
            tmp_path / "tiedot", "2027-01-20", kasin=[])
    erkki = lataa_yaml(henkilot / "esimerkki-erkki-1970.yaml")
    assert sum(1 for v in erkki["vaitteet"] if v["ominaisuus"] == "ehdokkuus") == 1


def test_tuonnin_tiedot_eivat_sisalla_muiden_ehdokkaiden_nimia(tmp_path):
    henkilot = tmp_path / "henkilot"
    kirjoita_henkilot(henkilot, [henkilo("esimerkki-erkki-1970", "Erkki", "Esimerkki", 1970)])
    tuo(VAALI, ehdokastiedosto(), tulostiedosto(tmp_path / "t.zip"), henkilot,
        tmp_path / "tiedot", "2027-01-20", kasin=[])
    sisalto = (tmp_path / "tiedot" / "eduskuntavaalit-2023.json").read_text(encoding="utf-8")
    for nimi in ("Öhman", "Meikäläinen", "Lempinimi", "Entinen"):
        assert nimi not in sisalto
    tiedot = json.loads(sisalto)
    assert len(tiedot["ehdokkaat_sha256"]) == 64 and len(tiedot["tulokset_sha256"]) == 64


def test_valittu_ilman_ehdokkuutta_nostetaan_esiin(tmp_path):
    henkilot = tmp_path / "henkilot"
    kirjoita_henkilot(henkilot, [
        henkilo("uusi-maija-1984", "Maija", "Uusi", 1984, "2023-04-05"),
        henkilo("varalta-ville-1980", "Ville", "Varalta", 1980, "2025-06-13"),
    ])
    tiedot = tuo(VAALI, ehdokastiedosto(), tulostiedosto(tmp_path / "t.zip"), henkilot,
                 tmp_path / "tiedot", "2027-01-20", kasin=[])
    assert tiedot["valittu_ilman_ehdokkuutta"] == ["uusi-maija-1984"]
