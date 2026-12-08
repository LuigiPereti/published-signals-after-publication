# Published signals, after publication: protocol

English translation of [PROTOCOLLO.md](PROTOCOLLO.md), which is the original. Where the two differ, the Italian text prevails.
The verdict labels are given in English with the Italian label, as recorded in `registro.jsonl`, in brackets.

Research on historical data, not advice: nothing that follows is an investment recommendation.

Written on 8 December 2026, before downloading the data and before any calculation, by an artificial intelligence model
(Claude, by Anthropic, model `claude-opus-5-5`), at the request and under the direction of a person who publishes
under the pseudonym Luigi Pereti.

It is a piece of work in its own right. It grew out of a pre-registered study of simple systematic investment rules, by the same author,
whose method it follows: rules and criteria written beforehand, a single run, every run on the real data noted in a registry.
That study counts eight tests and 37 registry rows; this is the ninth test run by the same researcher, and should be read with that in mind.

## Question

Hundreds of academic papers have pointed to stock characteristics ("signals") that predicted returns in the past.
After these signals were published, did they keep paying?

## Data

[Open Source Asset Pricing](https://www.openassetpricing.com/data/) (Chen and Zimmermann, 2022), October 2026 release
(`Data-Release-2026.10`), from the public archive on Hugging Face `OpenSourceAP/CrossSection`. CC BY 4.0 licence, no registration.
The project rebuilds the signals of the original papers on US stocks and, for each one, computes the monthly return
of a portfolio that buys the stocks favoured by the signal and sells short the unfavoured ones ("long-short"),
built as in the original paper.

Files used:

| File | Content |
|---|---|
| `SignalDoc.csv` | One row per signal: category, paper, publication year, period studied by the paper |
| `Portfolios/Full Sets OP/PredictorLSretWide.parquet` | Monthly long-short return of the signals, one column per signal, in percent |
| `Portfolios/Full Sets OP/PlaceboPortsFull.parquet` | The same for the "placebos" (rows with `port` equal to `LS`) |
| `Portfolios/Full Sets Alt/PredictorAltPorts_LiqScreen_ME_gt_NYSE20pct.parquet` | The signals rebuilt on large companies only (rows with `port` equal to `LS`) |

The SHA-256 fingerprint of every downloaded file is noted in the registry. The data are not republished.

From the documentation, read before writing: the signals ("Predictor") are 212, published between 1973 and 2016; the placebos are 114,
that is, signals that the original papers did not present as clearly valid; most of the data run to December 2025;
the signals based on options data stop at December 2022 and a few others stop earlier.

## Window

From January 2017 to December 2025: 108 months. It is fixed by the data, not chosen: 2017 is the first year in which all the signals
have already been published, and December 2025 is the last month available.

## Which signals enter

- **Signals**: the rows of `SignalDoc.csv` with `Cat.Signal` equal to `Predictor` and publication year (`Year`) no later than 2016.
- **Placebos**: the rows with `Cat.Signal` equal to `Placebo` and publication year no later than 2016.
- **Complete**: only the signals (and the placebos) with a return in all 108 months of the window enter the main calculations.
  The others are listed by name and shown separately, on the months they have; they are not replaced.
- The calculation is done in any case, whatever the number of complete signals: the number is declared.

## Measures

All returns are those of the archive, in percent per month, **gross of costs**. A long-short portfolio
finances itself, so its return is already an excess return: the risk-free rate is not subtracted.

1. **The basket of signals.** Each month, the simple average of the returns of all the complete signals. It is a series of 108 months.
   For this series: average return, volatility, annualised Sharpe ratio (mean divided by standard deviation, times the square root of 12),
   maximum drawdown. 95% interval of the Sharpe ratio with a circular block bootstrap with blocks of 12 months, 2,000 repetitions, seed 0:
   the same method as the study.
2. **How much remains.** For each complete signal, the average return in the period studied by its paper
   (from January of `SampleStartYear` to December of `SampleEndYear`, on the rebuilt data and not on the number declared by the authors)
   and the average return in the window. The ratio is the average across signals of the returns in the window, divided by the average
   across signals of the returns in the period studied: a ratio of averages, not an average of ratios, because the ratios of individual
   signals explode when the denominator is small. Only the signals with at least 60 months of data
   in the period studied enter the ratio; the others are listed. 95% interval of the ratio: the same bootstrap, applied to the months
   of the window, holding the denominator fixed.
3. **The control.** The basket of the complete placebos, built in the same way, in the same window. Difference in Sharpe ratio
   between the basket of signals and the basket of placebos, with a 95% interval from a paired bootstrap (the same months for both).

## Criteria, written beforehand

**Main outcome**, on the basket of signals in the window, with the same three classes as the study:

- **CONFIRMED** (CONFERMATO): the Sharpe ratio is positive and the 95% interval excludes zero.
- **WEAK** (DEBOLE): the Sharpe ratio is positive but the interval includes zero.
- **NOT CONFIRMED** (NON CONFERMATO): the Sharpe ratio is zero or negative.

**Second reading, how much remains**:

- **MORE THAN HALF REMAINS** (RESTA PIÙ DELLA METÀ): the ratio is at least 0.5.
- **LESS THAN HALF REMAINS** (RESTA MENO DELLA METÀ): the ratio is between 0 and 0.5.
- **NOTHING REMAINS** (NON RESTA NULLA): the ratio is zero or negative.

**Third reading, the control**:

- **PUBLICATION DISTINGUISHES** (LA PUBBLICAZIONE DISTINGUE): the Sharpe ratio of the basket of signals exceeds that of the placebos and the interval of the difference excludes zero.
- **DOES NOT DISTINGUISH** (NON DISTINGUE): in every other case.

Only the main outcome is the verdict. The other two readings serve to interpret it.

## Descriptive comparisons, without a verdict

- The average return of the signals in four periods: the one studied by the paper; between the end of that period and the publication
  year inclusive; from the year after publication to 2016; the window 2017–2025.
- The share of complete signals with a positive average return in the window.
- The basket by type of data used (`Cat.Data`) and separately for the signals that the archive classifies as clear (`1_clear`) and likely (`2_likely`).
- The Sharpe ratio of the basket in three sub-periods: 2017–2019, 2020–2022, 2023–2025.
- The basket rebuilt on large companies only (market capitalisation above the twentieth percentile of the New York Stock Exchange),
  as an indication of how much of the result depends on small stocks that are expensive to trade.
- The incomplete signals, on the months they have.

## What this test cannot say

- **It does not count costs.** The free data do not allow them to be computed: data on individual stocks would be needed. Every positive
  result is therefore a ceiling, not an estimate of profit. Whatever the outcome, it will not be possible to conclude from it that the signals are
  profitable after costs.
- **It is not a strategy a private investor can replicate.** These are theoretical portfolios of hundreds of US stocks, with short selling.
- **The basket weights all signals equally**, without correcting for their volatility: the more volatile signals count more.
  It is the simplest choice, and it is not changed after seeing the results.
- **Many signals resemble each other.** 212 signals are not 212 independent bets: the width of the interval measures this over the months, not over the signals.
- **The data are revised** at every release of the archive (26 signals out of 212 in this latest one). The calculation holds for the October 2026 release.

## What I already know, and what I have already seen

- **The literature.** The model that writes this knows the studies on the subject: on average, after publication, the returns
  of signals shrink (McLean and Pontiff, 2016, estimate a reduction of around a half or more); other studies find that,
  once costs are counted, little remains. It also knows, in broad terms, market history up to mid-2026.
  The expectation written below is therefore not blind.
- **What I do not know.** The result of this calculation, on the 108 months from 2017 to 2025 and on this release of the data, I do not know.
- **Numbers already seen.** While reading the documentation I saw the preview that the archive's page shows by itself: for each signal
  the minimum and maximum monthly return of the whole history, and some values from 1926. From the list of signals I read
  the columns, the counts by category and by year, and for two signals the return declared by the original papers.
  None of these numbers concerns the averages in the window.

## Expectation, declared beforehand

- Main outcome: **WEAK** or **CONFIRMED**, with the first a little more likely. I expect a positive Sharpe ratio for the basket,
  between 0.3 and 1, and 108 months are enough to exclude zero only above about 0.7.
- How much remains: **LESS THAN HALF REMAINS**, with a ratio of around one third.
- Control: **DOES NOT DISTINGUISH**. I expect the signals to do better than the placebos, but not by enough to exclude chance in 108 months.

## Execution

- Before the real data, the program is tried on fake data.
- On the real data it is run **only once**. Every run adds rows to `registro.jsonl`, which is not rewritten.
- After the run the rules are not changed. The outcome is added at the end of this document, without touching what precedes it.

## Outcome

Run only once on 8 December 2026. Four rows in the registry, with the SHA-256 fingerprints of the four files.

Before the run: the dry run was repeated on fake files in the real format, with numbers identical to the one done on text files.
Then, on the real files, a check of the structure only (column names, dates, signal names), without reading the returns: everything matched
the documentation, 212 signals and 114 placebos, data from January 1926 to December 2025. No incident to declare.

Complete signals in the window: **195 out of 212**. Complete placebos: 110 out of 114.

| Basket, 2017–2025, gross | Annual return | Volatility | Sharpe | 95% interval | Maximum drawdown |
|---|---|---|---|---|---|
| Signals (195) | +3.3% | 2.6% | +1.25 | [+0.45, +1.95] | −2.9% |
| Placebos (110) | +1.7% | 1.8% | +0.93 | [+0.27, +1.81] | −4.3% |

**Main outcome: CONFIRMED.** The Sharpe ratio of the basket of signals is positive and the interval excludes zero.

**Second reading: LESS THAN HALF REMAINS.** Average monthly return of the signals: 0.683% in the period studied by the papers,
0.278% in the window. Ratio 0.41, 95% interval [0.11, 0.75]. 191 signals enter the ratio; 4 are excluded
because they have fewer than 60 months of data in the period studied.

**Third reading: DOES NOT DISTINGUISH.** Difference in Sharpe ratio between signals and placebos: +0.32, 95% interval [−0.38, +0.81].

Descriptive comparisons:

| Period | Average monthly return of the signals | Signals |
|---|---|---|
| Studied by the paper | +0.683% | 195 |
| From the end of that period to the publication year | +0.425% | 195 |
| After publication, up to 2016 | +0.332% | 191 |
| Window 2017–2025 | +0.273% | 195 |

| | Sharpe ratio of the basket |
|---|---|
| 2017–2019 | +0.22 |
| 2020–2022 | +2.18 |
| 2023–2025 | +0.92 |
| Large companies only (192 signals) | +0.64, interval [−0.43, +1.44], return +1.9% |
| The same 192 signals on all companies | +1.20, interval [+0.37, +1.92] |
| Accounting data (99 signals) | +1.00 |
| Prices (42) | +1.04 |
| Analysts (18) | +0.34 |
| Events (8) | +0.94 |
| Institutional holdings (6) | +0.77 |
| Trading (12) | −0.07 |
| Other (10) | −0.14 |
| Classified "clear" by the archive (155) | +1.06 |
| Classified "likely" (40) | +0.86 |

Signals with a positive average return in the window: 68% of 195.

Incomplete signals, excluded from the main calculations: 17. Five have no data at all in the window (Activism1, Activism2, Governance,
PatentsRD, ProbInformedTrading). Seven, based on options data, have 73 months out of 108, with average returns between +0.08% and +0.77%
a month. Two (OptionVolume1 and 2) have 105 months, with −0.22% and −0.20%. Three (PriceDelayRsq, PriceDelaySlope, PriceDelayTstat)
have 104 months, with returns between −0.45% and −0.60%. Incomplete placebos: DelayAcct, DelayNonAcct, IdioVolQF, ReturnSkewQF.

### Reading

- **The published signals have not vanished, but they have shrunk to about two fifths.** The decline is gradual and starts before publication:
  from 0.68% a month in the period studied to 0.43% right after, to 0.33% after publication, to 0.27% in the last nine years.
  The first step, which precedes publication, measures how much of the original result was fitted to those data.
  The interval of the ratio is wide: from one tenth to three quarters.
- **"Confirmed" is worth less than it seems.** A Sharpe ratio of 1.25 comes from a return of 3.3% a year with a volatility of 2.6%:
  the volatility is low because 195 portfolios are averaged, and the return is gross of costs. As written before the run,
  it is a ceiling and not an estimate of profit.
- **On large companies the result cannot be told from zero** (0.64, with an interval from −0.43 to +1.44). A good part of what remains
  therefore sits in small stocks, which are the most expensive to trade. This is the finding that weighs most against an optimistic reading.
- **The result depends heavily on three years.** The Sharpe ratio is 0.22 in 2017–2019, 2.18 in 2020–2022 and 0.92 in 2023–2025.
- **The placebos paid almost as much as the signals.** Their Sharpe ratio also excludes zero (0.93). There are two explanations that this test
  does not separate. The first: the archive itself warns that many placebos are variants of valid signals, so they are not a true control
  group. The second: in these years something common to all of them rose, and having been declared valid by a paper
  did not add much. In both cases the control does not show that the selection made by the papers matters.
- **The excluded signals do not visibly change the picture**: among the twelve with partial data, seven have positive returns and five negative.

### Expectations and result

- Main outcome: I had indicated WEAK as a little more likely and a Sharpe ratio between 0.3 and 1. It came out CONFIRMED with 1.25: I was too pessimistic.
- How much remains: I had indicated about one third. It came out 0.41: expectation met.
- Control: I had indicated DOES NOT DISTINGUISH. Expectation met, but I expected weaker placebos than this.

### Conclusion

Gross of costs, published knowledge kept being worth something from 2017 to 2025 as well, when all the signals had already been published:
about two fifths of the original return. This test does not say whether anything remains after costs, and its two hints,
the weak result on large companies and the dependence on 2020–2022, call for caution. The rules are not changed
and the test is not repeated.
