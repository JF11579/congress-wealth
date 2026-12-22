"""Download the first and last readable yearly report of each member in the larger comparison.

Usage: python3 scripts/collect_cohort.py COHORT_CSV HOUSE_INDEX_DIR OUTPUT_DIR [all]
Works on trial = 1 rows unless "all" is given. Files already saved are skipped.
Writes OUTPUT_DIR/reports.csv, one row per member and end (first / last).

First = earliest year-end report covering the year before entry up to two years after it.
Last  = latest year-end report, no more than two years before leaving (or before 2025).
For a given year the last version filed wins (amendments are complete refilings).
Scanned paper forms can't be read: the nearest readable year in the window is used, and
"paper_skipped" lists what was passed over. No readable report in the window = status "paper"/"none".

The Senate site requires agreeing to its terms of use. The project owner accepted
them on 2026-12-21; anyone else must read and accept them first.
"""
import csv, io, json, re, subprocess, sys, time, unicodedata, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from collect_years import EFD, curl

GONE = {"fb1c6683", "0378dd2a"}  # still listed by the Senate site, but the page no longer opens (McSally 2019, 2018)
# names used on the filings that the member list doesn't have
FILED_AS = {"B001305": ["Theodore"], "C001098": ["Rafael"], "H000601": ["William"], "O000174": ["Thomas"], "R000605": ["M"], "T000278": ["Thomas"]}
HOUSE_LAST = {"H001091": "Arenholz"}
norm = lambda s: re.sub("[^a-z]", "", unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower())
day = lambda d: (int(d.split("/")[2]), int(d.split("/")[0]), int(d.split("/")[1]))


def house(people, idx):
    by = defaultdict(list)
    for p in people:
        for d in p["districts"].split(): by[d].append(p)
    got = defaultdict(list)
    for z in sorted(Path(idx).glob("*.zip")):
        zf = zipfile.ZipFile(z)
        txt = zf.read(next(n for n in zf.namelist() if n.lower().endswith(".txt"))).decode("utf-8-sig", "replace")
        for r in csv.DictReader(io.StringIO(txt), delimiter="\t", quoting=csv.QUOTE_NONE):
            if r["FilingType"] not in ("O", "A"): continue
            for p in by.get(r["StateDst"].strip(), []):
                a, b = norm(p["last"]), norm(r["Last"])
                if not (a == b or norm(HOUSE_LAST.get(p["bioguide"], "-")) == b or (min(len(a), len(b)) > 4 and (a in b or b in a))): continue
                year = int(r["FilingDate"][-4:]) - 1 if r["FilingType"] == "O" else int(r["Year"])
                got[p["bioguide"]].append(dict(chamber="House", year=year, kind="annual" if r["FilingType"] == "O" else "amendment",
                    filed=r["FilingDate"], id=r["DocID"], paper=not re.fullmatch(r"10\d{6}", r["DocID"]),
                    url=f"https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{z.stem}/{r['DocID']}.pdf"))
    return got


def agree(jar):
    """Accept the Senate site's terms (see above); returns the token its search needs."""
    tok = lambda h: re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', h).group(1)
    h = curl(EFD + "/search/home/", jar=jar).decode()
    return tok(curl("-e", EFD + "/search/home/", "--data-urlencode", "csrfmiddlewaretoken=" + tok(h),
                    "--data-urlencode", "prohibition_agreement=1", EFD + "/search/home/", jar=jar).decode())


def senate(people, jar):
    got = defaultdict(list)
    people = [p for p in people if p["senate_start"]]
    if not people: return got
    t = agree(jar)
    for p in people:
        time.sleep(3)  # the Senate site refuses faster requests
        q = dict(start="0", length="100", draw="1", report_types="[7]", filer_types="[]", submitted_start_date="01/01/2012 00:00:00",
                 submitted_end_date="", candidate_state="", senator_state="", office_id="", first_name="", last_name=p["last"], csrfmiddlewaretoken=t)
        a = [x for k, v in q.items() for x in ("--data-urlencode", f"{k}={v}")]
        names = {norm(x)[:3] for x in (p["first"], p["nickname"], *FILED_AS.get(p["bioguide"], []))} - {""}
        for f, l, office, link, filed in json.loads(curl("-e", EFD + "/search/", *a, EFD + "/search/report/data/", jar=jar))["data"]:
            if norm(p["last"]) not in norm(l) or not names & {norm(x)[:3] for x in f.split()}: continue
            path, title = re.search(r'href="([^"]+)"[^>]*>(.*?)</a>', link, re.S).groups()
            m = re.search(r"CY (\d{4})", title)
            if "Candidate" in title or path.strip("/").split("/")[-1][:8] in GONE: continue
            # paper reports carry no year in the title: use the year before filing
            got[p["bioguide"]].append(dict(chamber="Senate", year=int(m.group(1)) if m else int(filed[-4:]) - 1,
                kind="amendment" if "Amendment" in title else "annual", filed=filed, id=path.strip("/").split("/")[-1][:8],
                paper="/paper/" in path, url=EFD + path))
    return got


