"""Dip-buy mean-reversion bot for btc-race-24h-20261130-0200.

Strategy (built from the leaderboard pattern of past BTC-race rounds, where
dip-buy / washout-rebound bots won): buy a sharp pullback against the
rolling 240-minute high, hold patiently for a +3.5% bounce, cut at -2%.
The dip trigger adapts to the recent range so the bot still trades on calm
windows: dip_bps = clamp(60% of the 240-min high-low range, 120, 200).
No entries in the final 60 bars (a 3.5% take-profit is unlikely to be
reached before the forced flatten). Full size, long only, one position.

All decisions are integer math on the bar closes the harness sends: no
clock, no network, no randomness, no files outside the repo, so two runs
on the same data produce the same orders.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"

# --- tuning (bps) ---
WINDOW = 240          # rolling high/low lookback, in bars
DIP_FRAC_NUM = 6      # dip = 60% of the window range ...
DIP_FRAC_DEN = 10
DIP_MIN_BPS = 120     # ... floored at 1.2% ...
DIP_MAX_BPS = 200     # ... and capped at 2.0%
TAKE_PROFIT_BPS = 350  # sell at +3.5% over the position's cost
STOP_LOSS_BPS = 200    # sell at -2.0% under the position's cost
NO_ENTRY_LAST_BARS = 60  # do not open in the final 60 bars
WINDOW_BARS = 1440     # bars in the dev and race windows
MAX_SLIPPAGE_BPS = 100

_closes = []          # closes (price-scale ints), oldest first
_trades = 0           # filled orders we have seen reported
_have_position = False


def _dip_bps(hi, lo):
    rng_bps = (hi - lo) * 10000 // hi if hi > 0 else 0
    dip = rng_bps * DIP_FRAC_NUM // DIP_FRAC_DEN
    if dip < DIP_MIN_BPS:
        dip = DIP_MIN_BPS
    if dip > DIP_MAX_BPS:
        dip = DIP_MAX_BPS
    return dip


def on_batch(state, batch):
    global _trades, _have_position
    # Count filled orders reported in this batch (fills of our previous reply).
    for fill in batch.get("fills", []):
        if fill.get("status") == "filled":
            _trades += 1
    if state.warming_up:
        return []
    bars = [b for b in batch.get("bars", []) if b.get("symbol") == SYMBOL]
    if not bars:
        return []
    close = int(bars[-1]["c"])
    _closes.append(close)
    if len(_closes) > WINDOW:
        del _closes[0]

    holding = state.positions.get(SYMBOL)
    if holding is not None and holding.qty > 0:
        _have_position = True
        value = state.value(SYMBOL, holding.qty)
        cost = holding.cost
        if value * 10000 >= cost * (10000 + TAKE_PROFIT_BPS):
            return [{"side": "sell", "symbol": SYMBOL, "qty": holding.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        if value * 10000 <= cost * (10000 - STOP_LOSS_BPS):
            return [{"side": "sell", "symbol": SYMBOL, "qty": holding.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    _have_position = False
    if len(_closes) < WINDOW:
        return []
    # No new entries in the final stretch of the window: a 3.5% take-profit
    # is unlikely to be reached before the forced flatten, so a late entry
    # usually just pays the round-trip cost. Exception: when the bot has
    # not traded at all yet, a late dip is still worth taking, because the
    # race guardrail needs at least one filled trade.
    last_entry_seq = state.warmup_bars + WINDOW_BARS - NO_ENTRY_LAST_BARS
    if state.seq >= last_entry_seq and _trades > 0:
        return []
    hi = max(_closes)
    lo = min(_closes)
    dip = _dip_bps(hi, lo)
    if close * 10000 <= hi * (10000 - dip):
        cash = state.cash
        if cash >= 1000000:  # at least 1 USDC
            return [{"side": "buy", "symbol": SYMBOL,
                     "notional_quote_units": cash,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
