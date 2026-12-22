"""Download the trade reports (periodic transaction reports) of everyone in the cohort.

Usage: python3 -B scripts/collect_trades.py COHORT_CSV HOUSE_INDEX_DIR OUTPUT_DIR
Files already saved are skipped. Writes OUTPUT_DIR/trade_reports.csv, one row per report, paper ones included (not downloaded).
The Senate site requires agreeing to its terms of use: see collect_cohort.py.
"""
import csv, io, json, re, subprocess, sys, time, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from collect_cohort import FILED_AS, HOUSE_LAST, agree, norm
from collect_years import EFD, curl

# same last name and district as someone in the cohort, but another person
OTHERS = {("Delaney", "april"), ("Dingell", "john"), ("Fitzpatrick", "michael"), ("Rooney", "thomas"), ("Collins", "michael"), ("Maloney", "carolyn")}


def house(people, idx):
    by, out, seen = defaultdict(list), [], set()
    for p in people:
        for d in p["districts"].split(): by[d].append(p)
    for z in sorted(Path(idx).glob("*.zip")):
        zf = zipfile.ZipFile(z)
        txt = zf.read(next(n for n in zf.namelist() if n.lower().endswith(".txt"))).decode("utf-8-sig", "replace")
        for r in csv.DictReader(io.StringIO(txt), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["FilingType"] != "P" or r["DocID"] in seen: continue
            for p in by.get(r["StateDst"].strip(), []):
                a, b = norm(p["last"]), norm(r["Last"])
                if not (a == b or norm(HOUSE_LAST.get(p["bioguide"], "-")) == b or (min(len(a), len(b)) > 4 and (a in b or b in a))): continue
                if (p["last"], norm(r["First"].split()[0]) if r["First"].split() else "") in OTHERS: continue
                seen.add(r["DocID"])
                out.append(dict(bioguide=p["bioguide"], member=p["last"], chamber="House", filed=r["FilingDate"], id=r["DocID"], name=f'{r["First"]} {r["Last"]}',
                    paper=int(not re.fullmatch(r"2\d{7}", r["DocID"])), url=f"https://disclosures-clerk.house.gov/public_disc/ptr-pdfs/{z.stem}/{r['DocID']}.pdf"))
    return out


def senate(people, jar):
    out, t = [], agree(jar)
    for p in people:
        if not p["senate_start"]: continue
        start, names = 0, {norm(x)[:3] for x in (p["first"], p["nickname"], *FILED_AS.get(p["bioguide"], []))} - {""}
        while True:
            time.sleep(3)
            q = dict(start=str(start), length="100", draw="1", report_types="[11]", filer_types="[]", submitted_start_date="01/01/2012 00:00:00",
                     submitted_end_date="", candidate_state="", senator_state="", office_id="", first_name="", last_name=p["last"], csrfmiddlewaretoken=t)
            a = [x for k, v in q.items() for x in ("--data-urlencode", f"{k}={v}")]
            data = json.loads(curl("-e", EFD + "/search/", *a, EFD + "/search/report/data/", jar=jar))["data"]
            for f, l, office, link, filed in data:
                if norm(p["last"]) not in norm(l) or not names & {norm(x)[:3] for x in f.split()}: continue
                path, title = re.search(r'href="([^"]+)"[^>]*>(.*?)</a>', link, re.S).groups()
                out.append(dict(bioguide=p["bioguide"], member=p["last"], chamber="Senate", filed=filed, id=path.strip("/").split("/")[-1], name=f"{f} {l}",
                                paper=int("/paper/" in path), url=EFD + path))
            if len(data) < 100: break
            start += 100
    return out


def main(cohort, idx, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    people, jar = list(csv.DictReader(open(cohort, encoding="utf-8"))), str(out / "cookies.txt")
    h = house(people, idx)
    print("House:", len(h), "reports,", sum(r["paper"] for r in h), "on paper,", len({r["bioguide"] for r in h}), "people", flush=True)

    def get(r):
        f = out / f'{r["id"]}.{"pdf" if r["chamber"] == "House" else "html"}'
        if r["paper"] or f.exists(): return
        try:
            body = curl(r["url"], jar=jar if r["chamber"] == "Senate" else None)
            if r["chamber"] == "House" and body[:4] != b"%PDF" or r["chamber"] == "Senate" and b"Transaction" not in body: raise ValueError("not a report")
            f.write_bytes(body)
        except (subprocess.CalledProcessError, ValueError) as e: print("FAILED", r["url"], str(e)[:80], flush=True)
        time.sleep(1 if r["chamber"] == "House" else 3)

    def upper():
        s = senate(people, jar)
        print("Senate:", len(s), "reports,", sum(r["paper"] for r in s), "on paper,", len({r["bioguide"] for r in s}), "people", flush=True)
        for r in s: get(r)
        return s
    with ThreadPoolExecutor(5) as ex:
        later = ex.submit(upper)
        list(ex.map(get, h))
        s = later.result()
    with open(out / "trade_reports.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(h[0]), lineterminator="\n"); w.writeheader(); w.writerows(h + s)
    print("saved", len(list(out.glob("*.pdf"))), "pdf,", len(list(out.glob("*.html"))), "html")


if __name__ == "__main__":
    main(*sys.argv[1:])
