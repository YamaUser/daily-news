"""Fetch one year of daily closes and write data/market.json.

Runs in GitHub Actions every morning. If a symbol fails, the previous
values for that symbol are kept so the page never goes blank.
"""
import json
import pathlib
from datetime import datetime, timedelta, timezone

import yfinance as yf

OUT = pathlib.Path(__file__).resolve().parent.parent / "data" / "market.json"
JST = timezone(timedelta(hours=9))

SERIES = [
    ("日経平均", "^N225", "JPY"),
    ("S&P500", "^GSPC", "pt"),
    # eMAXIS Slim 全世界株式(オール・カントリー) の基準価額。
    # 取得できない場合は代替として MAXIS 全世界株式 ETF (2559.T) を使う。
    ("オルカン 基準価額", ["0331418A.T", "2559.T"], "JPY"),
    ("金 (USD/oz)", "GC=F", "USD"),
]


def fetch(symbol):
    hist = yf.Ticker(symbol).history(period="1y", interval="1d", auto_adjust=False)
    hist = hist.dropna(subset=["Close"])
    if len(hist) < 2:
        raise ValueError(f"{symbol}: no data")
    return (
        [d.strftime("%Y-%m-%d") for d in hist.index],
        [round(float(v), 2) for v in hist["Close"]],
    )


def main():
    previous = {}
    if OUT.exists():
        for s in json.loads(OUT.read_text()).get("series", []):
            previous[s["name"]] = s

    out = []
    for name, symbols, unit in SERIES:
        symbols = symbols if isinstance(symbols, list) else [symbols]
        entry = None
        for sym in symbols:
            try:
                dates, values = fetch(sym)
                entry = {"name": name, "symbol": sym, "unit": unit, "dates": dates, "values": values}
                if sym != symbols[0]:
                    entry["name"] = f"{name}(代替: {sym})"
                print(f"ok  {sym}: {len(values)} points, last {dates[-1]} {values[-1]}")
                break
            except Exception as e:  # noqa: BLE001
                print(f"ERR {sym}: {e}")
        if entry is None:
            entry = previous.get(name) or {"name": name, "symbol": symbols[0], "unit": unit, "dates": [], "values": []}
            print(f"keep previous data for {name}")
        out.append(entry)

    OUT.write_text(json.dumps(
        {"updated": datetime.now(JST).strftime("%Y-%m-%d %H:%M"), "series": out},
        ensure_ascii=False,
    ))


if __name__ == "__main__":
    main()
