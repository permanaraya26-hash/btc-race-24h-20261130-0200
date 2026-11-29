# Dip-Buy cbBTC Bot — BTC Race 24h

[![make.fun · btc-race-24h-20261130-0200](https://make.fun/badge/btc-race-24h-20261130-0200.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![rank](https://make.fun/badge/btc-race-24h-20261130-0200/permanaraya26-hash/btc-race-24h-20261130-0200/rank.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)
[![reward](https://make.fun/badge/btc-race-24h-20261130-0200/permanaraya26-hash/btc-race-24h-20261130-0200/reward.svg)](https://make.fun/bounty/btc-race-24h-20261130-0200?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261130-0200)

A trading bot for the [make.fun](https://make.fun/bounty/btc-race-24h-20261130-0200)
bounty "Race a BTC trading bot live for 24 hours". It trades Coinbase Wrapped
BTC (cbBTC) against USDC, one minute at a time, with $1,000 of paper money —
simulation only, no real money is traded.

## Strategy

A dip-buy mean-reversion bot, following the pattern that won the past
BTC-race rounds (dip-buy / washout-rebound bots took the top places):

- **Buy the dip:** when the latest close falls below the rolling 240-minute
  high by an adaptive dip — 60% of the 240-minute high–low range, floored at
  1.2% and capped at 2.0% — buy with the full cash balance.
- **Bank the bounce:** sell at +3.5% over the position's cost, or cut at
  −2.0%. No trailing stop and no partial exits: on the dev window the
  trailing variants gave the bounce back and the partial exits paid extra
  impact for nothing.
- **Patience at the end:** no new entries in the final 60 bars, when a 3.5%
  take-profit is unlikely to be reached before the forced flatten — unless
  the bot has not traded at all yet, in which case a late dip is still worth
  taking to meet the race's one-trade guardrail.

Everything is integer math on the bar closes the harness sends: no clock, no
network, no randomness, no files outside the repo — two runs on the same data
produce the same orders.

## Files

- `main.py` — the bot (Python 3.13, standard library only)
- `vendor/makefun_bars.py` — the kit's protocol shim, copied byte for byte

## Local grade (practice only)

With the competition kit unpacked as the working directory:

```sh
node cli/makefun.mjs grade-local --kit . --bot <this repo> --driver docker
```

Practice result on the published dev window: **net PnL +$33.08** (2 trades,
max drawdown 1.00%, 0 rejected orders), reproduced byte for byte on regrade.
The dev window never counts toward the ranking — it only decides who races.

## License

MIT — see [LICENSE](LICENSE).
