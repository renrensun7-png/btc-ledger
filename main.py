# SPDX-License-Identifier: MIT
# BTC Ledger bot: slow moving-average crossover with a separation threshold.
#
# One decision per 15-minute candle line, per asset (ETH, SOL, RAY quoted in BTC).
# The bot is a two-state trend follower: it holds an asset only while a confirmed
# medium-term uptrend is in place, and otherwise stays in BTC (cash).
#
# Rules, per asset:
#   - Track the close prices. Let fast = mean of the last 10 closes (2.5 h) and
#     slow = mean of the last 40 closes (10 h).
#   - ENTER (buy 33% of total holdings) when fast > slow * 1.015, i.e. the fast
#     average is at least 1.5% above the slow average: the uptrend is confirmed,
#     not a one-candle wiggle.
#   - EXIT (sell 100%) when fast < slow: the uptrend has broken down.
#   - Otherwise hold. No trailing stop, no take-profit, no re-entry timer: the
#     1.5% entry gap and the slow averages already filter out noise, and every
#     extra trade pays 0.3% and risks a whipsaw. In backtests this makes only
#     ~5 trades per 288-step window.
#
# All comparisons are exact integer arithmetic on the pBTC price strings (no
# float ever touches a decision), so the two grading runs agree bit for bit.
# An order decided on a line fills at that asset's next candle open; the bot
# marks the asset held only when the next line arrives exactly one step later,
# otherwise the order was rejected and nothing changed. A line it cannot parse
# is answered hold. Reads stdin until EOF, then exits.
#
# Python 3.13, standard library only. The grader runs `python3 -P -s main.py`.

import json
import sys

STEP_MS = 15 * 60_000
FAST_N = 10
SLOW_N = 40
# Entry: fast/slow > 1015/1000.  fast_sum/10 > (slow_sum/40) * 1015/1000
#   <=> fast_sum * 4000 > slow_sum * 1015
ENTRY_NUM = 1015
# Exit: fast < slow  <=>  fast_sum/10 < slow_sum/40  <=>  fast_sum * 4 < slow_sum
BUY_PCT = 33
SELL_PCT = 100
HOLD = {"action": "hold"}

# Each asset's view: [closes, held, pending], pending None or (side, t decided).
views = {}


def decide(line):
    """The decision for one candle line."""
    try:
        c = json.loads(line)
    except (ValueError, RecursionError):
        return HOLD
    if not isinstance(c, dict):
        return HOLD
    asset, t, close = c.get("asset"), c.get("t"), c.get("close")
    if not isinstance(asset, str) or type(t) is not int:
        return HOLD
    if not (isinstance(close, str) and close.isascii() and close.isdigit()):
        return HOLD
    if len(close) > 20:
        return HOLD
    view = views.setdefault(asset, [[], False, None])
    closes, held, pending = view
    # The order decided on this asset's previous line filled at this candle's
    # open only when this is the very next step; otherwise it was rejected.
    if pending is not None and t == pending[1] + STEP_MS:
        held = pending[0] == "buy"
    view[1] = held
    view[2] = None
    closes.append(int(close))
    if len(closes) < SLOW_N:
        return HOLD
    fast_sum = sum(closes[-FAST_N:])
    slow_sum = sum(closes[-SLOW_N:])
    if held:
        if fast_sum * 4 < slow_sum:
            view[2] = ("sell", t)
            return {"action": "sell", "pct": SELL_PCT}
        return HOLD
    if fast_sum * 4000 > slow_sum * ENTRY_NUM:
        view[2] = ("buy", t)
        return {"action": "buy", "pct": BUY_PCT}
    return HOLD


def main():
    """Answer every line on stdin with one decision line on stdout, flushed at
    once, until end of input."""
    src = sys.stdin.buffer
    out = sys.stdout
    while True:
        raw = src.readline()
        if not raw:
            return
        line = raw.decode("utf-8", errors="replace").rstrip("\r\n")
        out.write(json.dumps(decide(line), separators=(",", ":")) + "\n")
        out.flush()


main()
