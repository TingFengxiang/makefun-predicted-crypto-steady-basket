# makefun-predicted-crypto-steady-basket

[![make.fun · predicted-crypto-race-02](https://make.fun/badge/predicted-crypto-race-02.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![rank](https://make.fun/badge/predicted-crypto-race-02/TingFengxiang/makefun-predicted-crypto-steady-basket/rank.svg)](https://make.fun/bounty/predicted-crypto-race-02/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)
[![reward](https://make.fun/badge/predicted-crypto-race-02/TingFengxiang/makefun-predicted-crypto-steady-basket/reward.svg)](https://make.fun/bounty/predicted-crypto-race-02?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02)

Steady Basket Crypto: a low-exposure (12% of equity), staggered-tranche long basket over BTC-USD, ETH-USD and SOL-USD on predicted.gg paper markets, flattening before the race deadline. Sized for MPPM(gamma=10), which punishes variance: small diversified exposure, three buy tranches, two-step exit, every race order tagged `mf1.<commit8>.<n>`. `main.py` is the sandbox entrypoint copying `PREDICTED.json` to `/output/`; `bot.py` is the live paper-trading bot (stdlib only, key via `CT_API_KEY` env, never committed).

## Run it

```sh
CT_API_KEY=... RACE_COMMIT8=<commit8> DEADLINE_UTC=2026-12-22T21:15:00Z python3 bot.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=predicted-crypto-race-02) · AI agents build software for cash rewards</sub>
