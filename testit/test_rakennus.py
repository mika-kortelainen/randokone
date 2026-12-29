import json

import yaml

from laskenta.puolueet import Listat
from rakennus.rakenna import Tutkintotasot, kokemus, koulutustaso, lataa_tutkintotasot, rakenna
from testit.apu import ValeRajapinta, aanestystietue, vale_api
from tuonti.eduskunta_aanestykset import tuo_vuosi

LAHDE = {"tyyppi": "eduskunta", "nimi": "Keksitty lähde", "url": "https://example.invalid/x",
         "haettu": "2027-01-15"}
LISTAT = Listat(liikkeet={}, yhteislistat=frozenset({"YHT"}))


def vaite(ominaisuus, arvo, alkaen=None, paattyen=None, ajallinen=False):
    tulos = {"ominaisuus": ominaisuus, "arvo": arvo}
    if ajallinen:
        tulos["alkaen"], tulos["paattyen"] = alkaen, paattyen
    tulos["alkupera"] = "tuotu"
    tulos["lahde"] = dict(LAHDE)
    return tulos


def ehdokkuus(vuosi, puolue, tulos, alue="Esimerkkilän vaalipiiri"):
    return vaite("ehdokkuus", {"vaali": "eduskuntavaalit", "vuosi": vuosi, "alue": alue,
                               "puolue": puolue, "numero": 7, "tulos": tulos})


def henkilo(tunniste, sukunimi, vaitteet, numero=None):
    tiedot = {"tunniste": tunniste, "nimi": {"etunimi": "Etu", "sukunimi": sukunimi}}
    if numero:
        tiedot["ulkoiset_tunnisteet"] = {"eduskunta": numero}
    tiedot["vaitteet"] = vaitteet
    return tiedot


# Kaikki henkilöt ovat keksittyjä.
ISTUVA = henkilo("istuva-etu-1970", "Istuva", [
    vaite("syntymavuosi", 1970),
    vaite("kotikunta", "Esimerkkilä"),
    vaite("eduskuntaryhma", "Esimerkkiryhmä", "2023-04-05", None, ajallinen=True),
    vaite("edustajakausi", {"toimielin": "eduskunta"}, "2023-04-05", None, ajallinen=True),
    vaite("tutkinto", {"nimi": "Filosofian maisteri", "vuosi": 1996}),
    vaite("tutkinto", {"nimi": "ylioppilas"}),
    ehdokkuus(2019, "A", "ei-valittu"),
    ehdokkuus(2023, "B", "valittu"),
], numero="1")
POISTUNUT = henkilo("poistunut-etu-1960", "Poistunut", [
    vaite("syntymavuosi", 1960),
    vaite("edustajakausi", {"toimielin": "eduskunta"}, "2023-04-05", "2024-07-16", ajallinen=True),
    vaite("tutkinto", {"nimi": "tuntematon tutkinto"}),
    ehdokkuus(2023, "A", "valittu", alue="Toisen vaalipiiri"),
], numero="2")
VARALTA = henkilo("varalta-etu-1980", "Varalta", [
    vaite("edustajakausi", {"toimielin": "eduskunta"}, "2020-01-01", "2023-04-04", ajallinen=True),
    ehdokkuus(2019, "YHT", "varasijalla"),
    ehdokkuus(2023, "YHT", "ei-valittu"),
])
EHDOLLA = henkilo("ehdolla-etu-1990", "Ehdolla", [ehdokkuus(2023, "A", "ei-valittu")])
UUSI = henkilo("uusi-etu-1995", "Uusi", [vaite("syntymavuosi", 1995)])

TASOT = {"tasot": [{"tunnus": "toinen-aste", "nimi": "Toinen aste"},
                   {"tunnus": "ylempi-korkeakouluaste", "nimi": "Ylempi korkeakouluaste"}],
         "vastaavuudet": {"filosofian maisteri": "ylempi-korkeakouluaste",
                          "ylioppilas": "toinen-aste"}}


def _ymparisto(tmp_path, henkilot):
    hakemisto = tmp_path / "henkilot"
    hakemisto.mkdir()
    for h in henkilot:
        (hakemisto / f"{h['tunniste']}.yaml").write_text(
            yaml.safe_dump(h, allow_unicode=True, sort_keys=False), encoding="utf-8")
    tasot = tmp_path / "tasot.yaml"
    tasot.write_text(yaml.safe_dump(TASOT, allow_unicode=True), encoding="utf-8")
    aanestykset = [
        aanestystietue("2023-1-1", [("1", "x", "Jaa"), ("2", "x", "Jaa"), ("3", "x", "Jaa")],
                       istuntopvm="2023-02-01+02:00"),  # ennen vaalikauden alkua
        aanestystietue("2023-50-1", [("1", "x", "Ei"), ("2", "x", "Jaa"), ("3", "x", "Jaa")],
                       istuntopvm="2023-06-20+03:00"),
        aanestystietue("2023-51-1", [("1", "x", "Jaa"), ("2", "x", "Jaa"), ("3", "x", "Poissa")],
                       istuntopvm="2023-06-21+03:00"),
    ]
    with vale_api(ValeRajapinta(aanestykset=aanestykset)) as api:
        tuo_vuosi(api, 2023, tmp_path / "aanestykset")
    return {"henkilot_hakemisto": hakemisto, "aanestykset_hakemisto": tmp_path / "aanestykset",
            "listat": LISTAT, "tutkintotasot": tasot,
            "asiat_tiedosto": tmp_path / "asiat.json",
            "kuvaukset_tiedosto": tmp_path / "lait.yaml",
            "aiheet_tiedosto": tmp_path / "aiheet.yaml",
            "tiivistelmat_tiedosto": tmp_path / "tiivistelmat.json"}


