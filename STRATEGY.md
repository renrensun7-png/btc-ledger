# Strategy

## Idea

Trade ETH, SOL and RAY against BTC on 15-minute candles, but trade rarely.
Every round trip costs 0.3% per leg plus a one-candle fill lag, and the score
is final BTC times (1 − worst drawdown), so churning on noise loses twice:
once to fees, once to drawdown. The bot is therefore a two-state trend
follower: it is either long an asset in a confirmed medium-term uptrend, or
in BTC (cash). It makes about 5 trades per 288-step (72-hour) window.

## Rules (per asset, independent)

- Track close prices. `fast` = mean of the last 10 closes (2.5 h),
  `slow` = mean of the last 40 closes (10 h).
- **Enter**: buy 33% of total holdings when `fast > slow × 1.015`. The 1.5%
  gap means the uptrend is confirmed; a one-candle wiggle cannot trigger it.
- **Exit**: sell 100% when `fast < slow`, i.e. the uptrend has broken down.
- Otherwise hold. No trailing stop, no take-profit, no re-entry cooldown:
  backtests showed every one of those additions cost score by forcing extra
  trades on noise.
- 33% per asset caps total exposure at 99% of holdings, so three simultaneous
  buys can never be rejected for insufficient BTC.

## Why this shape

- In a rising market the bot enters once the trend is established and rides
  it to the end, close to a buy-and-hold return, with only a handful of
  trades.
- In a falling market the fast average almost never gets 1.5% above the
  slow one, so the bot stays in BTC, keeps a ~1.0 score and takes no
  drawdown; a buy-and-hold entry loses ~10% in the same market.
- In a choppy market the separation gap filters the noise, so the bot
  mostly holds cash and loses little to fees.

## Implementation notes

- All decision comparisons are exact integer arithmetic on the pBTC price
  strings; no float ever touches a decision, so the two grading runs agree
  bit for bit.
- An order decided on a line fills at that asset's next candle open; the bot
  marks the asset held only when the next line arrives exactly one step
  later, otherwise the order was rejected and nothing changed.
- A line it cannot parse is answered `hold`.

## Backtests (own simulator replicating the ledger engine, practice window
## 2026-12-01–12-04, plus inverted/shuffled variants of it)

- Practice window: score ≈ 1.036 (buy-and-hold ≈ 1.054, 1-candle momentum
  baseline ≈ 0.621).
- Inverted window (mirror-image down market): score 1.000 with zero trades.
- Mean across full / first-half / second-half / inverted / inverted-shuffled
  / shuffled windows: ≈ 1.013; worst ≈ 0.987.
