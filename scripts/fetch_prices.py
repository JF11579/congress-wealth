"""Clean the trades, work out which share-price file each needs, and download those files.

Usage: python3 -B scripts/fetch_prices.py TRADES_CSV SYMBOLS_CSV PRICE_DIR OUT_CSV
Prices: huggingface.co/datasets/yadavsaurabh/us-stocks-and-search-trends (a copy of Yahoo Finance; personal use only, don't share or commit them).
Writes OUT_CSV: one row per person, company, day and side, with the price symbol ("" if none) and why trades were left out.
"""
import csv
import re
import subprocess
import sys
from collections import Counter, defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from stock_sectors import FUND

BASE = "https://huggingface.co/datasets/yadavsaurabh/us-stocks-and-search-trends/resolve/main"
# old symbol -> (today's symbol, words that must be in the reported name). The same company, renamed.
RENAMED = {
    "UTX": "RTX", "FB": "META", "ANTM": "ELV", "CTL": "LUMN", "MMC": "MRSH", "BK": "BNY", "SQ": "XYZ", "SNE": "SONY", "BLL": "BALL", "PX": "LIN",
    "RDS.A": "SHEL", "RDS.B": "SHEL", "BBL": "BHP", "HCP": "DOC", "PEAK": "DOC", "ADS": "BFH", "FLT": "CPAY", "DISCA": "WBD", "CLNC": "BRSP",
    "HHC": "HHH", "DWDP": "DD", "PCLN": "BKNG", "ABC": "COR", "COG": "CTRA", "SYMC": "GEN", "NLOK": "GEN", "WLTW": "WTW", "CBS": "PSKY", "VIAC": "PSKY",
    "PARA": "PSKY", "BBT": "TFC", "HRS": "LHX", "TMK": "GL", "JEC": "J", "WYN": "TNL", "KORS": "CPRI", "COH": "TPR", "LUK": "JEF", "FI": "FISV", "RE": "EG",
    "PKI": "RVTY", "MYL": "VTRS", "HFC": "DINO", "ABX": "B", "GOLD": "B", "LB": "BBWI", "CTRP": "TCOM", "TYC": "JCI", "ETE": "ET", "CDAY": "DAY",
    "WPPGY": "WPP", "GPS": "GAP", "DLPH": "APTV", "ORAN": "ORANY", "ARNC": "HWM", "KAR": "OPLN",
}


# symbols that now belong to another company: (symbol, a word in the reported name) -> the right company's symbol, or "" if it has none
REUSED = {("WTW", "weight"): "", ("AMTD", "ameritrade"): "", ("RBC", "regal"): "RRX", ("BBT", "bb&t"): "TFC", ("LB", "brands"): "BBWI", ("VIVO", "meridian"): "",
          ("STI", "suntrust"): "", ("CCC", "clarivate"): "CLVT", ("SE", "spectra"): "", ("IHS", "ihs inc"): "", ("ACT", "actavis"): "", ("RGC", "regal"): "",
          ("CCXI", "chemo"): "", ("PS", "plural"): "", ("PAY", "verifone"): "", ("ARCI", "appliance"): "", ("PRE", "partnerre"): "", ("NU", "northeast"): "ES",
          ("TW", "towers"): "", ("VAL", "valspar"): "", ("BETR", "amplify"): "", ("S", "sprint"): "", ("ABX", "barrick"): "B", ("FOX", "twenty"): "", ("FOXA", "twenty"): "",
          ("DOW", "chemical"): "", ("RPT", "rpt realty"): "", ("MRT", "medequities"): "", ("SURG", "synergetics"): "", ("PBT", "land"): ""}


def symbol(t, names, name=""):
    for (old, word), new in REUSED.items():
        if t == old and word in name.lower(): return new
    for x in (t, t.replace(".", "-").replace("/", "-")):
        if x in names and t not in ("FB", "GOLD", "B", "RE", "FI", "PARA", "DOC", "CBS", "BK", "PX", "SQ", "ADS", "ETE"):
            return x
    x = RENAMED.get(t, "")
    return x if x in names else ""


