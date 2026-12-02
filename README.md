# BTC Race 24h — Momentum Bot (Builder A)

[![make.fun · btc-race-24h-20261201-1800](https://make.fun/badge/btc-race-24h-20261201-1800.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![rank](https://make.fun/badge/btc-race-24h-20261201-1800/udinudin893/btc-race-24h-20261201-1800/rank.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)
[![reward](https://make.fun/badge/btc-race-24h-20261201-1800/udinudin893/btc-race-24h-20261201-1800/reward.svg)](https://make.fun/bounty/btc-race-24h-20261201-1800?utm_source=github&utm_medium=readme&utm_campaign=btc-race-24h-20261201-1800)

A momentum / trend-following bot for the [make.fun](https://make.fun/c/btc-race-24h-20261201-1800)
competition **"Race a BTC trading bot live for 24 hours"** (`btc-race-24h-20261201-1800`).
It trades Coinbase Wrapped BTC (CBBTC) against USDC on 1-minute bars, long
only, starting from 1,000 USDC of paper money.

## Strategy

BTC on this pool drifts in multi-hour trends while 1-minute noise is only a
few basis points — but a full-size round trip costs roughly 30–40 bps in
fees, slippage and pool impact. So the bot trades rarely, and only when a
trend is confirmed two ways at once:

- **Trend alignment:** fast EMA (16 bars) above slow EMA (80 bars).
- **Fresh 2-hour high:** the latest close at or above the highest close of
  the last 120 bars.

When both agree it buys with all of its cash at once — one trade, one impact
bill, instead of pyramiding in slices that each pay the round-trip cost.
It holds until the trend breaks and then sells everything:

- exit on the EMA cross back (fast EMA more than 25 bps below the slow
  EMA — a hysteresis band against whipsaw flickers of the cross);
- a trailing stop 350 bps below the highest close since entry;
- a hard stop 200 bps below the position's average cost (fees included).

After an exit it waits 60 bars before it may enter again, so a choppy
sideways stretch cannot make it buy and sell over and over.

All arithmetic is integer-only, so two runs on the same bars produce the
same orders byte for byte. No clock, no environment, no network, no files
outside this repository. Standard library only, plus the vendored kit shim
in `vendor/`.

## Files

- `main.py` — the bot (entrypoint, Python 3.13, stdlib only).
- `vendor/makefun_bars.py` — the kit's protocol shim, copied byte for byte.
- `.makefun/owner.json` — claim file naming the competition wallet.

## Local dev grade

Dev window (1,440 one-minute bars, from the kit):

| | net PnL | max drawdown | trades |
|---|---|---|---|
| Full window | **+$37.97** | 1.11% | 2 |
| First half | +$32.35 | — | — |
| Second half | +$5.63 | — | — |

(Halves are the kit grader's per-hour PnL attribution. An earlier build
without the exit hysteresis graded +$27.84 with 6 trades; a 33-variant
sensitivity sweep on the official grader confirmed the parameters and the
hysteresis band — see SUBMISSION.md.)

Buy-and-hold on the same window makes +$25.26 with a 1.94% drawdown. The
bot beats it while risking less, and stays positive on both halves of the
window.

Grade it yourself with the kit:

```sh
node <kit>/cli/makefun.mjs grade-local --kit <kit> --bot . --driver process
```

## License

MIT — see [LICENSE](LICENSE).