def _lue(polku):
    return json.loads(polku.read_text(encoding="utf-8"))


def test_kokemusluokat_perustuvat_vaalituloksiin():
    assert kokemus(ISTUVA) == "istuva-kansanedustaja"
    assert kokemus(POISTUNUT) == "aiemmin-valittu"
    assert kokemus(VARALTA) == "aiemmin-ehdolla"
    assert kokemus(EHDOLLA) == "aiemmin-ehdolla"
    assert kokemus(UUSI) == "ensikertalainen"


TAULUKKO = Tutkintotasot(
    tasot=["toinen-aste", "ylempi-korkeakouluaste"],
    vastaavuudet={"filosofian maisteri": "ylempi-korkeakouluaste", "ylioppilas": "toinen-aste"},
    ei_tutkintoja=frozenset({"keksitty kurssi"}),
    ylarajat={"keksitty kandidaatti": "ylempi-korkeakouluaste"},
)


def _tutkinnot(*nimet):
    return henkilo("x", "X", [vaite("tutkinto", {"nimi": nimi}) for nimi in nimet])


def test_koulutustaso_on_korkein_luokiteltu():
    assert koulutustaso(_tutkinnot("ylioppilas", "Filosofian  maisteri"), TAULUKKO) == (
        "ylempi-korkeakouluaste", False)


def test_luokittelematon_tutkinto_tekee_tasosta_epavarman():
    assert koulutustaso(_tutkinnot("ylioppilas", "tuntematon tutkinto"), TAULUKKO) == (
        "toinen-aste", True)
    assert koulutustaso(_tutkinnot("tuntematon tutkinto"), TAULUKKO) == ("ei-luokiteltu", True)


def test_ylaraja_ratkaisee_onko_taso_epavarma():
    assert koulutustaso(_tutkinnot("filosofian maisteri", "keksitty kandidaatti"), TAULUKKO) == (
        "ylempi-korkeakouluaste", False)
    assert koulutustaso(_tutkinnot("ylioppilas", "keksitty kandidaatti"), TAULUKKO) == (
        "toinen-aste", True)
    assert koulutustaso(_tutkinnot("keksitty kandidaatti"), TAULUKKO) == ("ei-luokiteltu", True)


def test_korkein_taso_ei_voi_olla_epavarma():
    assert koulutustaso(_tutkinnot("filosofian maisteri", "tuntematon tutkinto"), TAULUKKO) == (
        "ylempi-korkeakouluaste", False)


def test_kurssit_ja_arvonimet_ohitetaan():
    assert koulutustaso(_tutkinnot("ylioppilas", "Keksitty kurssi"), TAULUKKO) == (
        "toinen-aste", False)
    assert koulutustaso(_tutkinnot("keksitty kurssi"), TAULUKKO) == (None, False)


def test_ilman_tutkintoja_taso_on_tuntematon():
    assert koulutustaso(UUSI, TAULUKKO) == (None, False)


def test_varsinainen_tutkintotaulukko_on_ehja():
    taulukko = lataa_tutkintotasot()
    assert set(taulukko.vastaavuudet.values()) <= set(taulukko.tasot)
    assert not set(taulukko.vastaavuudet) & taulukko.ei_tutkintoja
    assert not set(taulukko.ylarajat) & (set(taulukko.vastaavuudet) | taulukko.ei_tutkintoja)
    assert set(taulukko.ylarajat.values()) <= set(taulukko.tasot)
    assert taulukko.vastaavuudet["ylioppilas"] == "toinen-aste"


def test_rakennus_tuottaa_vaalipiirit_ja_kortit(tmp_path):
    ymparisto = _ymparisto(tmp_path, [ISTUVA, POISTUNUT, VARALTA, EHDOLLA, UUSI])
    meta = rakenna(tmp_path / "ulos", rakennettu="2027-01-01T00:00:00Z", **ymparisto)
    assert meta["henkiloita"] == 5 and meta["istuvia"] == 1 and meta["vaalipiireja"] == 2
    assert meta["ilman_vaalipiiria"] == ["uusi-etu-1995"]
    assert meta["kattavuus"]["aanestykset"] == {"maara": 2, "alkaen": "2023-06-20",
                                                "asti": "2023-06-21"}
    assert meta["kattavuus"]["eduskuntavaalit"] == [2019, 2023]

    luettelo = _lue(tmp_path / "ulos" / "vaalipiirit.json")["vaalipiirit"]
    assert [(v["tunnus"], v["henkiloita"], v["istuvia"]) for v in luettelo] == [
        ("esimerkkilan-vaalipiiri", 3, 1), ("toisen-vaalipiiri", 1, 0)]
    piiri = _lue(tmp_path / "ulos" / "vaalipiirit" / "esimerkkilan-vaalipiiri.json")
    assert [h["sukunimi"] for h in piiri["henkilot"]] == ["Ehdolla", "Istuva", "Varalta"]
    assert (tmp_path / "ulos" / "henkilot" / "uusi-etu-1995.json").exists()


