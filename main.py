"""Builder A entry for make.fun btc-race-24h-20261201-1800.

Momentum / trend-following bot for Coinbase Wrapped BTC (CBBTC) on 1-minute
bars, long only, starting from 1,000 USDC of paper money.

Idea
----
BTC on this pool drifts in multi-hour trends with very quiet 1-minute noise
(typical 1-minute move is a few basis points), while a full-size round trip
costs roughly 30-40 bps in fees, slippage and pool impact. So the bot trades
rarely and only when a trend is confirmed on two independent readings:

* trend alignment: a fast EMA (16 bars) above a slow EMA (80 bars), and
* a fresh 2-hour high: the latest close at or above the highest close of
  the last 120 bars.

When both agree it buys with all of its cash at once (one trade, one impact
bill, instead of pyramiding in slices that each pay the round-trip cost).
It stays in until the trend breaks, then sells everything:

* exit on the EMA cross back (fast EMA more than 25 bps below the slow
  EMA — a hysteresis band, so a momentary flicker of the cross does not
  sell and then re-buy at full round-trip cost), or
* a trailing stop 350 bps below the highest close since entry, or
* a hard stop 200 bps below the position's average cost.

After an exit it waits 60 bars before it may enter again, so a choppy
sideways stretch cannot make it buy and sell over and over.

All arithmetic is integer-only (prices are integers at scale 5, EMAs are
kept as integers with the exact recurrence e = (2*c + (n-1)*e) / (n+1)),
so two runs on the same bars produce the same orders byte for byte. The
bot reads no clock, no environment and no file outside its repository, and
uses only the standard library plus the vendored kit shim.

Protocol: agent-fun/bars-replay/v1. The harness sends a hello once, then
one batch per minute (each batch carries the bar that just closed, the
fills of the previous batch's orders and the account). The bot answers
every batch with exactly one reply echoing its seq. Orders decided on the
bar that closes at minute t fill at the open of the next bar.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))

import makefun_bars

SYMBOL = "CBBTC"

# Strategy parameters (first tuned on the first half of the dev window and
# checked on the second half; re-validated 2026-12-02 with a full
# sensitivity sweep on the kit grader — see SUBMISSION.md. Final dev
# grade: net PnL +$37.97, max drawdown 1.11%, 2 trades; halves +$32.35 /
# +$5.63 by the grader's per-hour attribution).
FAST_PERIOD = 16        # fast EMA, in 1-minute bars
SLOW_PERIOD = 80        # slow EMA, in 1-minute bars
LOOKBACK_BARS = 120     # breakout window: new 2-hour high to enter
COOLDOWN_BARS = 60      # bars to wait after an exit before re-entering
TRAIL_BPS = 350         # trailing stop below the peak close since entry
STOP_BPS = 200          # hard stop below the average cost of the position
EXIT_HYSTERESIS_BPS = 25  # exit 1 needs fast EMA this far below slow EMA
MAX_SLIPPAGE_BPS = 150  # max slippage vs the latest close, per order
MIN_NOTIONAL = 1_000_000  # 1 USDC, in quote units (the market's minimum)


class TrendBot:
    """Momentum state machine. All state lives here; nothing is read from
    outside the batches the harness sends."""

    def __init__(self):
        self.closes = []          # closes seen so far, price units (scale 5)
        self.ema_fast = None      # integer EMAs of the closes
        self.ema_slow = None
        self.peak = 0             # highest close since the current entry
        self.prev_qty = 0         # position size on the previous batch
        self.last_exit_seq = -10 ** 9  # seq of the batch where we went flat

    def _update_indicators(self, close):
        self.closes.append(close)
        if self.ema_fast is None:
            self.ema_fast = close
            self.ema_slow = close
        else:
            n = FAST_PERIOD
            self.ema_fast = (2 * close + (n - 1) * self.ema_fast) // (n + 1)
            n = SLOW_PERIOD
            self.ema_slow = (2 * close + (n - 1) * self.ema_slow) // (n + 1)

    def on_batch(self, state, batch):
        # Find this batch's bar for our symbol; a minute with no sample has
        # no bar, and then there is nothing to decide on.
        bar = None
        for candidate in batch["bars"]:
            if candidate["symbol"] == SYMBOL:
                bar = candidate
                break
        if bar is None:
            return []
        close = int(bar["c"])
        self._update_indicators(close)

        holding = state.positions.get(SYMBOL)
        qty = holding.qty if holding is not None else 0

        # A sell filled since the last batch: remember when we went flat so
        # the cooldown can keep us out of the chop that follows a stop-out.
        if self.prev_qty > 0 and qty == 0:
            self.last_exit_seq = state.seq
            self.peak = 0
        self.prev_qty = qty

        # Warm-up batches (if the hello names any) carry bars to build
        # history from but no order decided on them may fill.
        if state.warming_up:
            return []
        # No decision until the full breakout window exists: the entry
        # test reads the highest close of the last LOOKBACK_BARS closes,
        # so with fewer closes than that an entry could fire on a partial
        # window (a "2-hour high" computed over as few as 82 bars). No
        # position can exist before the first entry, so gating here does
        # not delay any exit either.
        if len(self.closes) < LOOKBACK_BARS:
            return []

        if qty > 0:
            # Track the peak close since entry for the trailing stop.
            if close > self.peak:
                self.peak = close
            # Exit 1: the trend broke (fast EMA crossed back below slow
            # EMA by more than the hysteresis band, so a flat flicker of
            # the cross does not pay a full round trip to whipsaw noise).
            if self.ema_fast * 10000 < self.ema_slow * (10000 - EXIT_HYSTERESIS_BPS):
                return [self._sell(state, qty)]
            # Exit 2: trailing stop below the peak close since entry.
            if close < self.peak * (10000 - TRAIL_BPS) // 10000:
                return [self._sell(state, qty)]
            # Exit 3: hard stop below the position's average cost (fees in).
            avg_cost = holding.cost * 10 ** 7 // holding.qty
            if close < avg_cost * (10000 - STOP_BPS) // 10000:
                return [self._sell(state, qty)]
            return []

        # Flat: only enter on a confirmed trend, and not right after an exit.
        if state.seq - self.last_exit_seq < COOLDOWN_BARS:
            return []
        if self.ema_fast <= self.ema_slow:
            return []
        window = self.closes[-LOOKBACK_BARS:]
        if close < max(window):
            return []
        notional = state.cash
        if notional < MIN_NOTIONAL:
            return []
        return [{
            "side": "buy",
            "symbol": SYMBOL,
            "notional_quote_units": notional,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }]

    @staticmethod
    def _sell(state, qty):
        return {
            "side": "sell",
            "symbol": SYMBOL,
            "qty": qty,
            "max_slippage_bps": MAX_SLIPPAGE_BPS,
        }


def main():
    bot = TrendBot()
    makefun_bars.run(bot.on_batch)


if __name__ == "__main__":
    main()
