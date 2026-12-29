from testit.apu import ValeRajapinta, edustajatietue, vale_api
from tuonti.eduskunta_edustajat import istumajaksot, nykyiset, slug, tunniste, tuo, vaitteet
from tyokalut.validoi import lataa_yaml, validoi_hakemisto


def _ominaisuudet(lista: list[dict], ominaisuus: str) -> list[dict]:
    return [v for v in lista if v["ominaisuus"] == ominaisuus]


def test_slug_kasittelee_aakkoset_ja_valimerkit():
    assert slug("Äijälä-Öhman") == "aijala-ohman"
    assert slug("von Sydow") == "von-sydow"
    assert slug("Ågren") == "agren"


def test_tunniste_muodostuu_nimesta_ja_syntymavuodesta():
    assert tunniste(edustajatietue()) == "esimerkki-erkki-1970"


def test_vaitteet_kattavat_sanaston_mukaiset_tiedot():
    lista = vaitteet(edustajatietue(), "2027-01-15")
    assert _ominaisuudet(lista, "syntymavuosi")[0]["arvo"] == 1970
    assert _ominaisuudet(lista, "kotikunta")[0]["arvo"] == "Esimerkkilä"
    assert _ominaisuudet(lista, "ammattinimike")[0]["arvo"] == "opettaja"
    ryhmat = _ominaisuudet(lista, "eduskuntaryhma")
    assert [(r["arvo"], r["alkaen"], r["paattyen"]) for r in ryhmat] == [
        ("Esimerkkiryhmä", "2019-04-17", "2023-04-04"),
        ("Toinen ryhmä", "2023-04-05", None),
    ]
    assert _ominaisuudet(lista, "tutkinto")[0]["arvo"] == {
        "nimi": "filosofian maisteri", "oppilaitos": "Esimerkkilän yliopisto", "vuosi": 1996}
    assert _ominaisuudet(lista, "tyohistoria")[0]["arvo"] == {
        "tyopaikka": "Esimerkkilän koulu, opettaja", "ajanjakso": "1997-2019"}
    tehtavat = [v["arvo"]["toimielin"] for v in _ominaisuudet(lista, "luottamustehtava")]
    assert tehtavat == ["Sivistysvaliokunta", "Keksitty valtuuskunta"]


def test_jokaisella_vaitteella_on_lahde_ja_alkupera():
    for vaite in vaitteet(edustajatietue(), "2027-01-15"):
        assert vaite["alkupera"] == "tuotu"
        assert vaite["lahde"]["tyyppi"] == "eduskunta"
        assert vaite["lahde"]["url"].endswith("/kansanedustajat/99999")
        assert vaite["lahde"]["haettu"] == "2027-01-15"


def test_yhteystietoja_ja_sidonnaisuuksia_ei_tuoda(tmp_path):
    with vale_api(ValeRajapinta(edustajat=[edustajatietue()])) as api:
        assert tuo(api, ["99999"], tmp_path, "2027-01-15") == {}
    sisalto = (tmp_path / "esimerkki-erkki-1970.yaml").read_text(encoding="utf-8")
    for kielletty in ("example.invalid", "000 0000000", "Toinenkunta", "Keksitty Oy", "Mies"):
        assert kielletty not in sisalto


def test_tuotu_tiedosto_lapaisee_validoinnin(tmp_path):
    with vale_api(ValeRajapinta(edustajat=[edustajatietue()])) as api:
        tuo(api, ["99999"], tmp_path, "2027-01-15")
    tiedot = lataa_yaml(tmp_path / "esimerkki-erkki-1970.yaml")
    assert tiedot["ulkoiset_tunnisteet"] == {"eduskunta": "99999"}
    assert tiedot["nimi"] == {"etunimi": "Erkki", "sukunimi": "Esimerkki"}


def test_uusi_tuonti_korvaa_omat_vaitteet_ja_sailyttaa_muut(tmp_path):
    with vale_api(ValeRajapinta(edustajat=[edustajatietue()])) as api:
        tuo(api, ["99999"], tmp_path, "2027-01-15")
    polku = tmp_path / "esimerkki-erkki-1970.yaml"
    kuratoitu = (
        "\n- ominaisuus: puolue\n  arvo: ESIM\n  alkaen: '2019-04-14'\n  paattyen: null\n"
        "  alkupera: kuratoitu\n  lahde:\n    tyyppi: virallinen-rekisteri\n"
        "    nimi: Keksitty rekisteri\n    url: https://example.invalid/rekisteri\n"
        "    haettu: '2027-01-20'\n"
    )
    polku.write_text(polku.read_text(encoding="utf-8") + kuratoitu, encoding="utf-8")

    muuttunut = edustajatietue(kotikunta="Uusikunta")
    with vale_api(ValeRajapinta(edustajat=[muuttunut])) as api:
        assert tuo(api, ["99999"], tmp_path, "2027-02-01") == {}
    lista = lataa_yaml(polku)["vaitteet"]
    assert [v["arvo"] for v in _ominaisuudet(lista, "kotikunta")] == ["Uusikunta"]
    assert len(_ominaisuudet(lista, "syntymavuosi")) == 1
    puolue = _ominaisuudet(lista, "puolue")
    assert len(puolue) == 1 and puolue[0]["alkupera"] == "kuratoitu"


