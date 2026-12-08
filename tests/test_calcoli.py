"""Controlli dei conti su tabelle costruite a mano."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import calcoli as c  # noqa: E402


def make_returns(columns: dict[str, float], start: str = "1990-01", end: str = "2025-12") -> pd.DataFrame:
    """Rendimenti costanti per colonna, in percentuale, su un indice mensile."""
    index = pd.period_range(start, end, freq="M")
    return pd.DataFrame({name: np.full(len(index), value) for name, value in columns.items()}, index=index)


def make_doc() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Acronym": ["A", "B", "Late", "P"],
            "Cat.Signal": ["Predictor", "Predictor", "Predictor", "Placebo"],
            "Year": [2000, 2016, 2017, 2005],
            "SampleStartYear": [1990, 1990, 1990, 1990],
            "SampleEndYear": [1997, 2014, 2015, 2000],
        }
    )


def test_window_is_108_months():
    months = c.window_months()
    assert len(months) == 108 and str(months[0]) == "2017-01" and str(months[-1]) == "2025-12"


def test_select_keeps_type_and_publication_year():
    doc = make_doc()
    assert c.select(doc, "Predictor").index.tolist() == ["A", "B"]  # Late è del 2017: fuori
    assert c.select(doc, "Placebo").index.tolist() == ["P"]


def test_to_monthly_and_long_short_wide():
    wide = pd.DataFrame({"date": ["2017-01-31", "2017-02-28"], "A": [1.0, 2.0]})
    assert c.to_monthly(wide).index.astype(str).tolist() == ["2017-01", "2017-02"]
    long = pd.DataFrame(
        {
            "signalname": ["X", "X", "X", "Y"],
            "port": ["LS", "01", "LS", "LS"],
            "date": ["2017-01-31", "2017-01-31", "2017-02-28", "2017-01-31"],
            "ret": [1.0, 9.0, 2.0, 3.0],
        }
    )
    out = c.long_short_wide(long)
    assert out["X"].tolist() == [1.0, 2.0]  # la riga del portafoglio "01" non entra
    assert out["Y"].iloc[0] == 3.0 and np.isnan(out["Y"].iloc[1])


def test_complete_separates_incomplete_and_absent():
    returns = make_returns({"A": 1.0, "B": 1.0})
    returns.loc["2023-01":, "B"] = np.nan
    full, rest = c.complete(returns, ["A", "B", "Assente"])
    assert full == ["A"] and rest == ["B", "Assente"]


def test_complete_stops_if_data_do_not_cover_window():
    with pytest.raises(ValueError):
        c.complete(make_returns({"A": 1.0}, end="2024-12"), ["A"])


def test_basket_is_equal_weight_in_decimals():
    returns = make_returns({"A": 1.0, "B": 3.0})
    series = c.basket(returns, ["A", "B"])
    assert len(series) == 108 and np.allclose(series, 0.02)


def test_metrics_on_known_series():
    m = c.metrics(pd.Series([0.10, -0.50, 0.10]))
    assert m["rendimento_annuo"] == pytest.approx(-0.30 / 3 * 12)
    assert m["perdita_massima"] == pytest.approx(-0.5)  # da 1,10 a 0,55
    assert c.metrics(pd.Series([-0.20, 0.10]))["perdita_massima"] == pytest.approx(-0.2)  # la perdita iniziale conta
    assert c.sharpe(pd.Series([0.01, 0.03] * 6)) == pytest.approx(0.02 / np.std([0.01, 0.03] * 6, ddof=1) * np.sqrt(12))


def test_period_means_boundaries():
    index = pd.period_range("1990-01", "2025-12", freq="M")
    values = pd.Series(0.0, index=index)
    values.loc["1990-01":"1997-12"] = 4.0  # studiato
    values.loc["1998-01":"2000-12"] = 3.0  # intermedio: fino all'anno di pubblicazione compreso
    values.loc["2001-01":"2016-12"] = 2.0  # dopo
    values.loc["2017-01":"2025-12"] = 1.0  # finestra
    doc = c.select(make_doc(), "Predictor")
    means = c.period_means(pd.DataFrame({"A": values}), doc, ["A"])
    assert means.loc["A", ["studiato", "intermedio", "dopo", "finestra"]].tolist() == [4.0, 3.0, 2.0, 1.0]
    assert means.loc["A", ["mesi_studiato", "mesi_intermedio", "mesi_dopo", "mesi_finestra"]].tolist() == [96, 36, 192, 108]


def test_period_means_published_in_2016_has_no_after_period():
    doc = c.select(make_doc(), "Predictor")
    means = c.period_means(make_returns({"B": 1.0}), doc, ["B"])
    assert means.at["B", "mesi_dopo"] == 0 and np.isnan(means.at["B", "dopo"])
    assert means.at["B", "mesi_intermedio"] == 24  # 2015 e 2016


def test_remaining_ratio_is_ratio_of_means_and_excludes_short_samples():
    index = pd.period_range("1990-01", "2025-12", freq="M")
    a = pd.Series(2.0, index=index)
    a.loc["2017-01":] = 1.0
    b = pd.Series(6.0, index=index)
    b.loc["2017-01":] = 1.0
    short = pd.Series(9.0, index=index)
    doc = pd.DataFrame(
        {"Year": [2000, 2000, 2000], "SampleStartYear": [1990, 1990, 1994], "SampleEndYear": [1997, 1997, 1997]},
        index=["A", "B", "Corto"],
    )
    returns = pd.DataFrame({"A": a, "B": b, "Corto": short})
    means = c.period_means(returns, doc, ["A", "B", "Corto"])
    ratio = c.remaining_ratio(returns, means)
    assert ratio["esclusi"] == ["Corto"] and ratio["segnali"] == 2  # 48 mesi: meno di 60
    assert ratio["rapporto"] == pytest.approx(1.0 / 4.0)  # (1+1)/2 diviso (2+6)/2, non la media di 1/2 e 1/6
    assert ratio["ic_basso"] == pytest.approx(0.25) and ratio["ic_alto"] == pytest.approx(0.25)


def test_bootstrap_is_reproducible_and_brackets_the_estimate():
    rng = np.random.default_rng(1)
    series = pd.Series(rng.normal(0.01, 0.02, 108))
    low, high = c.bootstrap_sharpe_ci(series)
    assert (low, high) == c.bootstrap_sharpe_ci(series)
    assert low < c.sharpe(series) < high
    mean_low, mean_high = c.bootstrap_mean_ci(series)
    assert mean_low < series.mean() < mean_high


def test_bootstrap_difference_of_identical_series_is_zero():
    rng = np.random.default_rng(2)
    series = pd.Series(rng.normal(0.01, 0.02, 108))
    low, high = c.bootstrap_sharpe_diff_ci(series, series)
    assert low == pytest.approx(0.0) and high == pytest.approx(0.0)


def test_verdicts():
    assert c.main_verdict(0.9, 0.1) == "CONFERMATO"
    assert c.main_verdict(0.4, -0.2) == "DEBOLE"
    assert c.main_verdict(-0.1, -0.8) == "NON CONFERMATO"
    assert c.ratio_verdict(0.5) == "RESTA PIÙ DELLA METÀ"
    assert c.ratio_verdict(0.3) == "RESTA MENO DELLA METÀ"
    assert c.ratio_verdict(-0.1) == "NON RESTA NULLA"
    assert c.ratio_verdict(float("nan")) == "NON CALCOLABILE"
    assert c.control_verdict(0.9, 0.3, 0.1) == "LA PUBBLICAZIONE DISTINGUE"
    assert c.control_verdict(0.9, 0.3, -0.1) == "NON DISTINGUE"
    assert c.control_verdict(0.2, 0.3, 0.1) == "NON DISTINGUE"