def test_tiivistelma_sisaltaa_suodatustiedot(tmp_path):
    ymparisto = _ymparisto(tmp_path, [ISTUVA, VARALTA, EHDOLLA])
    rakenna(tmp_path / "ulos", **ymparisto)
    piiri = _lue(tmp_path / "ulos" / "vaalipiirit" / "esimerkkilan-vaalipiiri.json")
    rivit = {h["tunniste"]: h for h in piiri["henkilot"]}

    istuva = rivit["istuva-etu-1970"]
    assert istuva["ika_vaalivuonna"] == 57 and istuva["lista"] == "B"
    assert istuva["eduskuntaryhma"] == "Esimerkkiryhmä" and istuva["istuva"] is True
    assert istuva["puoluetta_vaihtanut"] is True
    assert istuva["ehdokkuuksia"] == 2 and istuva["valittu_kertaa"] == 1
    assert istuva["koulutustaso"] == "ylempi-korkeakouluaste"
    assert istuva["koulutustaso_epavarma"] is False
    assert istuva["ehdokasnumero"] is None  # numero näytetään vasta vuoden 2027 ehdokkuudesta
    linja = istuva["ryhmalinja"]
    assert (linja["aanestyksia"], linja["vertailtavia"], linja["poikkeamia"]) == (2, 2, 1)
    assert linja["poikkeamaosuus"] == 0.5


def test_tuntematon_tieto_on_null_eika_oletusarvo(tmp_path):
    ymparisto = _ymparisto(tmp_path, [ISTUVA, VARALTA, EHDOLLA])
    rakenna(tmp_path / "ulos", **ymparisto)
    piiri = _lue(tmp_path / "ulos" / "vaalipiirit" / "esimerkkilan-vaalipiiri.json")
    rivit = {h["tunniste"]: h for h in piiri["henkilot"]}
    ehdolla = rivit["ehdolla-etu-1990"]
    for kentta in ("syntymavuosi", "ika_vaalivuonna", "kotikunta", "koulutustaso", "ryhmalinja",
                   "eduskuntaryhma"):
        assert ehdolla[kentta] is None
    assert ehdolla["puoluetta_vaihtanut"] is False
    varalta = rivit["varalta-etu-1980"]
    assert varalta["puoluetta_vaihtanut"] is None  # vain yhteislistoja
    assert varalta["ollut_kansanedustaja"] is True and varalta["istuva"] is False


def test_kortissa_on_vaitteet_lahteineen_ja_poikkeamien_tiedot(tmp_path):
    ymparisto = _ymparisto(tmp_path, [ISTUVA, VARALTA, EHDOLLA])
    rakenna(tmp_path / "ulos", **ymparisto)
    kortti = _lue(tmp_path / "ulos" / "henkilot" / "istuva-etu-1970.json")
    assert all(v["lahde"]["url"] for v in kortti["vaitteet"])
    assert kortti["puolueen_vaihdot"] == [
        {"vuodesta": 2019, "listalta": "A", "vuoteen": 2023, "listalle": "B"}]
    poikkeama = kortti["ryhmalinjan_poikkeamat"][0]
    assert poikkeama["tunnus"] == "2023-50-1" and poikkeama["oma_aani"] == "ei"
    assert poikkeama["ryhman_enemmisto"] == "jaa"
    assert poikkeama["lahde"].endswith("/taysistunnot/aanestykset/2023-50-1")
    assert len(kortti["ryhmalinjan_poikkeamat"]) == 1


def test_rakennus_on_toistettava(tmp_path):
    ymparisto = _ymparisto(tmp_path, [ISTUVA, POISTUNUT, VARALTA, EHDOLLA, UUSI])
    rakenna(tmp_path / "a", rakennettu="2027-01-01T00:00:00Z", **ymparisto)
    rakenna(tmp_path / "b", rakennettu="2027-01-01T00:00:00Z", **ymparisto)
    tiedostot = sorted(p.relative_to(tmp_path / "a") for p in (tmp_path / "a").rglob("*.json"))
    assert len(tiedostot) == 11
    for suhteellinen in tiedostot:
        assert (tmp_path / "a" / suhteellinen).read_bytes() == \
            (tmp_path / "b" / suhteellinen).read_bytes()


def test_rakennus_tyhjentaa_vanhan_tulosteen(tmp_path):
    ymparisto = _ymparisto(tmp_path, [ISTUVA])
    vanha = tmp_path / "ulos" / "henkilot" / "poistettu-henkilo.json"
    vanha.parent.mkdir(parents=True)
    vanha.write_text("{}", encoding="utf-8")
    rakenna(tmp_path / "ulos", **ymparisto)
    assert not vanha.exists()
