"""Core derivatives pricing, Greeks, and arbitrage utilities.

Black-Scholes-Merton, Greeks, implied volatility, parity, binomial trees,
forwards and FX options. Uses only the Python standard library so it runs
out of the box with zero external dependencies.

Run a quick self-check:
    python3 src/pricing_models.py
"""

from __future__ import annotations

from math import erf, exp, log, pi, sqrt
from typing import Dict, Literal, Tuple

OptionKind = Literal["call", "put"]


def _norm_cdf(x: float) -> float:
    """Standard normal cumulative distribution function."""
    return 0.5 * (1.0 + erf(x / sqrt(2.0)))


def _norm_pdf(x: float) -> float:
    """Standard normal probability density function."""
    return exp(-0.5 * x * x) / sqrt(2.0 * pi)


def _validate_option_inputs(S: float, K: float, T: float, sigma: float) -> None:
    if S <= 0 or K <= 0:
        raise ValueError("Spot price S and strike price K must be positive.")
    if T <= 0:
        raise ValueError("Time to maturity T (in years) must be positive.")
    if sigma <= 0:
        raise ValueError("Volatility sigma must be positive.")


def bsm_price(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    q: float = 0.0,
) -> Tuple[float, float, float, float]:
    """Price European call and put options using Black-Scholes-Merton.

    Args:
        S: Current underlying spot price.
        K: Strike price.
        T: Time to maturity in years.
        r: Continuously compounded risk-free rate.
        sigma: Annualized volatility (e.g. 0.25 for 25%).
        q: Continuous dividend yield (or foreign risk-free rate for FX).

    Returns:
        Tuple of (call_price, put_price, d1, d2).
    """
    _validate_option_inputs(S, K, T, sigma)
    sqrt_t = sqrt(T)
    d1 = (log(S / K) + (r - q + 0.5 * sigma * sigma) * T) / (sigma * sqrt_t)
    d2 = d1 - sigma * sqrt_t

    disc_q = exp(-q * T)
    disc_r = exp(-r * T)
    call = S * disc_q * _norm_cdf(d1) - K * disc_r * _norm_cdf(d2)
    put = K * disc_r * _norm_cdf(-d2) - S * disc_q * _norm_cdf(-d1)
    return call, put, d1, d2


def bsm_greeks(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    q: float = 0.0,
    kind: OptionKind = "call",
) -> Dict[str, float]:
    """Compute analytical Black-Scholes-Merton Greeks for a European option.

    Vega and rho are reported per 1% (0.01) move; theta is reported per
    calendar day (annual theta / 365) as well as annualized.
    """
    if kind not in ("call", "put"):
        raise ValueError("kind must be 'call' or 'put'.")

    _, _, d1, d2 = bsm_price(S, K, T, r, sigma, q)
    sqrt_t = sqrt(T)
    disc_q = exp(-q * T)
    disc_r = exp(-r * T)
    pdf_d1 = _norm_pdf(d1)

    gamma = disc_q * pdf_d1 / (S * sigma * sqrt_t)
    vega_raw = S * disc_q * pdf_d1 * sqrt_t

    if kind == "call":
        delta = disc_q * _norm_cdf(d1)
        theta_annual = (
            -(S * disc_q * pdf_d1 * sigma) / (2.0 * sqrt_t)
            - r * K * disc_r * _norm_cdf(d2)
            + q * S * disc_q * _norm_cdf(d1)
        )
        rho_raw = K * T * disc_r * _norm_cdf(d2)
    else:
        delta = disc_q * (_norm_cdf(d1) - 1.0)
        theta_annual = (
            -(S * disc_q * pdf_d1 * sigma) / (2.0 * sqrt_t)
            + r * K * disc_r * _norm_cdf(-d2)
            - q * S * disc_q * _norm_cdf(-d1)
        )
        rho_raw = -K * T * disc_r * _norm_cdf(-d2)

    return {
        "delta": delta,
        "gamma": gamma,
        "vega_per_1pct": vega_raw * 0.01,
        "theta_per_day": theta_annual / 365.0,
        "rho_per_1pct": rho_raw * 0.01,
        "vega_raw": vega_raw,
        "theta_annual": theta_annual,
        "rho_raw": rho_raw,
    }


def implied_vol(
    market_price: float,
    S: float,
    K: float,
    T: float,
    r: float,
    q: float = 0.0,
    kind: OptionKind = "call",
    tol: float = 1e-7,
    max_iter: int = 100,
    low: float = 1e-5,
    high: float = 5.0,
) -> float:
    """Solve for Black-Scholes-Merton implied volatility using bisection.

    Supports both European calls and puts with strict no-arbitrage bounds check.
    """
    if kind not in ("call", "put"):
        raise ValueError("kind must be 'call' or 'put'.")
    _validate_option_inputs(S, K, T, 0.2)

    idx = 0 if kind == "call" else 1
    f_low = bsm_price(S, K, T, r, low, q)[idx] - market_price
    f_high = bsm_price(S, K, T, r, high, q)[idx] - market_price

    if f_low > 0 or f_high < 0:
        raise ValueError(
            f"Market price {market_price:.4f} is outside the BSM range "
            f"[{f_low + market_price:.4f}, {f_high + market_price:.4f}] for sigma in [{low}, {high}]."
        )

    lo, hi = low, high
    for _ in range(max_iter):
        mid = 0.5 * (lo + hi)
        diff = bsm_price(S, K, T, r, mid, q)[idx] - market_price
        if abs(diff) < tol or 0.5 * (hi - lo) < tol:
            return mid
        if diff > 0:
            hi = mid
        else:
            lo = mid
    return 0.5 * (lo + hi)


