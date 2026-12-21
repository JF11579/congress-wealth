"""Download every yearly disclosure (and amendment) for the pilot members.

Usage: python3 scripts/collect_years.py HOUSE_INDEX_DIR OUTPUT_DIR
HOUSE_INDEX_DIR holds the House Clerk's yearly index files, 2008.zip onward.
Files already downloaded are skipped. Writes OUTPUT_DIR/manifest.csv.

The Senate site requires agreeing to its terms of use. The project owner accepted
them on 2026-12-21; anyone else must read and accept them first.
Year in the manifest = the calendar year the report describes.
"""
import csv, io, json, re, subprocess, sys, time, zipfile
from pathlib import Path

HOUSE = [("Castor", "Kathy", "FL"), ("Evans", "Dwight", "PA"), ("Suozzi", "T", "NY"), ("Harder", "Josh", "CA"),
         ("Fletcher", "Eliz", "TX"), ("DesJarlais", "S", "TN"), ("Moolenaar", "J", "MI"), ("Davidson", "Warren", "OH"),
         ("Clyde", "Andrew", "GA"), ("Yakym", "R", "IN"), ("Baldwin", "T", "WI"), ("Rosen", "J", "NV"),
         ("Kim", "And", "NJ"), ("Lummis", "C", "WY"), ("Cotton", "T", "AR")]
SENATE = [("Baldwin", "Tammy"), ("Rosen", "Jac"), ("Smith", "Tina"), ("Kim", "Andy"), ("Kelly", "Mark"),
          ("Lummis", "Cynthia"), ("Cotton", "T"), ("Ernst", "Joni"), ("Hawley", "Josh"), ("Tuberville", "T")]
KINDS = {"O": "annual", "A": "amendment", "H": "newmember", "C": "candidate", "T": "termination"}
EFD = "https://efdsearch.senate.gov"


def curl(*a, jar=None):
    j = ["-b", jar, "-c", jar] if jar else []
    return subprocess.run(["curl", "-sS", "-f", "-L", "-m", "60", "--retry", "3", *j, *a], capture_output=True, check=True).stdout


def main(idx, out):
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    rows = []
    for z in sorted(Path(idx).glob("*.zip")):
        zf = zipfile.ZipFile(z)
        txt = zf.read(next(n for n in zf.namelist() if n.lower().endswith(".txt"))).decode("utf-8-sig", "replace")
        for r in csv.DictReader(io.StringIO(txt), delimiter="\t", quoting=csv.QUOTE_NONE):
            for last, first, st in HOUSE:
                if (r["Last"].strip().lower() == last.lower() and r["First"].strip().lower().startswith(first.lower())
                        and r["StateDst"].startswith(st) and r["FilingType"] in KINDS):
                    filed, k = r["FilingDate"], KINDS[r["FilingType"]]
                    # the index labels early annual reports by filing year, so use the year before filing
                    year = int(filed[-4:]) - 1 if k == "annual" else int(r["Year"])
                    rows.append(dict(member=last, year=year, kind=k, filed=filed, id=r["DocID"], chamber="House",
                                     url=f"https://disclosures-clerk.house.gov/public_disc/financial-pdfs/{z.stem}/{r['DocID']}.pdf"))
    jar = str(out / "cookies.txt")
    tok = lambda h: re.search(r'name="csrfmiddlewaretoken" value="([^"]+)"', h).group(1)
    h = curl(EFD + "/search/home/", jar=jar).decode()
    h = curl("-e", EFD + "/search/home/", "--data-urlencode", "csrfmiddlewaretoken=" + tok(h),
             "--data-urlencode", "prohibition_agreement=1", EFD + "/search/home/", jar=jar).decode()
    t = tok(h)
    for last, first in SENATE:
        q = dict(start="0", length="100", draw="1", report_types="[7]", filer_types="[]", submitted_start_date="01/01/2012 00:00:00",
                 submitted_end_date="", candidate_state="", senator_state="", office_id="", first_name="", last_name=last, csrfmiddlewaretoken=t)
        a = [x for k, v in q.items() for x in ("--data-urlencode", f"{k}={v}")]
        for f, l, office, link, filed in json.loads(curl("-e", EFD + "/search/", *a, EFD + "/search/report/data/", jar=jar))["data"]:
            if l.lower().split(",")[0] != last.lower() or not f.lower().startswith(first.lower()):
                continue
            path, title = re.search(r'href="([^"]+)"[^>]*>(.*?)</a>', link, re.S).groups()
            m = re.search(r"CY (\d{4})", title)
            kind = "amendment" if "Amendment" in title else "candidate" if "Candidate" in title else "annual"
            rows.append(dict(member=last, year=int(m.group(1)) if m else "", kind=kind, filed=filed, chamber="Senate",
                             id=path.strip("/").split("/")[-1][:8], url=EFD + path))
        time.sleep(1)
    for r in rows:
        r["file"] = f"{r['member'].lower()}_{r['year'] or 'x'}_{r['kind']}_{r['id']}." + ("pdf" if r["chamber"] == "House" else "html")
        p = out / r["file"]
        if not p.exists():
            try:
                p.write_bytes(curl(r["url"], jar=jar if r["chamber"] == "Senate" else None))
            except subprocess.CalledProcessError as e:
                r["file"] = ""; print("FAILED", r["url"], e.stderr.decode()[:100])
            time.sleep(0.5 if r["chamber"] == "House" else 3)  # the Senate site refuses faster requests
    with open(out / "manifest.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, ["member", "year", "kind", "filed", "chamber", "id", "file", "url"], lineterminator="\n")
        w.writeheader(); w.writerows(sorted(rows, key=lambda r: (r["member"], str(r["year"]), r["filed"][-4:] + r["filed"][:5])))
    print(len(rows), "reports listed,", sum(bool(r["file"]) for r in rows), "saved")


if __name__ == "__main__":
    main(*sys.argv[1:])
