"""Puolueen vaihtumisen laskenta ehdokkuuksista (päätösloki P38).

Henkilö on vaihtanut puoluetta, jos hän on ollut kahdessa peräkkäisessä tuodussa
vaalissa ehdolla eri puolueen listalla. Kaksi ehdokkuutta ovat samalla listalla, jos

- listan lyhenne on sama, tai
- ehdokasrekisterin pysyvä puoluetunniste on sama, tai
- listat on kirjattu samaksi liikkeeksi tiedostossa ``laskenta/listat.yaml``.

Yhteislistan ehdokkuus (``yhteislistat`` samassa tiedostossa) jätetään laskennasta pois,
koska siitä ei voi päätellä ehdokkaan puoluetta. Jos henkilön kaikki ehdokkuudet ovat
yhteislistoilta, tulos on "ei laskettavissa".

Laskenta kattaa vain tuodut vaalit. Vaalien välillä tapahtunut ja ennen seuraavia
vaaleja peruttu siirtymä ei näy ehdokkuuksista.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from tyokalut.validoi import lataa_yaml

LISTAT = Path(__file__).resolve().parent / "listat.yaml"


@dataclass(frozen=True)
class Listat:
    liikkeet: dict[str, str] = field(default_factory=dict)  # lyhenne -> liikkeen nimi
    yhteislistat: frozenset[str] = frozenset()


def lataa_listat(polku: Path = LISTAT) -> Listat:
    tiedot = lataa_yaml(polku) or {}
    liikkeet = {
        lyhenne: ryhma["nimi"]
        for ryhma in tiedot.get("sama_liike") or []
        for lyhenne in ryhma["listat"]
    }
    yhteis = frozenset(
        lyhenne for ryhma in tiedot.get("yhteislistat") or [] for lyhenne in ryhma["listat"]
    )
    return Listat(liikkeet, yhteis)


@dataclass(frozen=True)
class Vaihto:
    vuodesta: int
    listalta: str
    vuoteen: int
    listalle: str


@dataclass
class Puoluehistoria:
    vaihdot: list[Vaihto]
    laskettavissa: bool
    yhteislistoja: int

    @property
    def vaihtanut(self) -> bool | None:
        """True tai False, tai None, jos tietoa ei voi laskea."""
        return bool(self.vaihdot) if self.laskettavissa else None


def _sama_lista(a: dict, b: dict, listat: Listat) -> bool:
    if a["puolue"] == b["puolue"]:
        return True
    tunnisteet = (a.get("puoluetunniste"), b.get("puoluetunniste"))
    if tunnisteet[0] and tunnisteet[0] == tunnisteet[1]:
        return True
    liike_a = listat.liikkeet.get(a["puolue"])
    return liike_a is not None and liike_a == listat.liikkeet.get(b["puolue"])


def puoluehistoria(
    ehdokkuudet: list[dict], listat: Listat, vaali: str = "eduskuntavaalit"
) -> Puoluehistoria:
    """Laskee vaihdot yhden henkilön ehdokkuuksista (``ehdokkuus``-väitteiden arvot)."""
    omat = sorted((e for e in ehdokkuudet if e["vaali"] == vaali), key=lambda e: e["vuosi"])
    puolueilta = [e for e in omat if e["puolue"] not in listat.yhteislistat]
    vaihdot = [
        Vaihto(edellinen["vuosi"], edellinen["puolue"], seuraava["vuosi"], seuraava["puolue"])
        for edellinen, seuraava in zip(puolueilta, puolueilta[1:], strict=False)
        if not _sama_lista(edellinen, seuraava, listat)
    ]
    return Puoluehistoria(
        vaihdot=vaihdot,
        laskettavissa=bool(puolueilta),
        yhteislistoja=len(omat) - len(puolueilta),
    )
