"""I segnali pubblicati, dopo la pubblicazione (vedi PROTOCOLLO.md).

    python -I analisi.py                      sui dati veri, nella cartella dati/: UNA VOLTA SOLA
    python -I analisi.py --dati <cartella> --prova    su dati finti: non scrive nel registro

Ogni esecuzione sui dati veri aggiunge righe a registro.jsonl.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import pandas as pd  # noqa: E402

import calcoli as c  # noqa: E402

RELEASE = "Data-Release-2026.10"
FILES = {
    "elenco": "SignalDoc.csv",
    "segnali": "PredictorLSretWide.parquet",
    "placebo": "PlaceboPortsFull.parquet",
    "grandi": "PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct.parquet",
}
REGISTRY = HERE / "registro.jsonl"
SUBPERIODS = [("2017-2019", "2017-01", "2019-12"), ("2020-2022", "2020-01", "2022-12"), ("2023-2025", "2023-01", "2025-12")]


def read_table(path: Path) -> pd.DataFrame:
    """Legge un file dell'archivio. I file veri sono parquet; la prova a vuoto può usare csv con lo stesso nome."""
    if not path.exists() and path.with_suffix(".csv").exists():
        path = path.with_suffix(".csv")
    return pd.read_csv(path) if path.suffix == ".csv" else pd.read_parquet(path)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def record(entry: dict, dry_run: bool) -> None:
    """Accoda una riga al registro. Nella prova a vuoto non scrive nulla."""
    if dry_run:
        return
    entry = {"quando": datetime.now().isoformat(timespec="seconds"), "versione_dati": RELEASE, **entry}
    with REGISTRY.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(entry, ensure_ascii=False) + "\n")


