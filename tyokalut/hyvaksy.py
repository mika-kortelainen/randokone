"""Vie tarkistussivun päätökset tiedostoon ``data/kuvaukset/lait.yaml``.

Tarkistussivu (/tarkistus/) tallentaa päätökset selaimeen ja vie ne JSON-tiedostona. Tämä
työkalu merkitsee hyväksytyt kuvaukset tilaan ``hyvaksytty`` ja tulostaa palautetut
huomautuksineen. Päätös ohitetaan, jos kuvaus tai aiheet ovat muuttuneet sen jälkeen, kun
tarkistaja näki ne.

Ajo: ``python -m tyokalut.hyvaksy paatokset.json --hyvaksyja <GitHub-tunnus>``
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from rakennus.lait import AIHEET, ASIAT, KUVAUKSET, lataa_aiheet, lataa_asiat, tarkista_kuvaukset
from tyokalut.validoi import lataa_yaml

MUOTO = 1
KENTAT = ("asia", "kuvaus", "tila", "hyvaksyja", "hyvaksytty", "aiheet", "lahde", "huomio")


def _lainaa(teksti: str) -> str:
    return '"' + teksti.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _arvo(kentta: str, arvo) -> str:
    if kentta == "aiheet":
        return "[" + ", ".join(arvo) + "]"
    if kentta in ("kuvaus", "huomio"):
        return _lainaa(arvo)
    return str(arvo)


def muotoile(rivit: list[dict], alku: str) -> str:
    """Tiedoston sisältö: alkukommentti ja tietueet kiinteässä kenttäjärjestyksessä."""
    lohkot = []
    for rivi in rivit:
        tuntemattomat = set(rivi) - set(KENTAT)
        if tuntemattomat:
            raise ValueError(f"{rivi.get('asia')}: tuntematon kenttä {sorted(tuntemattomat)}")
        kentat = [(k, rivi[k]) for k in KENTAT if rivi.get(k) is not None]
        lohkot.append(
            "\n".join(
                f"{'- ' if i == 0 else '  '}{k}: {_arvo(k, v)}" for i, (k, v) in enumerate(kentat)
            )
        )
    return alku.rstrip("\n") + "\n\n" + "\n\n".join(lohkot) + "\n"


def alkukommentti(teksti: str) -> str:
    rivit = []
    for rivi in teksti.splitlines():
        if not rivi.startswith("#"):
            break
        rivit.append(rivi)
    return "\n".join(rivit)


def sovella(
    rivit: list[dict], paatokset: list[dict], hyvaksyja: str, paiva: str
) -> tuple[list[str], list[tuple[str, str]], list[tuple[str, str]]]:
    """Muuttaa rivejä paikallaan. Palauttaa (hyväksytyt, palautetut, ohitetut syineen)."""
    asioittain = {rivi["asia"]: rivi for rivi in rivit}
    hyvaksytyt: list[str] = []
    palautetut: list[tuple[str, str]] = []
    ohitetut: list[tuple[str, str]] = []
    for paatos in paatokset:
        asia = paatos.get("asia")
        rivi = asioittain.get(asia)
        if rivi is None:
            ohitetut.append((str(asia), "asiaa ei ole tiedostossa"))
            continue
        nahty = paatos.get("nahty") or {}
        if nahty.get("kuvaus") != rivi["kuvaus"] or nahty.get("aiheet") != rivi.get("aiheet"):
            ohitetut.append((asia, "kuvaus tai aiheet ovat muuttuneet tarkistuksen jälkeen"))
            continue
        if paatos.get("paatos") == "palauta":
            palautetut.append((asia, str(paatos.get("huomautus") or "").strip()))
            continue
        if paatos.get("paatos") != "hyvaksy":
            ohitetut.append((asia, "tuntematon päätös"))
            continue
        rivi["kuvaus"] = str(paatos.get("kuvaus") or "").strip()
        rivi["aiheet"] = list(paatos.get("aiheet") or [])
        rivi["tila"] = "hyvaksytty"
        rivi["hyvaksyja"] = hyvaksyja
        rivi["hyvaksytty"] = paiva
        rivi.pop("huomio", None)
        hyvaksytyt.append(asia)
    return hyvaksytyt, palautetut, ohitetut


def main(argumentit: list[str] | None = None) -> int:
    jasennin = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    jasennin.add_argument("paatokset", type=Path, help="tarkistussivulta viety JSON-tiedosto")
    jasennin.add_argument("--hyvaksyja", required=True, help="tarkistajan GitHub-tunnus")
    jasennin.add_argument("--paiva", default=date.today().isoformat())
    jasennin.add_argument("--kuvaukset", type=Path, default=KUVAUKSET)
    valinnat = jasennin.parse_args(argumentit)

    vienti = json.loads(valinnat.paatokset.read_text(encoding="utf-8"))
    if vienti.get("muoto") != MUOTO:
        print(f"Tuntematon tiedostomuoto: {vienti.get('muoto')}")
        return 1
    teksti = valinnat.kuvaukset.read_text(encoding="utf-8")
    rivit = lataa_yaml(valinnat.kuvaukset)
    hyvaksytyt, palautetut, ohitetut = sovella(
        rivit, vienti.get("paatokset") or [], valinnat.hyvaksyja, valinnat.paiva
    )
    virheet = tarkista_kuvaukset(
        rivit, lataa_asiat(ASIAT), {a["tunnus"] for a in lataa_aiheet(AIHEET)}
    )
    if virheet:
        print("Päätöksiä ei viety, koska tulos ei läpäise tarkistusta:")
        for virhe in virheet:
            print(f"  {virhe}")
        return 1
    valinnat.kuvaukset.write_text(muotoile(rivit, alkukommentti(teksti)), encoding="utf-8")
    print(f"Hyväksytty {len(hyvaksytyt)}, palautettu {len(palautetut)}, ohitettu {len(ohitetut)}.")
    for asia, huomautus in palautetut:
        print(f"  palautettu: {asia}: {huomautus}")
    for asia, syy in ohitetut:
        print(f"  ohitettu: {asia}: {syy}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