def choose(p, reps):
    y0, leave = int(p["start"][:4]), 2025 if p["current"] == "1" else int(p["end"][:4]) - 1
    # an amendment with no yearly report for the same year corrects a campaign or new-member form
    yearly = {(x["chamber"], x["year"]) for x in reps if x["kind"] == "annual"}
    reps = [x for x in reps if (x["chamber"], x["year"]) in yearly]
    out = []
    for end, lo, hi in (("first", y0 - 1, y0 + 2), ("last", leave - 2, leave)):
        r = sorted((x for x in reps if lo <= x["year"] <= hi), key=lambda x: (x["year"], day(x["filed"])))
        ok = [x for x in r if not x["paper"]]
        row = dict(bioguide=p["bioguide"], member=p["last"], party=p["party"], state=p["state"], end=end)
        if ok:
            y = (min if end == "first" else max)(x["year"] for x in ok)
            best = [x for x in ok if x["year"] == y][-1]
            skip = [x for x in r if x["paper"] and (x["year"] < y or (x["year"] == y and day(x["filed"]) > day(best["filed"])) if end == "first" else x["year"] > y or (x["year"] == y and day(x["filed"]) > day(best["filed"])))]
            row.update({k: best[k] for k in ("chamber", "year", "kind", "filed", "id", "url")}, status="readable",
                       versions=sum(x["year"] == y for x in r), paper_skipped=" ".join(f'{x["year"]}:{x["id"]}' for x in skip))
            prev = [x for x in ok if x["year"] == y][-2:-1]  # kept to check that the amendment is complete
            row["previous_url"] = prev[0]["url"] if prev else ""
            row["file"] = f'{p["bioguide"]}_{norm(p["last"])}_{end}_{y}.' + ("pdf" if best["chamber"] == "House" else "html")
        else:
            row.update(status="paper" if r else "none", paper_skipped=" ".join(f'{x["year"]}:{x["id"]}' for x in r))
        out.append(row)
    if out[0].get("year") and out[1].get("year") and out[1]["year"] - out[0]["year"] < 2: out[1]["status"] = "too close"
    return out


def main(cohort, idx, out, which="trial"):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    people = [p for p in csv.DictReader(open(cohort, encoding="utf-8")) if which == "all" or p["trial"] == "1"]
    jar = str(out.parent / "efd_cookies.txt")
    cache = out.parent / f"senate_list_{which}.json"  # delete to search the Senate site again
    if not cache.exists(): cache.write_text(json.dumps(senate(people, jar)))
    h, s = house(people, idx), defaultdict(list, json.loads(cache.read_text()))
    rows = [r for p in people for r in choose(p, h[p["bioguide"]] + s[p["bioguide"]])]

    prevdir = out.parent / "previous"; prevdir.mkdir(exist_ok=True)
    def get(r):
        fetch(r, out / r["file"], r["url"])
        if r["previous_url"]: fetch(r, prevdir / r["file"], r["previous_url"])

    def fetch(r, f, url):
        if f.exists(): return
        try:
            body = curl(url, jar=jar if r["chamber"] == "Senate" else None)
            if r["chamber"] == "Senate" and b"Part 3" not in body:  # an expired report bounces to the search page
                r["status"] = "page gone"; print("PAGE GONE", url); return
            f.write_bytes(body)
        except subprocess.CalledProcessError as e:
            r["status"] = "download failed"; print("FAILED", url, e.stderr.decode()[:100])
        time.sleep(1 if r["chamber"] == "House" else 3)
    todo = [r for r in rows if r.get("file")]
    if any(r["chamber"] == "Senate" and not (out / r["file"]).exists() for r in todo): agree(jar)
    with ThreadPoolExecutor(3) as ex: list(ex.map(get, [r for r in todo if r["chamber"] == "House"]))
    for r in todo:
        if r["chamber"] == "Senate": get(r)
    cols = ["bioguide", "member", "party", "state", "end", "status", "chamber", "year", "kind", "filed", "id", "versions", "paper_skipped", "file", "url", "previous_url"]
    with open(out / "reports.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, cols, lineterminator="\n", restval=""); w.writeheader(); w.writerows(rows)
    for r in rows:
        if r["status"] != "readable" or r["paper_skipped"]: print(r["member"], r["state"], r["end"], r["status"], r.get("year", ""), "| skipped paper:", r["paper_skipped"])
    print(len(people), "members;", sum(r["status"] == "readable" for r in rows), "readable reports of", len(rows))


if __name__ == "__main__":
    main(*sys.argv[1:])
