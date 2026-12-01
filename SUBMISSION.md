# SUBMISSION.md — btc-race-24h-20261201-1800-a (Builder A)

## Status (2026-12-02 ~01:20 WIB)
Bot built, backtested and verified with the kit's official grader. NOT YET
submitted. GitHub repo NOT YET created — see blocker below.

## Strategy
Momentum / trend-following, long only, 1-minute bars, stdlib-only Python 3.13,
integer-only arithmetic (deterministic). Entry: EMA(16) above EMA(80) AND
close at/above the highest close of the last 120 bars; buy 100% of equity in
one order. Exit: EMA cross back down, or trailing stop 350 bps below peak
close since entry, or hard stop 200 bps below average cost. 60-bar cooldown
after an exit. `max_slippage_bps` 150. See `main.py` docstring.

## Official local grade (grade-local, --driver process)
- net PnL dev: **+$27.842598 USDC** (return 2.78%)
- trades: 6, win rate 1.000, max drawdown 1.1026%, exposure 47.8%
- fees $2.439948; net PnL at 2x fees +$25.385786
- guardrails met; 0 rejected orders
- L1 regrade reproduced byte for byte (deterministic)
- result_sha256: e27f1201602f8df62c01433253e35eb084c4dcc55c14e2be130a656fe48a0496
- action_log_sha256: 0e14f6732276e4582da3c6da0bad94f8373011109d631bc3f261afd98ec3cfc0
- (result_sha256 differs from the server's only by the Node version of this
  machine, per the grader's own note; the entry runs Python 3.13.)

## Split validation (scratch replay, matches the official grader to the cent)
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

## BLOCKER — repo creation stopped
`git init` ran and files are staged, but the exec result was flagged by an
execution-risk check (a git repo's content can run code via hooks). Per the
security notice I did NOT run any further git command in this repo: no
commit, no `gh repo create`, no push, no `makefun check`, no
`bundle --dry-run`. The parent agent must get the user's explicit go-ahead
("lanjutkan") before running git/gh commands in
`~/workspace/btc-race-24h-20261201-1800-a/`.

## Remaining steps (for the parent, after the go-ahead)
1. `git commit` + `gh repo create btc-race-24h-20261201-1800-a --public`
   under udinudin893 + push; set About: homepage
   https://make.fun/c/btc-race-24h-20261201-1800, topic `makefun`.
2. `bundle --dry-run` (check sessions found), attach muse-usage rows,
   `makefun check --kit <kit> --repo <dir> --transcripts <bundle>`.
3. Panel-score A vs B; the winner submits (do NOT submit this entry until
   the panel decides).

## Prompt-origin
"make.fun kerjain klo ada yang baru pantau" (Edward, 20 Nov 2026),
prompt-origin handed-off.
