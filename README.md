# Published stock-return signals, after publication: a pre-registered test on 2017–2025

Hundreds of academic papers have reported stock characteristics ("signals") that predicted returns in the past.
This repository asks one question: **after those signals were published, did they keep working?**
It answers it once, on the nine years in which every signal was already public, against criteria written down beforehand.

**The protocol, with the outcome appended: [PROTOCOL.md](PROTOCOL.md) in English, [PROTOCOLLO.md](PROTOCOLLO.md) in Italian (the original).**
This page is a summary.

**This is research on historical data. It is not investment advice, and nothing here is a recommendation to buy or sell anything.**

## Result

Window: January 2017 – December 2025, 108 months. Returns are **gross of trading costs**.
The "basket" is the simple average of the long-short portfolio returns of all signals with complete data in the window.

| Basket, 2017–2025, gross | Annual return | Volatility | Sharpe | 95% interval | Maximum drawdown |
|---|---|---|---|---|---|
| Signals (195 of 212) | +3.3% | 2.6% | +1.25 | [+0.45, +1.95] | −2.9% |
| Placebos (110 of 114) | +1.7% | 1.8% | +0.93 | [+0.27, +1.81] | −4.3% |

- **Main outcome: CONFIRMED.** The Sharpe ratio of the signal basket is positive and its 95% interval excludes zero.
- **Second reading: LESS THAN HALF REMAINS.** The average signal earned 0.683% a month in the sample period of its original paper
  and 0.278% a month in the window: a ratio of 0.41, 95% interval [0.11, 0.75].
- **Third reading: THE CONTROL DOES NOT DISTINGUISH.** The "placebos", signals the original papers did not present as clearly valid,
  earned almost as much: Sharpe difference +0.32, 95% interval [−0.38, +0.81].

What tempers the main outcome:

- **The decline is gradual and starts before publication**: 0.68% a month in the original sample, 0.43% between the end of the sample and
  the publication year, 0.33% after publication up to 2016, 0.27% in 2017–2025.
- **On large companies the result cannot be told from zero**: Sharpe +0.64, interval [−0.43, +1.44]. Much of what remains sits in small
  stocks, the most expensive to trade.
- **Three years carry most of it**: Sharpe +0.22 in 2017–2019, +2.18 in 2020–2022, +0.92 in 2023–2025.
- **A Sharpe of 1.25 overstates the economics**: it comes from a 3.3% annual return on a 2.6% volatility, low because 195 portfolios
  are averaged, and before any cost.

**Conclusion.** Gross of costs, published knowledge kept about two fifths of its original return in 2017–2025. This test cannot say
whether anything remains after costs, and its two hints, the weak result on large companies and the dependence on 2020–2022,
call for caution.

## What this test cannot say

- **It does not count trading costs.** The free data do not allow it. Every positive result is a ceiling, not an estimate of profit.
  This was written in the protocol before the run.
- **It is not a strategy a private investor can replicate.** These are paper portfolios of hundreds of US stocks, with short selling.
- **The basket weights all signals equally**, without adjusting for volatility, and many signals resemble each other.
- **The placebos are an imperfect control**: the data providers themselves note that many are variants of valid signals.
- The numbers hold for the October 2026 release of the data, which is revised at every release.

## Who did the work

- **The model**: Claude, made by Anthropic (model ID `claude-opus-5-5`), working in the Claude Code desktop app. It proposed the test,
  wrote the protocol before downloading any data, wrote the code and the checks, ran the analysis once and wrote the interpretation.
- **The human** (the repository owner, who publishes under the pseudonym Luigi Pereti): asked the question, approved each step
  and the downloads, and decided to publish.

No independent expert has reviewed the code, the statistics or the conclusions.

**The expectation was not blind.** The model knows the literature on post-publication decay and, in broad terms, market history
up to mid-2026. The protocol states what it knew, the few numbers it had seen in the data preview, and what it expected:
a weaker main outcome than the one obtained (it was too pessimistic), about a third remaining (0.41 was found), and a control
that does not distinguish (as found).

This is the ninth test run by the same researcher in the same session; the first eight belong to a separate pre-registered study
of simple systematic trading rules, [published separately](https://github.com/LuigiPereti/systematic-rules-preregistered) by the same author.
The idea for this test came from a [review of public "AI trading" projects](https://github.com/LuigiPereti/ai-trading-evidence-review),
also by the same author, which covers the project that provides the data.

## Method in brief

1. The protocol was written first: window, which signals enter, measures, three sets of verdict classes, expectations.
2. The program was run on fake data, twice (text files, then the real file format).
3. The real files were downloaded and only their structure was checked (columns, dates, names), without reading returns.
4. The analysis was run **once**. Each real run appends to `registro.jsonl`, which records the outcome and the SHA-256 of every data file.
5. The outcome was appended to the protocol without touching what precedes it.

The window was not chosen: 2017 is the first year in which all 212 signals had been published, and December 2025 is the last month of data.

## Data

[Open Source Asset Pricing](https://www.openassetpricing.com/data/), October 2026 release, by Andrew Y. Chen and Tom Zimmermann,
licensed CC BY 4.0. Please cite their paper if you use the data:

> Chen, Andrew Y., and Tom Zimmermann (2022). "Open Source Cross-Sectional Asset Pricing." *Critical Finance Review* 11(2): 207–264.

The data are not included in this repository; `scarica.py` downloads the four files used from the providers' public archive.

## Reproducing it

```
pip install -r requirements.txt
python -m pytest tests -q
python -I dati_finti.py finti --parquet
python -I analisi.py --dati finti --prova
python -I scarica.py
python -I struttura.py
python -I analisi.py
```

`--prova` is a dry run: it writes nothing to the registry. The last command runs on the real data and appends to `registro.jsonl`:
a run made by someone else is a replication, and should be kept in a registry of its own.

## Files

| File | What it is |
|---|---|
| `PROTOCOLLO.md` | Protocol written beforehand, with the outcome appended (Italian, the original) |
| `PROTOCOL.md` | English translation of the protocol, made after the run |
| `calcoli.py` | The calculations, as functions on tables |
| `analisi.py` | The analysis: reads the files, prints the results, appends to the registry |
| `scarica.py` | Downloads the four data files and prints their SHA-256 |
| `struttura.py` | Checks the structure of the downloaded files without reading returns |
| `dati_finti.py` | Builds fake data for the dry run |
| `tests/test_calcoli.py` | 13 unit tests of the calculations |
| `registro.jsonl` | Registry of the runs on real data: four rows from the single run |

Italian words in the code: *segnali* = signals, *paniere* = basket, *finestra* = window, *registro* = registry, *prova* = dry run,
*dati finti* = fake data, *esito* = outcome.

## Licence

Code under the MIT License ([LICENSE](LICENSE)); text, results and the registry under CC BY 4.0 ([LICENSE-docs.md](LICENSE-docs.md)).
