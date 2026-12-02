# SUBMISSION.md — btc-race-24h-20261201-1800-a (Builder A)

## Status (2026-12-02 ~07:15 WIB)
Bot built, backtested and verified with the kit's official grader. Repo
created, committed and pushed by the parent agent; bundle built; the kit
check failed only on `thinking_revised`, and the two-stage revision below
was applied to the working tree in a recorded revisor session to fix it.
NOT YET submitted — parent re-commits, re-bundles, re-checks and submits.

## Strategy
Momentum / trend-following, long only, 1-minute bars, stdlib-only Python 3.13,
integer-only arithmetic (deterministic). Entry: EMA(16) above EMA(80) AND
close at/above the highest close of the last 120 bars (full window required);
buy 100% of equity in one order. Exit: EMA cross back down with a 25 bps
hysteresis band, or trailing stop 350 bps below peak close since entry, or
hard stop 200 bps below average cost. 60-bar cooldown after an exit.
`max_slippage_bps` 150. See `main.py` docstring.

## Official local grade (grade-local, --driver process) — FINAL, post-revision
- net PnL dev: **+$37.971730 USDC** (return 3.80%)
- trades: 2, win rate 1.000, max drawdown 1.1062%, exposure 68.1%
- fees $0.815355; net PnL at 2x fees +$37.142260
- guardrails met; 0 rejected orders
- graded twice back to back: identical result_sha256 and action_log_sha256
  (deterministic); L1 regrade reproduced
- result_sha256: ffc27e3923e7e2346531d1c2e6a58eda31ca105fe24b87cc9e2adf9d587159c9
- action_log_sha256: 91bb884a7aca0b4c9d0ca5b2d7f80045029cd741c744e381a44b116973704d19
- (result_sha256 also covers the grader's own Node version, per the
  grader's note, so it moves between machines; the action log is the
  stable fingerprint of the bot's behaviour.)

## Revision (2026-12-02, revisor session — fixes `thinking_revised`)
Baseline re-confirmed first: +$27.842598, 6 trades, DD 1.1026%,
action_log 0e14f6732276… (identical orders to the original build).

Sensitivity sweep (33 variants, all graded with the official kit grader;
split halves from the grader's per-hour PnL attribution):
- Lookback 120 is a real sweet spot: 90–110 add two losing second-half
  trades (−$10), 150–180 delay entries and cut the first half.
- EMA 16/80 is the best pair tested (16/60 loses money; slower pairs lag).
- Trailing stop (250–500 bps), hard stop (150–300 bps) and cooldown
  (0–90 bars) NEVER bind on the dev window — identical action logs; all
  six baseline exits are EMA-cross exits. The stops stay as live-race
  insurance; cooldown 120 does bind and hurts (−$10.69 first half).
- Exit hysteresis is a smooth plateau, not a cliff: 15 bps +$39.92,
  20 +$37.84, 25 +$37.97, 30 +$36.78, 35 +$35.14 — every point beats the
  baseline on both halves; 10 bps is too thin (+$21.54) and 50 bps
  over-holds (1 trade, DD 1.94%, second half negative).

Edit stage 1 (entry logic): the readiness gate required only
SLOW_PERIOD + 2 = 82 closes, so on bars 82–119 the bot could enter on a
partial breakout window (a "2-hour high" over as few as 82 bars). Gate
now requires the full LOOKBACK_BARS window. Grade after stage 1:
+$27.842598, 6 trades, DD 1.1026%, action log IDENTICAL to baseline —
the fix is provably order-neutral on dev and only closes the hole for
the live window.

Edit stage 2 (exit logic): exit 1 now needs the fast EMA more than
EXIT_HYSTERESIS_BPS = 25 bps below the slow EMA (plateau centre, not the
dev argmax 15 — margin from both failure edges). The baseline's middle
round trips were whipsaw exits/re-entries that paid full round-trip cost
and gave gains back. Grade after stage 2: **+$37.971730**, 2 trades,
DD 1.1062%, halves +$32.35 / +$5.63 (both better than baseline
+$22.52 / +$5.32), fees $0.82.

## Split validation, pre-revision (scratch replay, matches the official grader to the cent)
Kept for the record; the revision section above supersedes these figures.
- Full window: +$27.84, DD 1.10%, 6 trades
- First half (tuning): +$22.52
- Second half (validation): +$3.02
- Buy-and-hold on the same window: +$25.26, DD 1.94%
- Parameter grid (Donchian 90–180, EMA 16/80–24/100) stays +$15…+$29:
  no cliff-edge tuning.

## Quota (checked 2026-12-01 ~18:16 UTC)
Today 6 of 6 left; total not told; hard limit 40 of 40 left.

## Recording / transcripts
`makefun record` refused with HTTP 400: this competition does NOT take
recorded transcripts; entries upload transcripts as a bundle or loose
files. Bundle path applies. This session is a Muse-app subagent session;
usage rows are written only once the run completes, so the parent (top-level)
agent must attach them with `--muse-usage` at bundle time.
Subagent session/agent id: 47322c72-d176-4784-97c3-f94e9485979f.

## Files in this directory (repo root)
- `main.py`, `vendor/makefun_bars.py` (kit shim, byte-for-byte copy),
  `README.md`, `LICENSE` (MIT), `.makefun/owner.json` (wallet
  3D189efmGgTWxjh8QSpDaLuDsLjSBNMKopTteFyvcPyd), this file.
- Kit lives at `~/workspace/btc-race-24h-20261201-1800-a-kit/` (outside repo).

## Remaining steps (for the parent)
The earlier blocker (repo creation awaiting the user's go-ahead) was
resolved by the parent: repo `udinudin893/btc-race-24h-20261201-1800`
created, committed (fa3af39) and pushed; bundle built; panel picked A.
The kit check then failed only on `thinking_revised`, which the revision
above addresses. Left for the parent:
1. Commit the revised working tree (main.py, README.md, this file) + push.
2. Re-bundle, attaching the revisor session's usage rows as well, then
   `makefun check` — expect `thinking_revised` to pass now that main.py's
   final content comes from the builder's write plus two graded revisor
   edits.
3. Submit A before entries close 2026-12-02T18:00:00Z.

## Prompt-origin
"make.fun kerjain klo ada yang baru pantau" (Edward, 20 Nov 2026),
prompt-origin handed-off.