def describe(name: str, series: pd.Series) -> dict:
    m = c.metrics(series)
    m["ic_basso"], m["ic_alto"] = c.bootstrap_sharpe_ci(series)
    interval = f"[{m['ic_basso']:+.2f}, {m['ic_alto']:+.2f}]"
    print(
        f"{name:<34}{m['rendimento_annuo']:>+8.1%}{m['volatilita_annua']:>8.1%}{m['sharpe']:>+8.2f}"
        f"{interval:>18}{m['perdita_massima']:>11.1%}"
    )
    return m


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dati", type=Path, default=HERE / "dati")
    parser.add_argument("--prova", action="store_true", help="prova a vuoto: non scrive nel registro")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")  # lettere accentate leggibili anche nel terminale di Windows
    if args.prova:
        print("PROVA A VUOTO: nessuna riga viene scritta nel registro.\n")

    paths = {key: args.dati / name for key, name in FILES.items()}
    doc = pd.read_csv(paths["elenco"])
    signals = c.to_monthly(read_table(paths["segnali"]))
    placebos = c.long_short_wide(read_table(paths["placebo"]))
    large = c.long_short_wide(read_table(paths["grandi"]))
    hashes = {name: sha256(p if p.exists() else p.with_suffix(".csv")) for name, p in zip(FILES.values(), paths.values())}
    record({"analisi": "dati", "sha256": hashes}, args.prova)

    doc_signals, doc_placebos = c.select(doc, "Predictor"), c.select(doc, "Placebo")
    names, incomplete = c.complete(signals, doc_signals.index.tolist())
    placebo_names, placebo_incomplete = c.complete(placebos, doc_placebos.index.tolist())
    print(f"Dati: da {signals.index[0]} a {signals.index[-1]}. Finestra: {c.WINDOW_START} - {c.WINDOW_END}, {len(c.window_months())} mesi.")
    print(f"Segnali pubblicati entro il {c.LAST_PUBLICATION_YEAR}: {len(doc_signals)}. Completi nella finestra: {len(names)}. Incompleti: {len(incomplete)}.")
    print(f"Placebo pubblicati entro il {c.LAST_PUBLICATION_YEAR}: {len(doc_placebos)}. Completi: {len(placebo_names)}. Incompleti: {len(placebo_incomplete)}.")

    print("\n1. I PANIERI NELLA FINESTRA (rendimenti lordi, senza costi)")
    print(f"{'':<34}{'Rend.':>8}{'Vol.':>8}{'Sharpe':>8}{'IC 95% Sharpe':>18}{'Perd. max':>11}")
    basket = c.basket(signals, names)
    main_metrics = describe("Paniere dei segnali", basket)
    placebo_basket = c.basket(placebos, placebo_names)
    placebo_metrics = describe("Paniere dei placebo", placebo_basket)

    outcome = c.main_verdict(main_metrics["sharpe"], main_metrics["ic_basso"])
    print(f"\nEsito principale: {outcome}")
    record({"analisi": "principale", "esito": outcome, "segnali": len(names), "incompleti": incomplete, **main_metrics}, args.prova)

    print("\n2. QUANTO RESTA (rendimento medio mensile, in percentuale)")
    means = c.period_means(signals, doc_signals, names)
    ratio = c.remaining_ratio(signals, means)
    second = c.ratio_verdict(ratio["rapporto"])
    print(f"Segnali nel rapporto: {ratio['segnali']} (esclusi per meno di {c.MIN_SAMPLE_MONTHS} mesi nel periodo studiato: {len(ratio['esclusi'])})")
    print(f"Nel periodo studiato dagli articoli: {ratio['media_studiato']:+.3f}   Nella finestra: {ratio['media_finestra']:+.3f}")
    print(f"Rapporto: {ratio['rapporto']:.2f}, intervallo al 95% [{ratio['ic_basso']:.2f}, {ratio['ic_alto']:.2f}]")
    print(f"Seconda lettura: {second}")
    record({"analisi": "quanto_resta", "esito": second, **ratio}, args.prova)

    print("\n3. IL CONTROLLO CON I PLACEBO")
    diff = main_metrics["sharpe"] - placebo_metrics["sharpe"]
    low, high = c.bootstrap_sharpe_diff_ci(basket, placebo_basket)
    third = c.control_verdict(main_metrics["sharpe"], placebo_metrics["sharpe"], low)
    print(f"Differenza di Sharpe (segnali meno placebo): {diff:+.2f}, intervallo al 95% [{low:+.2f}, {high:+.2f}]")
    print(f"Terza lettura: {third}")
    record(
        {"analisi": "controllo", "esito": third, "placebo": len(placebo_names), "sharpe_placebo": placebo_metrics["sharpe"],
         "differenza_sharpe": diff, "ic_basso": low, "ic_alto": high},
        args.prova,
    )

    print("\n4. CONFRONTI DESCRITTIVI, SENZA VERDETTO")
    print("Rendimento medio mensile dei segnali completi, in percentuale (segnali con almeno 12 mesi nel periodo):")
    for label, title in (("studiato", "Periodo studiato dall'articolo"), ("intermedio", "Fino all'anno di pubblicazione"),
                         ("dopo", "Dopo la pubblicazione, fino al 2016"), ("finestra", "Finestra 2017-2025")):
        enough = means[means[f"mesi_{label}"] >= c.MIN_PERIOD_MONTHS]
        print(f"  {title:<38}{enough[label].mean():>+8.3f}   ({len(enough)} segnali)")
    positive = float((means["finestra"] > 0).mean())
    print(f"Segnali con rendimento medio positivo nella finestra: {positive:.0%} di {len(names)}")

    print("\nSharpe del paniere per tipo di dati e per classificazione dell'archivio:")
    for column in ("Cat.Data", "Predictability in OP"):
        for group, members in doc_signals.loc[names].groupby(column).groups.items():
            members = list(members)
            if len(members) >= 2:
                print(f"  {str(group):<24}{c.sharpe(c.basket(signals, members)):>+7.2f}   ({len(members)} segnali)")

    print("\nSharpe del paniere per sottoperiodo:")
    for label, first, last in SUBPERIODS:
        print(f"  {label:<12}{c.sharpe(basket.loc[first:last]):>+7.2f}")

    large_names, _ = c.complete(large, names)
    print(f"\nSole società grandi ({len(large_names)} segnali completi anche in questa versione):")
    if large_names:
        print(f"{'':<34}{'Rend.':>8}{'Vol.':>8}{'Sharpe':>8}{'IC 95% Sharpe':>18}{'Perd. max':>11}")
        describe("Paniere, società grandi", c.basket(large, large_names))
        describe("Paniere, stessi segnali, tutte", c.basket(signals, large_names))

    if incomplete:
        print("\nSegnali incompleti nella finestra (mesi disponibili, rendimento medio mensile in percentuale):")
        window = signals.reindex(columns=incomplete).loc[c.window_months()]
        for name in incomplete:
            piece = window[name].dropna()
            mean = f"{piece.mean():+.3f}" if len(piece) else "n.d."
            print(f"  {name:<28}{len(piece):>4} mesi   {mean}")
    if placebo_incomplete:
        print(f"\nPlacebo incompleti nella finestra: {', '.join(placebo_incomplete)}")


if __name__ == "__main__":
    main()