def key(s):
    s = re.sub(r"\(.*", "", s.lower())
    return [w for w in re.findall(r"[a-z0-9]+", s) if w not in ("the", "inc", "corp", "corporation", "company", "co", "plc", "ltd", "group", "class", "common", "stock", "new", "of", "and", "holdings", "holding", "i", "a", "s")]


def alike(reported, listed):
    a, b = "".join(key(reported)), "".join(key(listed))
    return a[:4] == b[:4] or bool(set(w for w in key(reported) if len(w) > 3) & set(w for w in key(listed) if len(w) > 3))


def main(trades_csv, symbols_csv, folder, out_csv):
    names = {r["symbol"]: r["name"] for r in csv.DictReader(open(symbols_csv))}
    left, seen, odd = Counter(), {}, defaultdict(Counter)
    for r in csv.DictReader(open(trades_csv)):
        if r["side"] not in "PS": left["exchange"] += 1; continue
        name = r["asset"]
        if r["kind"] not in ("ST", "") or re.search(r"\d%|\bdue\b|\bnotes?\b|\bbonds?\b|\bputs?\b|\bcalls?\b|option|treasury|preferred|\bPFD\b|perp|warrant", name, re.I): left["not shares"] += 1; continue
        if re.search(FUND, name, re.I): left["fund"] += 1; continue
        if not r["ticker"]: left["no symbol"] += 1; continue
        if re.search(r"dividend re-?invest|\bDRIP\b", r["note"] + name, re.I): left["dividend reinvestment"] += 1; continue
        if not date(2012, 1, 1) <= date.fromisoformat(r["day"]) <= date.fromisoformat(r["filed"]): left["impossible date"] += 1; continue
        s = symbol(r["ticker"], names, name)
        if s and re.search(FUND, names[s], re.I) and not re.search(r"trust|reit", name, re.I): left["fund"] += 1; continue
        if s and not alike(name, names[s]):
            odd[r["ticker"], s, names[s][:40]][name[:40]] += 1
        k = (r["bioguide"], r["ticker"], r["day"], r["side"])
        if k in seen:
            left["same day repeat"] += 1
            seen[k]["dollars"] += (float(r["low"] or 0) + float(r["high"] or r["low"] or 0)) / 2
            seen[k]["filed"] = min(seen[k]["filed"], r["filed"])
            continue
        seen[k] = dict(bioguide=r["bioguide"], member=r["member"], chamber=r["chamber"], day=r["day"], filed=r["filed"], side=r["side"], ticker=r["ticker"], symbol=s,
                       asset=name, dollars=(float(r["low"] or 0) + float(r["high"] or r["low"] or 0)) / 2, listed=names.get(s, ""))
    rows = list(seen.values())
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
    print("left out:", dict(left), "| usable:", len(rows), "| with a price symbol:", sum(bool(r["symbol"]) for r in rows))
    for (t, s, n), c in sorted(odd.items(), key=lambda x: -sum(x[1].values())):
        print(f"ODD {sum(c.values())} {t}->{s} listed '{n}' reported '{c.most_common(1)[0][0]}'")
    folder = Path(folder); folder.mkdir(exist_ok=True)

    def get(s):
        f = folder / f"{s}.csv"
        if f.exists(): return
        part = "prices" if s[0] < "L" else "prices_1"
        r = subprocess.run(["curl", "-sfL", "-m", "60", "--retry", "3", "--retry-delay", "5", f"{BASE}/{part}/1d/{s}.csv"], capture_output=True)
        if r.returncode: print("FAILED", s, r.returncode, flush=True); return
        lines = r.stdout.decode().splitlines()
        h = lines[0].split(","); d, a, c = h.index("datetime"), h.index("Adj Close"), h.index("Close")
        f.write_text("\n".join(f"{x[d][:10]},{x[a]},{x[c]}" for x in (ln.split(",") for ln in lines[1:]) if x[d] >= "2011-12"))
    with ThreadPoolExecutor(8) as ex: list(ex.map(get, sorted({r["symbol"] for r in rows if r["symbol"]} | {"SPY"})))
    print("price files:", len(list(folder.glob("*.csv"))))


if __name__ == "__main__":
    main(*sys.argv[1:])
