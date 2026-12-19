# DRM Quant Teaching Labs (`ECON F354` — BITS Pilani)

Empirical equity risk analytics, options payoff visualization, and derivatives pricing utilities built as Python teaching labs for **Derivatives & Risk Management (`ECON F354` / `FIN F311`)** at **BITS Pilani**.

> **Context:** Developed as interactive course labs and visualizers distributed to the student batch under **Prof. Aditya Sharma** to pair classroom theory with reproducible Python implementations.

---

## Repository Structure

```text
drm-quant-teaching-labs/
├── README.md
├── requirements.txt
├── .gitignore
├── notebooks/
│   ├── 01_empirical_equity_risk.ipynb        # Return distributions, GARCH, VaR/CVaR, drawdowns
│   └── 02_options_payoffs_arbitrage.ipynb    # Payoff visualizer, multi-leg strategies, arbitrage
├── src/
│   └── pricing_models.py                     # Zero-dependency BSM, Greeks, IV, CRR tree, parity
├── assets/
│   ├── max_drawdown.png                      # Chart preview exported from Lab 1
│   ├── garch_forecast.png                    # GARCH volatility forecast preview
│   └── iron_condor_payoff.png                # Chart preview exported from Lab 2
└── docs/
    ├── empirical_equity_risk.pdf             # Rendered PDF export of Lab 1
    └── options_strategies_visualizer.pdf     # Rendered PDF export of Lab 2
```

---

## Sample Visuals

| Maximum Drawdown Analysis | GARCH Volatility Forecast |
| :---: | :---: |
| ![Maximum Drawdown](assets/max_drawdown.png) | ![GARCH Forecast](assets/garch_forecast.png) |

| Iron Condor Payoff Diagram |
| :---: |
| ![Iron Condor Payoff](assets/iron_condor_payoff.png) |

---

## What's Inside

### 1. Empirical Equity & Risk Analysis
**Notebook:** [`notebooks/01_empirical_equity_risk.ipynb`](notebooks/01_empirical_equity_risk.ipynb) | **PDF:** [`docs/empirical_equity_risk.pdf`](docs/empirical_equity_risk.pdf)
- **Assets Analyzed:** `^NSEI` (NIFTY 50) and `RELIANCE.NS` via `yfinance` (252 trading days annualization).
- **Stack:** `pandas`, `numpy`, `scipy.stats`, `statsmodels`, `arch`, `matplotlib`, `seaborn`.
- **Topics Covered:**
  - Log vs. simple returns, CAGR, volatility drag, skewness, excess kurtosis, Jarque-Bera / Shapiro-Wilk / Anderson-Darling normality tests.
  - Path-dependent risk: maximum drawdown, drawdown duration, Ulcer Index, Sharpe, Sortino, and Calmar ratios.
  - Rolling beta/correlation, volatility clustering, Ljung-Box & ARCH-LM tests, GARCH(1,1) / EGARCH / GJR-GARCH, Historical / Parametric / Cornish-Fisher VaR, CVaR, Kupiec backtest, ADF test, and Hurst exponent.

### 2. Multi-Leg Options Strategies & Payoff Visualizer
**Notebook:** [`notebooks/02_options_payoffs_arbitrage.ipynb`](notebooks/02_options_payoffs_arbitrage.ipynb) | **PDF:** [`docs/options_strategies_visualizer.pdf`](docs/options_strategies_visualizer.pdf)
- Vectorized `NumPy` payoff engine covering atomic positions (long/short calls & puts), covered calls, protective puts, collars, vertical spreads, straddles, strangles, strips/straps, butterflies, condors, iron condors, and calendar spreads.

### 3. Derivatives Pricing & Greeks Library
**Module:** [`src/pricing_models.py`](src/pricing_models.py) *(pure Python standard library — zero external dependencies)*
- `bsm_price()` — Black-Scholes-Merton European call/put pricing with dividend yield `q`.
- `bsm_greeks()` — Analytical $\Delta$, $\Gamma$, $\nu$ (per 1% vol move), $\Theta$ (daily & annual), and $\rho$ (per 1% rate move).
- `implied_vol()` — Bisection IV solver for **both calls and puts** with no-arbitrage bounds validation.
- `put_call_parity_check()` — Flags mispricing and arbitrage trade direction.
- `binomial_tree()` — Cox-Ross-Rubinstein European/American option pricing.
- `forward_price()` & `garman_kohlhagen()` — Cost-of-carry forward pricing and FX options.

---

## Quick Setup

```bash
# Run the standalone pricing & Greeks library (no installs required)
python3 src/pricing_models.py

# Run the notebooks
pip install -r requirements.txt
jupyter notebook
```

---

## Reproducibility
- Both notebooks are pre-executed with **0 errors** and **37 embedded charts**, so outputs render natively on GitHub.
- `src/pricing_models.py` uses only the Python standard library and runs immediately with `python3 src/pricing_models.py`.
