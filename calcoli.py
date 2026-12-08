"""Conti della prova sui segnali pubblicati (vedi PROTOCOLLO.md). Solo funzioni su tabelle: nessuna lettura di file."""
from __future__ import annotations

import numpy as np
import pandas as pd

WINDOW_START, WINDOW_END = "2017-01", "2025-12"
LAST_PUBLICATION_YEAR = 2016
MIN_SAMPLE_MONTHS = 60
MIN_PERIOD_MONTHS = 12
BLOCK, N_BOOT, SEED = 12, 2000, 0


def window_months() -> pd.PeriodIndex:
    """I 108 mesi della finestra, da gennaio 2017 a dicembre 2025."""
    return pd.period_range(WINDOW_START, WINDOW_END, freq="M")


def select(doc: pd.DataFrame, kind: str) -> pd.DataFrame:
    """Righe dell'elenco dei segnali di un tipo ("Predictor" o "Placebo") pubblicate entro il 2016, indicizzate per sigla."""
    doc = doc.copy()
    for column in ("Year", "SampleStartYear", "SampleEndYear"):
        doc[column] = pd.to_numeric(doc[column], errors="coerce")
    chosen = doc[(doc["Cat.Signal"] == kind) & (doc["Year"] <= LAST_PUBLICATION_YEAR)]
    return chosen.set_index("Acronym")


def to_monthly(wide: pd.DataFrame) -> pd.DataFrame:
    """Tabella larga (colonna `date`, poi una colonna per segnale) con indice mensile, in percentuale come nell'archivio."""
    out = wide.copy()
    out.index = pd.PeriodIndex(pd.to_datetime(out.pop("date")), freq="M")
    return out.sort_index()


def long_short_wide(long: pd.DataFrame) -> pd.DataFrame:
    """Dalla tabella lunga dell'archivio (signalname, port, date, ret) alla tabella larga dei soli portafogli lunghi e corti."""
    ls = long[long["port"].astype(str) == "LS"]
    wide = ls.pivot(index="date", columns="signalname", values="ret").reset_index()
    wide.columns.name = None
    return to_monthly(wide)


def complete(returns: pd.DataFrame, names: list[str]) -> tuple[list[str], list[str]]:
    """Segnali con un rendimento in tutti i mesi della finestra, e gli altri (incompleti o assenti dal file)."""
    months = window_months()
    missing_months = months.difference(returns.index)
    if len(missing_months):
        raise ValueError(f"I dati non coprono tutta la finestra: mancano {len(missing_months)} mesi, dal {missing_months[0]}.")
    window = returns.reindex(columns=names).loc[months]
    full = window.notna().all()
    return [n for n in names if full[n]], [n for n in names if not full[n]]


def basket(returns: pd.DataFrame, names: list[str]) -> pd.Series:
    """Paniere: media semplice dei rendimenti dei segnali, mese per mese nella finestra. In decimali, non in percentuale."""
    return returns.loc[window_months(), names].mean(axis=1) / 100.0


def sharpe(series: pd.Series) -> float:
    """Sharpe annualizzato di una serie mensile lunga e corta: non si sottrae il tasso privo di rischio."""
    return float(series.mean() / series.std(ddof=1) * np.sqrt(12))


def metrics(series: pd.Series) -> dict:
    """Rendimento medio annuo, volatilità annua, Sharpe e perdita massima di una serie mensile in decimali."""
    wealth = (1.0 + series).cumprod()
    drawdown = wealth / wealth.cummax().clip(lower=1.0) - 1.0
    return {
        "rendimento_annuo": float(series.mean() * 12),
        "volatilita_annua": float(series.std(ddof=1) * np.sqrt(12)),
        "sharpe": sharpe(series),
        "perdita_massima": float(drawdown.min()),
        "mesi": int(len(series)),
    }


def _resample(n: int) -> np.ndarray:
    """Indici del ricampionamento circolare a blocchi: N_BOOT righe di n mesi ciascuna."""
    rng = np.random.default_rng(SEED)
    n_blocks = int(np.ceil(n / BLOCK))
    starts = rng.integers(0, n, size=(N_BOOT, n_blocks))
    return ((starts[:, :, None] + np.arange(BLOCK)[None, None, :]) % n).reshape(N_BOOT, -1)[:, :n]


def bootstrap_sharpe_ci(series: pd.Series) -> tuple[float, float]:
    """Intervallo al 95% dello Sharpe, ricampionamento circolare a blocchi (come nello studio)."""
    x = series.dropna().to_numpy()
    samples = x[_resample(len(x))]
    sharpes = samples.mean(axis=1) / samples.std(axis=1, ddof=1) * np.sqrt(12)
    low, high = np.quantile(sharpes, [0.025, 0.975])
    return float(low), float(high)