def put_call_parity_check(
    call_price: float,
    put_price: float,
    S: float,
    K: float,
    T: float,
    r: float,
    q: float = 0.0,
    tol: float = 1e-4,
) -> Dict[str, object]:
    """Check European put-call parity: C - P = S*e^(-qT) - K*e^(-rT)."""
    lhs = call_price - put_price
    rhs = S * exp(-q * T) - K * exp(-r * T)
    mispricing = lhs - rhs

    if abs(mispricing) <= tol:
        signal = "No arbitrage (parity holds)"
    elif mispricing > 0:
        signal = "Call overpriced / Put underpriced: sell call, buy put, buy underlying"
    else:
        signal = "Put overpriced / Call underpriced: buy call, sell put, short underlying"

    return {
        "lhs_c_minus_p": lhs,
        "rhs_pv_forward": rhs,
        "mispricing": mispricing,
        "signal": signal,
    }


def binomial_tree(
    S: float,
    K: float,
    T: float,
    r: float,
    sigma: float,
    n: int,
    q: float = 0.0,
    kind: OptionKind = "put",
    american: bool = True,
) -> Dict[str, float]:
    """Price a European or American option via the Cox-Ross-Rubinstein binomial tree."""
    _validate_option_inputs(S, K, T, sigma)
    if n < 1:
        raise ValueError("Number of steps n must be at least 1.")
    if kind not in ("call", "put"):
        raise ValueError("kind must be 'call' or 'put'.")

    dt = T / n
    u = exp(sigma * sqrt(dt))
    d = 1.0 / u
    p = (exp((r - q) * dt) - d) / (u - d)
    if not (0.0 <= p <= 1.0):
        raise ValueError(
            f"Risk-neutral probability p={p:.4f} is outside [0, 1]; increase n."
        )

    disc = exp(-r * dt)
    payoff = (lambda s: max(K - s, 0.0)) if kind == "put" else (lambda s: max(s - K, 0.0))

    values = [payoff(S * (u ** j) * (d ** (n - j))) for j in range(n + 1)]
    for i in range(n - 1, -1, -1):
        next_vals = []
        for j in range(i + 1):
            continuation = disc * (p * values[j + 1] + (1.0 - p) * values[j])
            if american:
                spot_ij = S * (u ** j) * (d ** (i - j))
                next_vals.append(max(continuation, payoff(spot_ij)))
            else:
                next_vals.append(continuation)
        values = next_vals

    return {"price": values[0], "u": u, "d": d, "p": p}


def forward_price(
    S: float,
    r: float,
    T: float,
    income_pv: float = 0.0,
    q: float = 0.0,
    storage_pv: float = 0.0,
) -> float:
    """Compute no-arbitrage forward price with discrete income, yield, or storage cost."""
    return (S - income_pv + storage_pv) * exp((r - q) * T)


def garman_kohlhagen(
    S: float,
    K: float,
    T: float,
    r_dom: float,
    r_for: float,
    sigma: float,
) -> Tuple[float, float, float, float]:
    """Price European FX call and put options using the Garman-Kohlhagen model."""
    return bsm_price(S=S, K=K, T=T, r=r_dom, sigma=sigma, q=r_for)


if __name__ == "__main__":
    S, K, T, r, sigma, q = 100.0, 100.0, 0.5, 0.06, 0.25, 0.01
    call, put, d1, d2 = bsm_price(S, K, T, r, sigma, q)
    greeks_c = bsm_greeks(S, K, T, r, sigma, q, kind="call")
    iv_c = implied_vol(call, S, K, T, r, q, kind="call")
    iv_p = implied_vol(put, S, K, T, r, q, kind="put")
    parity = put_call_parity_check(call, put, S, K, T, r, q)
    amer_put = binomial_tree(S, K, T, r, sigma, n=100, q=q, kind="put", american=True)

    print("=== BSM Pricing Demo (S=100, K=100, T=0.5y, r=6%, sigma=25%, q=1%) ===")
    print(f"Call: {call:.4f} | Put: {put:.4f} | d1: {d1:.4f} | d2: {d2:.4f}")
    print(
        f"Call Greeks -> Delta: {greeks_c['delta']:.4f}, Gamma: {greeks_c['gamma']:.4f}, "
        f"Vega(1%): {greeks_c['vega_per_1pct']:.4f}, Theta(1d): {greeks_c['theta_per_day']:.4f}, "
        f"Rho(1%): {greeks_c['rho_per_1pct']:.4f}"
    )
    print(f"Recovered IV -> Call: {iv_c:.4%}, Put: {iv_p:.4%}")
    print(f"Parity check -> diff={parity['mispricing']:.2e} ({parity['signal']})")
    print(f"CRR American Put (n=100): {amer_put['price']:.4f} (vs European BSM: {put:.4f})")
    print(f"6m Forward (q=1%): {forward_price(S, r, T, q=q):.4f}")
