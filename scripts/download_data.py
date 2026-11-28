"""Rafraîchit data/communes_mel.csv depuis l'API Découpage administratif (Licence Ouverte)."""
import json
import urllib.request
from pathlib import Path

import pandas as pd

URL = "https://geo.api.gouv.fr/epcis/200093201/communes?fields=nom,code,centre,population"
TARGET = Path(__file__).resolve().parents[1] / "data" / "communes_mel.csv"


def main() -> None:
    with urllib.request.urlopen(URL, timeout=60) as response:
        communes = json.load(response)
    frame = pd.DataFrame(
        {
            "code": c["code"],
            "nom": c["nom"],
            "lat": c["centre"]["coordinates"][1],
            "lon": c["centre"]["coordinates"][0],
            "population": c["population"],
        }
        for c in communes
    ).sort_values("code")
    frame.to_csv(TARGET, index=False)
    print(f"{len(frame)} communes -> {TARGET}")


if __name__ == "__main__":
    main()
