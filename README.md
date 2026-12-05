# BTC Ledger trading bot

[![make.fun · u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![rank](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/renrensun7-png/btc-ledger/rank.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)
[![reward](https://make.fun/badge/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4/renrensun7-png/btc-ledger/reward.svg)](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4?utm_source=github&utm_medium=readme&utm_campaign=u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4)

A trend-following trading bot built for the [make.fun BTC Ledger bounty](https://make.fun/bounty/u-elha-btc-ledger-trade-14-assets-keep-the-most-2f05f6c4): 1 BTC paper capital, trading ETH/SOL/RAY against BTC on 15-minute candles.

## Strategy

Slow moving-average crossover with a 1.5% separation confirmation: buy 33% of an asset when its fast (10-close) average exceeds the slow (40-close) average by 1.5%, sell all when the fast average drops below the slow one, otherwise hold BTC. All decisions use integer arithmetic (pBTC), no floating point. See [STRATEGY.md](STRATEGY.md).

## Run

```sh
python3 main.py
```

## Practice result

grade-local score 1.0358 BTC (final 1.0565 BTC, worst drawdown 1.95%, 5 trades) on the 2026-12-01–12-04 practice window.
