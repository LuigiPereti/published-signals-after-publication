"""Scarica i quattro file di Open Source Asset Pricing usati dalla prova (vedi PROTOCOLLO.md).

    python -I scarica.py

Non apre i file: ne stampa solo dimensione e impronta SHA-256. I dati restano nella cartella dati/ e non vengono ripubblicati.
"""
from __future__ import annotations

import hashlib
import urllib.parse
import urllib.request
from pathlib import Path

RELEASE = "Data-Release-2026.10"
BASE = f"https://huggingface.co/datasets/OpenSourceAP/CrossSection/resolve/{RELEASE}/"
REMOTE = [
    "SignalDoc.csv",
    "Portfolios/Full Sets OP/PredictorLSretWide.parquet",
    "Portfolios/Full Sets OP/PlaceboPortsFull.parquet",
    "Portfolios/Full Sets Alt/PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct.parquet",
]
FOLDER = Path(__file__).resolve().parent / "dati"


def main() -> None:
    FOLDER.mkdir(exist_ok=True)
    for remote in REMOTE:
        target = FOLDER / remote.rsplit("/", 1)[-1]
        request = urllib.request.Request(BASE + urllib.parse.quote(remote), headers={"User-Agent": "python-urllib"})
        with urllib.request.urlopen(request, timeout=120) as response:
            content = response.read()
        target.write_bytes(content)
        print(f"{target.name:<58}{len(content) / 1e6:>7.1f} MB   sha256 {hashlib.sha256(content).hexdigest()}")
    print(f"Fatto: {len(REMOTE)} file in {FOLDER.name}/")


if __name__ == "__main__":
    main()