def bootstrap_mean_ci(series: pd.Series) -> tuple[float, float]:
    """Intervallo al 95% della media mensile, stesso ricampionamento."""
    x = series.dropna().to_numpy()
    means = x[_resample(len(x))].mean(axis=1)
    low, high = np.quantile(means, [0.025, 0.975])
    return float(low), float(high)


def bootstrap_sharpe_diff_ci(first: pd.Series, second: pd.Series) -> tuple[float, float]:
    """Intervallo al 95% della differenza di Sharpe (primo meno secondo), ricampionamento appaiato sugli stessi mesi."""
    pair = pd.concat([first, second], axis=1).dropna().to_numpy()
    samples = pair[_resample(len(pair))]
    sharpes = samples.mean(axis=1) / samples.std(axis=1, ddof=1) * np.sqrt(12)
    low, high = np.quantile(sharpes[:, 0] - sharpes[:, 1], [0.025, 0.975])
    return float(low), float(high)


def period_means(returns: pd.DataFrame, doc: pd.DataFrame, names: list[str]) -> pd.DataFrame:
    """Per ogni segnale, rendimento medio mensile (in percentuale) e numero di mesi in quattro periodi.

    studiato: da gennaio di SampleStartYear a dicembre di SampleEndYear.
    intermedio: da gennaio dell'anno dopo a dicembre dell'anno di pubblicazione.
    dopo: da gennaio dell'anno dopo la pubblicazione a dicembre 2016.
    finestra: 2017-2025.
    """
    rows = {}
    for name in names:
        years = doc.loc[name, ["SampleStartYear", "SampleEndYear", "Year"]]
        window_piece = returns[name].loc[WINDOW_START:WINDOW_END].dropna()
        if years.isna().any():  # anni mancanti nell'elenco: resta solo la finestra, il segnale esce dal rapporto
            rows[name] = {
                **{label: float("nan") for label in ("studiato", "intermedio", "dopo")},
                **{f"mesi_{label}": 0 for label in ("studiato", "intermedio", "dopo")},
                "finestra": float(window_piece.mean()) if len(window_piece) else float("nan"),
                "mesi_finestra": int(len(window_piece)),
            }
            continue
        start, end, year = (int(v) for v in years)
        periods = {
            "studiato": (f"{start}-01", f"{end}-12"),
            "intermedio": (f"{end + 1}-01", f"{year}-12"),
            "dopo": (f"{year + 1}-01", f"{LAST_PUBLICATION_YEAR}-12"),
            "finestra": (WINDOW_START, WINDOW_END),
        }
        row = {}
        for label, (first, last) in periods.items():
            piece = returns[name].loc[first:last].dropna() if first <= last else returns[name].iloc[0:0]
            row[label] = float(piece.mean()) if len(piece) else float("nan")
            row[f"mesi_{label}"] = int(len(piece))
        rows[name] = row
    return pd.DataFrame.from_dict(rows, orient="index")


def remaining_ratio(returns: pd.DataFrame, means: pd.DataFrame) -> dict:
    """Quanto resta: media dei rendimenti nella finestra divisa per la media nel periodo studiato (rapporto fra medie).

    Entrano i segnali con almeno MIN_SAMPLE_MONTHS mesi nel periodo studiato. L'intervallo ricampiona i mesi
    della finestra e tiene fermo il denominatore.
    """
    eligible = means.index[means["mesi_studiato"] >= MIN_SAMPLE_MONTHS].tolist()
    excluded = [n for n in means.index if n not in eligible]
    denominator = float(means.loc[eligible, "studiato"].mean())
    series = returns.loc[window_months(), eligible].mean(axis=1)
    numerator = float(series.mean())
    out = {"segnali": len(eligible), "esclusi": excluded, "media_studiato": denominator, "media_finestra": numerator}
    if denominator > 0:
        low, high = bootstrap_mean_ci(series)
        out.update(rapporto=numerator / denominator, ic_basso=low / denominator, ic_alto=high / denominator)
    else:
        out.update(rapporto=float("nan"), ic_basso=float("nan"), ic_alto=float("nan"))
    return out


def main_verdict(sharpe_value: float, ci_low: float) -> str:
    if sharpe_value > 0 and ci_low > 0:
        return "CONFERMATO"
    return "DEBOLE" if sharpe_value > 0 else "NON CONFERMATO"


def ratio_verdict(ratio: float) -> str:
    if np.isnan(ratio):
        return "NON CALCOLABILE"
    if ratio >= 0.5:
        return "RESTA PIÙ DELLA METÀ"
    return "RESTA MENO DELLA METÀ" if ratio > 0 else "NON RESTA NULLA"


def control_verdict(sharpe_signals: float, sharpe_placebos: float, diff_low: float) -> str:
    return "LA PUBBLICAZIONE DISTINGUE" if sharpe_signals > sharpe_placebos and diff_low > 0 else "NON DISTINGUE"
