"""Read the trade reports saved by collect_trades.py into one row per transaction.

Usage: python3 -I scripts/extract_trades.py REPORT_DIR OUTPUT_CSV
"""
import csv, html, re, subprocess, sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path

ROW = re.compile(r"^(?P<left>.*?)\s+(?P<side>P|S \(partial\)|S|E)\s+(?P<day>\d{1,2}/\d{1,2}/\d{4})\s+(?P<told>\d{1,2}/\d{1,2}/\d{4})\s*(?P<rest>.*)$", re.I)
# fonts lose small capitals, so labels appear as "FILINg STATUS", "F S" and so on
LABEL = re.compile(r"^\s*(F\w*\s+S\w*\s*:|S\w*\s+O\w*\s*:|L\w*\s*:|D\w*\s*:|C\w*\s*:)\s*(.*)$", re.I)
END = re.compile(r"asset type abbreviations|asset class details|initial public offering|^\s*I\s+P\s+O\s*$|^\s*A\s+C\s+D\s*$|certification and", re.I)
HEAD = re.compile(r"^\s*ID\s+Owner|transaction\s+date\s+notification|^\s*type\s+date|gains\s*>|^\s*\$200\?|Filing ID #|^\s*date\s+gains", re.I)
money = lambda s: [int(x.replace(",", "")) for x in re.findall(r"\$\s?([\d,]{3,})", s)]


def house(path):
    text = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True).stdout.decode("utf-8", "replace")
    rows, now, part = [], None, None
    for ln in text.splitlines():
        ln = ln.replace("\x00", " ").replace("\x0c", "")
        if END.search(ln): now = None
        m = ROW.match(ln)
        if m:
            left = m["left"].strip()
            own = re.match(r"(SP|JT|DC)\s+(.*)", left)
            now = dict(owner=own[1] if own else "", asset=own[2] if own else left, side=m["side"].upper()[0], day=m["day"], told=m["told"], amount=m["rest"], note="")
            rows.append(now); part = "asset"; continue
        if now is None or HEAD.search(ln) or not ln.strip() or re.fullmatch(r"\s*[a-gj-n]\s*", ln): continue
        lab = LABEL.match(ln)
        if lab:
            part = "note"; now["note"] += " " + ln.strip(); continue
        if part == "note": now["note"] += " " + ln.strip(); continue
        amount = re.search(r"\s(\$[\d,]{3,}(?: -.*)?)\s*[a-g]?\s*$", ln)
        if amount: now["amount"] += " " + amount[1]; ln = ln[:amount.start()]
        now["asset"] += " " + re.sub(r"\(partial\)", "", ln, flags=re.I).strip()
    for r in rows:
        kind = re.findall(r"\[([A-Z]{2})\]", r["asset"], re.I)
        r["kind"] = kind[-1].upper() if kind else ""
        t = re.findall(r"\(([A-Z][A-Z.\-/ ]{0,6})\)", r["asset"], re.I)
        r["ticker"] = t[-1].upper().replace(" ", "") if t else ""
    return rows


def senate(path):
    s, rows = path.read_text(errors="replace"), []
    for tr in re.findall(r"<tr>(.*?)</tr>", s, re.S):
        c = [re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", td))).strip() for td in re.findall(r"<td[^>]*>(.*?)</td>", tr, re.S)]
        if len(c) < 8: continue
        rows.append(dict(owner=c[2], asset=c[4], side={"Pu": "P", "Sa": "S"}.get(c[6][:2], "E"), day=c[1], told="", amount=c[7], note=c[8] if len(c) > 8 else "",
                         kind={"Stock": "ST"}.get(c[5], c[5]), ticker="" if c[3] == "--" else c[3].split()[0].upper()))
        if not rows[-1]["ticker"] and rows[-1]["kind"] == "ST":  # early reports have the symbol in the name: "GS-The Goldman...", "WMT", "Corning Inc (GLW)"
            m = re.match(r"([A-Z]{1,5}(?:\.[AB])?)(?: ?- ?\S.*)?$", c[4]) or re.search(r"\(([A-Z]{1,5}(?:\.[AB])?)\)", c[4])
            if m: rows[-1]["ticker"] = m[1]
    return rows


def main(folder, out):
    folder, stats, rows = Path(folder), Counter(), []
    reports = [r for r in csv.DictReader(open(folder / "trade_reports.csv"))]

    def read(r):
        f = folder / f'{r["id"]}.{"pdf" if r["chamber"] == "House" else "html"}'
        return r, (house if r["chamber"] == "House" else senate)(f) if f.exists() else None
    with ThreadPoolExecutor(4) as ex: done = list(ex.map(read, reports))
    for r, got in done:
        stats["paper" if r["paper"] == "1" else "not saved" if got is None else "no transactions read" if not got else "read"] += 1
        if got == []: print("EMPTY", r["member"], r["filed"], r["id"])
        for t in got or []:
            try: d = datetime.strptime(t["day"], "%m/%d/%Y").date()
            except ValueError: stats["bad date"] += 1; continue
            v = money(t["amount"]) or money(t["note"][:0])
            filed = datetime.strptime(r["filed"], "%m/%d/%Y").date()
            rows.append(dict(bioguide=r["bioguide"], member=r["member"], chamber=r["chamber"], id=r["id"], filed=filed, day=d, side=t["side"], ticker=t["ticker"], kind=t["kind"],
                             asset=re.sub(r"\s+", " ", t["asset"])[:160], low=min(v[:2]) if v else "", high=max(v[:2]) if len(v) > 1 else "", owner=t["owner"], note=re.sub(r"\s+", " ", t["note"])[:200]))
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0])); w.writeheader(); w.writerows(rows)
    print(dict(stats), len(rows), "transactions")
    print("sides", Counter(r["side"] for r in rows), "| kinds", Counter(r["kind"] for r in rows).most_common(14))
    print("no symbol", Counter(r["kind"] for r in rows if not r["ticker"]).most_common(8), "| no amount", sum(r["low"] == "" for r in rows),
          "| day after filing", sum(r["day"] > r["filed"] for r in rows), "| before 2012", sum(r["day"].year < 2012 for r in rows))


if __name__ == "__main__":
    main(*sys.argv[1:])
