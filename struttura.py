"""Controllo della sola struttura dei file scaricati: nomi delle colonne, date, sigle. Non legge i rendimenti.

    python -I struttura.py

Serve a scoprire, prima dell'unica esecuzione di analisi.py, se i file sono diversi da come li descrive la documentazione.
"""
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

d = Path(__file__).resolve().parent / "dati"
doc = pd.read_csv(d / "SignalDoc.csv")
print("SignalDoc:", len(doc), "righe;", doc["Cat.Signal"].value_counts().to_dict())
for col in ("Year", "SampleStartYear", "SampleEndYear"):
    v = pd.to_numeric(doc[col], errors="coerce")
    print(f"  {col}: mancanti {int(v.isna().sum())}, min {v.min():.0f}, max {v.max():.0f}")
print("  sigle duplicate:", int(doc["Acronym"].duplicated().sum()))
pred = set(doc.loc[doc["Cat.Signal"] == "Predictor", "Acronym"])
plac = set(doc.loc[doc["Cat.Signal"] == "Placebo", "Acronym"])

wide = pq.ParquetFile(d / "PredictorLSretWide.parquet")
cols = wide.schema_arrow.names
print("Wide:", wide.metadata.num_rows, "righe,", len(cols), "colonne; tipo date:", wide.schema_arrow.field("date").type)
dates = pd.to_datetime(pq.read_table(d / "PredictorLSretWide.parquet", columns=["date"]).to_pandas()["date"])
print("  date da", dates.min().date(), "a", dates.max().date(), "; mesi distinti:", dates.dt.to_period("M").nunique())
print("  segnali dell'elenco assenti dal file:", sorted(pred - set(cols)), "; colonne non in elenco:", sorted(set(cols) - pred - {"date"}))

for name, expected in (("PlaceboPortsFull.parquet", plac), ("PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct.parquet", pred)):
    f = pq.ParquetFile(d / name)
    print(name, ":", f.metadata.num_rows, "righe; colonne:", f.schema_arrow.names)
    t = pq.read_table(d / name, columns=["signalname", "port", "date"]).to_pandas()  # non la colonna dei rendimenti
    print("  valori di port:", sorted(t["port"].astype(str).unique()))
    ls = t[t["port"].astype(str) == "LS"]
    dd = pd.to_datetime(ls["date"])
    print("  righe LS:", len(ls), "; sigle:", ls["signalname"].nunique(), "; date da", dd.min().date(), "a", dd.max().date(),
          "; doppioni sigla-data:", int(ls.duplicated(["signalname", "date"]).sum()))
    print("  sigle dell'elenco assenti:", len(expected - set(ls["signalname"])), "; sigle non in elenco:", len(set(ls["signalname"]) - expected))
