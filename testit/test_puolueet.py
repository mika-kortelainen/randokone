from laskenta.puolueet import Listat, Vaihto, lataa_listat, puoluehistoria

LISTAT = Listat(liikkeet={"VANHA": "Keksitty liike", "UUSI": "Keksitty liike"},
                yhteislistat=frozenset({"YHT1", "YHT2"}))


def ehdokkuus(vuosi, puolue, tunniste=None, vaali="eduskuntavaalit"):
    arvo = {"vaali": vaali, "vuosi": vuosi, "alue": "Vaalipiiri", "puolue": puolue,
            "tulos": "ei-valittu"}
    if tunniste:
        arvo["puoluetunniste"] = tunniste
    return arvo


def test_sama_lista_kaikissa_vaaleissa_ei_ole_vaihto():
    historia = puoluehistoria([ehdokkuus(2015, "A"), ehdokkuus(2019, "A"), ehdokkuus(2023, "A")],
                              LISTAT)
    assert historia.vaihdot == [] and historia.vaihtanut is False


def test_eri_lista_on_vaihto_ja_jarjestys_on_ajallinen():
    historia = puoluehistoria([ehdokkuus(2023, "B"), ehdokkuus(2015, "A"), ehdokkuus(2019, "A")],
                              LISTAT)
    assert historia.vaihdot == [Vaihto(2019, "A", 2023, "B")]
    assert historia.vaihtanut is True


def test_sama_pysyva_puoluetunniste_ei_ole_vaihto_vaikka_lyhenne_muuttuu():
    historia = puoluehistoria([ehdokkuus(2019, "VAN", "23"), ehdokkuus(2023, "UUS", "23")], LISTAT)
    assert historia.vaihtanut is False


def test_samaksi_liikkeeksi_kirjatut_listat_eivat_ole_vaihto():
    historia = puoluehistoria([ehdokkuus(2019, "VANHA", "0221"), ehdokkuus(2023, "UUSI", "40")],
                              LISTAT)
    assert historia.vaihtanut is False


def test_siirtyma_liikkeeseen_on_silti_vaihto():
    historia = puoluehistoria(
        [ehdokkuus(2015, "A"), ehdokkuus(2019, "VANHA"), ehdokkuus(2023, "UUSI")], LISTAT)
    assert historia.vaihdot == [Vaihto(2015, "A", 2019, "VANHA")]


def test_yhteislistat_jaavat_laskennasta_pois():
    historia = puoluehistoria([ehdokkuus(2015, "YHT1"), ehdokkuus(2019, "YHT2")], LISTAT)
    assert historia.laskettavissa is False
    assert historia.vaihtanut is None
    assert historia.yhteislistoja == 2


def test_yhteislista_puolueiden_valissa_ohitetaan():
    historia = puoluehistoria(
        [ehdokkuus(2015, "A"), ehdokkuus(2019, "YHT1"), ehdokkuus(2023, "A")], LISTAT)
    assert historia.vaihtanut is False and historia.yhteislistoja == 1


def test_yksi_ehdokkuus_ei_ole_vaihto():
    assert puoluehistoria([ehdokkuus(2023, "A")], LISTAT).vaihtanut is False


def test_ilman_ehdokkuuksia_ei_laskettavissa():
    assert puoluehistoria([], LISTAT).vaihtanut is None


def test_muiden_vaalien_ehdokkuudet_eivat_sekoitu():
    historia = puoluehistoria(
        [ehdokkuus(2019, "A"), ehdokkuus(2021, "B", vaali="kuntavaalit"), ehdokkuus(2023, "A")],
        LISTAT)
    assert historia.vaihtanut is False


def test_varsinainen_listatiedosto_latautuu():
    listat = lataa_listat()
    assert listat.liikkeet["Nyt"] == listat.liikkeet["LIIK"]
    assert {"ÅS", "FÅ"} <= listat.yhteislistat
