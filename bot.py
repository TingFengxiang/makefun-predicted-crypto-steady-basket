"""Live paper-trading bot for the predicted.gg crypto race (stdlib only).

Small diversified long basket (BTC/ETH/SOL), staggered tranches, flat
before the deadline. MPPM(gamma=10) punishes variance, so total exposure
is capped low (12% of equity). Every race order is tagged
mf1.<commit8>.<n>. Paper only: predicted.gg is a simulation venue
($100k paper ledger, no real money moves).
Env: CT_API_KEY, RACE_COMMIT8, DEADLINE_UTC (ISO), STATE_FILE,
EXPOSURE_FRAC, BUY_ROUNDS, BUY_INTERVAL_SEC, SELL_LEAD_SEC.
"""
import json, os, time
from datetime import datetime, timezone
from urllib.error import HTTPError
from urllib.request import Request, urlopen

BASE = os.environ.get("PREDICTED_API_URL", "https://api.predicted.gg").rstrip("/")
KEY = os.environ["CT_API_KEY"]
COMMIT8 = os.environ["RACE_COMMIT8"].lower()
ASSET = "crypto"
SYMBOLS = [s.strip() for s in os.environ.get("SYMBOLS", "BTC-USD,ETH-USD,SOL-USD").split(",") if s.strip()]
TIF = "gtc"
DEADLINE = datetime.fromisoformat(os.environ["DEADLINE_UTC"].replace("Z", "+00:00"))
STATE_FILE = os.environ.get("STATE_FILE", "bot-state.json")
EXPOSURE = float(os.environ.get("EXPOSURE_FRAC", "0.12"))
BUY_ROUNDS = int(os.environ.get("BUY_ROUNDS", "3"))
BUY_INTERVAL = int(os.environ.get("BUY_INTERVAL_SEC", "1200"))
SELL_LEAD = int(os.environ.get("SELL_LEAD_SEC", "1800"))

def log(*a):
    print(datetime.now(timezone.utc).isoformat(), *a, flush=True)

def api(path, payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    last = None
    for attempt in range(3):
        req = Request(BASE + path, data=data, method="POST" if data else "GET",
                      headers={"Accept": "application/json", "Content-Type": "application/json",
                               "User-Agent": "steady-basket-bot/1.0 (python)",
                               "Authorization": f"Bearer {KEY}"})
        try:
            with urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except HTTPError as e:
            raise RuntimeError(f"HTTP {e.code} {path}: {e.read().decode(errors='replace')[:300]}")
        except Exception as e:  # connection drop; same client_order_id makes order retry safe
            last = e; time.sleep(5)
    raise RuntimeError(f"connection failed {path}: {last}")

def load_state():
    try:
        return json.load(open(STATE_FILE))
    except Exception:
        return {"seq": 0, "buy_round": 0, "sell_round": 0, "next_buy_at": 0}

def save_state(st):
    tmp = STATE_FILE + ".tmp"
    json.dump(st, open(tmp, "w")); os.replace(tmp, STATE_FILE)

def order(st, payload):
    st["seq"] += 1
    payload["client_order_id"] = f"mf1.{COMMIT8}.{st['seq']}"
    save_state(st)  # persist seq before sending so ids never repeat after a crash
    res = api("/v1/orders", payload)
    o = res.get("order") or {}
    log("order", payload["client_order_id"], payload["side"], payload["symbol"],
        payload.get("notional") or payload.get("qty"), "status", o.get("status"))
    return o

def main():
    st = load_state()
    log("bot start", ASSET, SYMBOLS, "deadline", DEADLINE.isoformat(), "state", st)
    while True:
        now = datetime.now(timezone.utc)
        secs_left = (DEADLINE - now).total_seconds()
        if secs_left <= 60:
            log("deadline reached, exit"); return
        try:
            if st["buy_round"] < BUY_ROUNDS and secs_left > SELL_LEAD + 600 and time.time() >= st["next_buy_at"]:
                acct = api("/v1/account")
                equity = float(acct.get("equity") or 0)
                if equity <= 0:
                    raise RuntimeError(f"bad equity {acct}")
                per = equity * EXPOSURE / (BUY_ROUNDS * len(SYMBOLS))
                ok = 0
                for sym in SYMBOLS:
                    try:
                        order(st, {"symbol": sym, "asset_class": ASSET, "side": "buy",
                                   "type": "market", "notional": f"{per:.2f}", "time_in_force": TIF})
                        ok += 1
                    except Exception as e:
                        log("buy failed", sym, e)
                if ok:
                    st["buy_round"] += 1
                    st["next_buy_at"] = time.time() + BUY_INTERVAL
                    save_state(st)
                    log("buy round done", st["buy_round"], "/", BUY_ROUNDS)
                else:
                    st["next_buy_at"] = time.time() + 300; save_state(st)
            elif secs_left <= SELL_LEAD and st["sell_round"] < 2:
                pos = api("/v1/positions").get("items", [])
                frac = 0.5 if st["sell_round"] == 0 else 1.0
                sold = 0
                for item in pos:
                    sym, qty = str(item["symbol"]), float(item.get("qty") or 0)
                    if qty <= 0 or sym not in SYMBOLS:
                        continue
                    try:
                        order(st, {"symbol": sym, "asset_class": ASSET, "side": "sell",
                                   "type": "market", "qty": f"{qty*frac:.8f}".rstrip("0").rstrip("."),
                                   "time_in_force": TIF})
                        sold += 1
                    except Exception as e:
                        log("sell failed", sym, e)
                st["sell_round"] += 1; save_state(st)
                log("sell round done", st["sell_round"], "sold", sold)
                if st["sell_round"] >= 2:
                    log("flat, exit"); return
                time.sleep(min(600, max(60, secs_left / 3))); continue
        except Exception as e:
            log("cycle error", e)
        time.sleep(60)

if __name__ == "__main__":
    main()
