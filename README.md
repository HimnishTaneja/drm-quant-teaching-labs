# Equity Risk and Derivatives in Python

Risk analytics on Indian equities, option strategy payoffs and a small derivatives pricing library. It grew out of the **Derivatives & Risk Management (`ECON F354` / `FIN F311`)** course at **BITS Pilani**.

## What's inside

| | Contents | Open |
|---|---|---|
| **Empirical equity risk** | NIFTY 50 and Reliance, 2020 to 2026: return distributions, normality tests, drawdowns, OHLC and EWMA volatility, GARCH and GJR-GARCH, VaR and Expected Shortfall, Kupiec backtest | [Notebook](notebooks/01_empirical_equity_risk.ipynb) |
| **Option strategies** | Payoff diagrams for single options, covered and protective positions, spreads, straddles, strangles, butterflies, condors, calendar and box spreads, with parity and forward arbitrage scanners | [Notebook](notebooks/02_options_payoffs_arbitrage.ipynb) |
| **Pricing library** | Black-Scholes-Merton, Greeks, implied volatility, put-call parity, binomial tree, forwards, Garman-Kohlhagen. Standard library only | [`src/pricing_models.py`](src/pricing_models.py) |

## Selected results (January 2020 to 18 December 2026)

| | NIFTY 50 | Reliance |
|---|---:|---:|
| Annualised volatility | 17.8% | 27.8% |
| Excess kurtosis of daily log returns | 21.7 | 11.0 |
| Maximum drawdown | -38.4% | -44.1% |
| Sharpe ratio (6.5% risk-free) | 0.34 | 0.23 |

- Normality is rejected for both series by all three tests.
- NIFTY volatility clusters strongly: GARCH(1,1) persistence is 0.975, a shock half-life of about 28 trading days.
- Falls raise NIFTY volatility more than rises (GJR-GARCH asymmetry term 0.12, p = 0.009).
- An expanding-window normal VaR at 95% was breached 8 times in 504 days against 25 expected, so it was far too cautious over that period.

## Charts

| NIFTY 50 drawdown | GARCH volatility forecast |
| :---: | :---: |
| ![NIFTY 50 maximum drawdown](assets/max_drawdown.png) | ![GARCH forecast](assets/garch_forecast.png) |

| Iron condor payoff |
| :---: |
| ![Iron condor payoff](assets/iron_condor_payoff.png) |

## Run it

```bash
# Pricing library demo (Python standard library only)
python3 src/pricing_models.py

# Notebooks (the risk notebook downloads prices from Yahoo Finance, so it needs a connection)
pip install -r requirements.txt
jupyter notebook
```

The risk notebook uses a fixed date range. Yahoo may revise its adjusted price history, so figures can differ slightly on a later run.

## Structure

```text
notebooks/   the two analyses, saved with their outputs
src/         pricing library
assets/      charts used in this README
```

*A learning project. Not investment advice.*