def test_sama_nimi_ja_syntymavuosi_eri_henkilo_saa_oman_tiedoston(tmp_path):
    toinen = edustajatietue("88888")
    with vale_api(ValeRajapinta(edustajat=[edustajatietue(), toinen])) as api:
        assert tuo(api, ["99999", "88888"], tmp_path, "2027-01-15") == {}
    assert sorted(p.name for p in tmp_path.glob("*.yaml")) == [
        "esimerkki-erkki-1970-88888.yaml", "esimerkki-erkki-1970.yaml"]
    assert validoi_hakemisto(tmp_path) == {}


def test_tuntematon_henkilonumero_raportoidaan(tmp_path):
    with vale_api(ValeRajapinta(edustajat=[edustajatietue()])) as api:
        virheet = tuo(api, ["12345"], tmp_path, "2027-01-15")
    assert "12345" in virheet and not list(tmp_path.glob("*.yaml"))


def test_nykyiset_poimii_vain_aktiiviset():
    entinen = edustajatietue("77777", edustajantoimenTila="Entinen")
    with vale_api(ValeRajapinta(edustajat=[edustajatietue(), entinen])) as api:
        assert nykyiset(api) == ["99999"]


def _toimi(alku, loppu=None):
    return {"alkupvm": alku, "loppupvm": loppu}


def test_keskeytykseton_kausi_sailyy():
    assert istumajaksot([_toimi("2019-04-17")], []) == [("2019-04-17", None)]


def test_jatkuva_keskeytys_paattaa_avoimen_kauden():
    jaksot = istumajaksot([_toimi("2015-04-22")], [_toimi("2024-07-16")])
    assert jaksot == [("2015-04-22", "2024-07-16")]


def test_paattynyt_keskeytys_jakaa_kauden_kahtia():
    jaksot = istumajaksot([_toimi("2019-04-17")], [_toimi("2019-04-23", "2019-07-02")])
    assert jaksot == [("2019-04-17", "2019-04-23"), ("2019-07-02", None)]


def test_useat_kaudet_ja_keskeytykset():
    toimet = [_toimi("2007-03-21", "2015-04-21"), _toimi("2019-04-17")]
    keskeytykset = [_toimi("2014-07-01", "2015-04-21"), _toimi("2019-04-23", "2019-07-02"),
                    _toimi("2024-07-16")]
    assert istumajaksot(toimet, keskeytykset) == [
        ("2007-03-21", "2014-07-01"),
        ("2019-04-17", "2019-04-23"),
        ("2019-07-02", "2024-07-16"),
    ]


def test_keskeytynyt_edustaja_ei_saa_avointa_kautta():
    keskeytynyt = edustajatietue(edustajatoimiKeskeytynyt=[_toimi("2024-07-16")])
    kaudet = _ominaisuudet(vaitteet(keskeytynyt, "2027-01-15"), "edustajakausi")
    assert [(k["alkaen"], k["paattyen"]) for k in kaudet] == [("2019-04-17", "2024-07-16")]


def test_keskeytys_tuodaan_syineen_ilman_tilalle_tulleen_nimea():
    keskeytys = {"alkupvm": "2024-07-16", "loppupvm": None,
                 "selite": {"fi": "Europarlamentin jäsenyys", "sv": "x", "en": "y"},
                 "tilallaHenkilo": {"fi": "Keksitty Sijainen /esim"}}
    lista = vaitteet(edustajatietue(edustajatoimiKeskeytynyt=[keskeytys]), "2027-01-15")
    keskeytykset = _ominaisuudet(lista, "edustajantoimen_keskeytys")
    assert len(keskeytykset) == 1
    assert keskeytykset[0]["arvo"] == {"toimielin": "eduskunta", "syy": "Europarlamentin jäsenyys"}
    assert (keskeytykset[0]["alkaen"], keskeytykset[0]["paattyen"]) == ("2024-07-16", None)
    assert "Sijainen" not in str(lista)


def test_keskeytys_ilman_syyta_tuodaan_ilman_syykenttaa(tmp_path):
    keskeytys = {"alkupvm": "2020-01-01", "loppupvm": "2020-06-01", "selite": None}
    with vale_api(ValeRajapinta(edustajat=[edustajatietue(edustajatoimiKeskeytynyt=[keskeytys])])) \
            as api:
        assert tuo(api, ["99999"], tmp_path, "2027-01-15") == {}
    lista = lataa_yaml(tmp_path / "esimerkki-erkki-1970.yaml")["vaitteet"]
    arvo = _ominaisuudet(lista, "edustajantoimen_keskeytys")[0]["arvo"]
    assert arvo == {"toimielin": "eduskunta"}
