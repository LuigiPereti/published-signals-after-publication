"""Dati finti per la prova a vuoto di analisi.py: stessi nomi e colonne dell'archivio, numeri inventati.

    python -I dati_finti.py <cartella di destinazione>             file di testo (csv)
    python -I dati_finti.py <cartella di destinazione> --parquet   nel formato vero dell'archivio

Poi:  python -I analisi.py --dati <cartella di destinazione> --prova

Nei dati finti: 30 segnali, di cui uno pubblicato dopo il 2016 (deve restare fuori), due incompleti nella finestra,
uno con un periodo studiato troppo corto (fuori dal rapporto); 12 placebo; un segnale assente dal file delle società grandi.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

folder = Path(sys.argv[1])
as_parquet = "--parquet" in sys.argv[2:]
folder.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(42)
months = pd.period_range("1960-01", "2025-12", freq="M")
dates = months.to_timestamp(how="end").normalize().strftime("%Y-%m-%d")

rows, wide = [], {"date": dates}
kinds = ["Accounting", "Price", "Analyst", "Trading"]
for i in range(30):
    name = f"Sig{i:02d}"
    start = 1962 + int(rng.integers(0, 10))
    end = start + 15 + int(rng.integers(0, 15))
    year = end + 2 + int(rng.integers(0, 6))
    year = min(year, 2016) if i != 29 else 2018  # uno pubblicato dopo il 2016: deve restare fuori
    if i == 28:
        start, end = 1990, 1993  # periodo studiato troppo corto: fuori dal rapporto
    values = rng.normal(0.2, 2.5, len(months))
    in_sample = (months.year >= start) & (months.year <= end)
    values[in_sample] += 0.6
    if i in (5, 6):
        values[months >= pd.Period("2023-01", freq="M")] = np.nan  # incompleti nella finestra
    wide[name] = values
    rows.append({"Acronym": name, "Cat.Signal": "Predictor", "Predictability in OP": "1_clear" if i % 4 else "2_likely",
                 "Year": year, "SampleStartYear": start, "SampleEndYear": end, "Cat.Data": kinds[i % 4]})
for i in range(12):
    rows.append({"Acronym": f"Plc{i:02d}", "Cat.Signal": "Placebo", "Predictability in OP": "4_not",
                 "Year": 2005, "SampleStartYear": 1970, "SampleEndYear": 2000, "Cat.Data": kinds[i % 4]})
rows.append({"Acronym": "Scartato", "Cat.Signal": "Drop", "Predictability in OP": "", "Year": 2001,
             "SampleStartYear": 1970, "SampleEndYear": 1995, "Cat.Data": "Other"})


def long_table(names: list[str], mean: float) -> pd.DataFrame:
    pieces = []
    for name in names:
        for port in ("01", "10", "LS"):
            pieces.append(pd.DataFrame({"signalname": name, "port": port, "date": dates,
                                        "ret": rng.normal(mean if port == "LS" else 0.8, 2.5, len(months)),
                                        "signallag": 0.0, "Nlong": 100, "Nshort": 100 if port == "LS" else 0}))
    return pd.concat(pieces, ignore_index=True)


def save(table: pd.DataFrame, name: str) -> None:
    if as_parquet:
        table = table.assign(date=pd.to_datetime(table["date"]).dt.date)  # date32, come nell'archivio
        table.to_parquet(folder / f"{name}.parquet", index=False)
    else:
        table.to_csv(folder / f"{name}.csv", index=False)


pd.DataFrame(rows).to_csv(folder / "SignalDoc.csv", index=False)
save(pd.DataFrame(wide), "PredictorLSretWide")
save(long_table([f"Plc{i:02d}" for i in range(12)], 0.1), "PlaceboPortsFull")
save(long_table([f"Sig{i:02d}" for i in range(30) if i != 7], 0.15), "PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct")
print("Dati finti scritti:", sorted(p.name for p in folder.iterdir()))
