"""Classify extracted lines and total them per member.

Usage: python3 scripts/build_summary.py EXTRACT_DIR OUTPUT_DIR
EXTRACT_DIR holds the CSVs from extract_filings.py plus scans_transcribed.csv
(six scanned filings typed in by eye, same columns).

Rules
- Range values: low, midpoint, high. "None (or less than $1,001)" = 0 / 0 / 1,000.
- "Spouse/DC Over $1,000,000" counts as exactly $1,000,000 (true value unknown, flagged).
- Undetermined / unascertainable values (mostly pensions) are left out and flagged.
- Homes are not reported consistently, so homes AND home loans are left out. A loan
  described only as "Mortgage" counts only if listed in COUNT_LOAN.
- Loan guarantees and vehicle loans are left out.
- 2025 income excludes money earned inside retirement accounts and fees paid to charity.
"""
import csv, re, sys
from collections import defaultdict
from pathlib import Path

USE = {  # member: (chamber, party, state, early filing, year its values describe, 2025 filing)
    "Castor": ("House", "D", "FL", "scan_castor", 2007, "castor_latest"),
    "Evans": ("House", "D", "PA", "evans_first_amend", 2015, "evans_latest"),
    "Suozzi": ("House", "D", "NY", "suozzi_2016_amend_filed2022", 2016, "suozzi_latest"),
    "Harder": ("House", "D", "CA", "harder_first", 2018, "harder_latest"),
    "Fletcher": ("House", "D", "TX", "fletcher_2018_amend_b", 2019, "fletcher_latest"),
    "DesJarlais": ("House", "R", "TN", "scan_desjarlais", 2010, "desjarlais_latest"),
    "Moolenaar": ("House", "R", "MI", "scan_moolenaar", 2014, "moolenaar_latest"),
    "Davidson": ("House", "R", "OH", "davidson_2016_amend_b", 2016, "davidson_latest"),
    "Clyde": ("House", "R", "GA", "clyde_first", 2020, "clyde_latest"),
    "Yakym": ("House", "R", "IN", "yakym_2022_amend_filed2026", 2022, "yakym_latest"),
    "Baldwin": ("Senate", "D", "WI", "scan_baldwin", 2007, "baldwin_latest"),
    "Rosen": ("Senate", "D", "NV", "rosen_first", 2016, "rosen_latest"),
    "Smith": ("Senate", "D", "MN", "smith_first_amend1", 2018, "smith_latest"),
    "Kim": ("Senate", "D", "NJ", "kim_first", 2018, "kim_latest"),
    "Kelly": ("Senate", "D", "AZ", "kelly_first_amend1_filed2021", 2020, "kelly_latest"),
    "Lummis": ("Senate", "R", "WY", "scan_lummis", 2008, "lummis_latest"),
    "Cotton": ("Senate", "R", "AR", "scan_cotton", 2012, "cotton_latest"),
    "Ernst": ("Senate", "R", "IA", "ernst_first_amend1", 2014, "ernst_latest"),
    "Hawley": ("Senate", "R", "MO", "hawley_first_amend2", 2018, "hawley_latest"),
    "Tuberville": ("Senate", "R", "AL", "tuberville_first", 2020, "tuberville_latest"),
}
ASSETS = ["Cash", "Stocks, bonds and funds", "Retirement accounts", "Real estate", "Private business", "Trusts, insurance and other"]
INCOME = ["Federal salary", "Investments", "Rent and business", "Books and royalties", "Pensions and other jobs"]
SALARY = 174000
HOMES = [("evans", r"cardeza"), ("yakym", r"^residence"),  # (member, asset name): their own homes
         ("kim", r"^rental")]  # a house let in 2021-22; two loans listed, no way to tell which is on it
COUNT_LOAN = [("lummis", r"pinnacle bank|farm credit")]  # generic "Mortgage", but ranch lenders and listed ranch land
FIX = [  # (text in account+name, category): where the filer's own code misleads
    (r"structured capital", "Retirement accounts"),  # Kim's annuity: listed as a retirement plan in 2025
    (r"ACV Auctions", "Stocks, bonds and funds"),
    (r"Clyde Armory|Medical Arts Plaza|HCDC Holdings|Integral|Payment pursuant", "Private business"),
    (r"R&E LLC|WMD Fund|SGC Comm|Equipoise|Commercial lot|BP Real Estate|HCDC Realty|KEPWRS|Naples Vander|RUVO Realty|Lummis Livestock|Laramie River Ranch|Old Horse", "Real estate"),
    (r"mineral rights|in minerals|Health Savings|Qualified Blind Trust|Loans to Campaign|Domain Names", "Trusts, insurance and other"),
]


def category(r):
    name = re.sub(r"Filer comment:.*", "", r["name"])  # comments often mention other accounts
    text, typ = re.sub(r"Filer comment: Account transferred[^{]*", "", r["account"]) + " " + name, r["type"]
    if re.search(r"Individual Retirement Account|Roth IRA", text):
        return "Retirement accounts"
    for pat, cat in FIX:
        if re.search(pat, text, re.I):
            return cat
    if typ == "ST" and not re.search(r"\bIRA\b|401|529|UTMA|retirement", text, re.I) and not r["income_type"].startswith("Tax-Deferred"):
        return "Stocks, bonds and funds"
    joint = r["owner"] in ("JT", "Joint")  # retirement accounts cannot be joint: a "joint retirement" label is ordinary investing
    if not joint and (re.search(r"\bIRA\b|401\W?\(?k|403\(?b|\b457\b|\bSEP\b|rollover|pension|cash balance|TIAA|"
                                r"retirement (account|plan|system)|deferred comp|Retirement Plans|Defined (Benefit|Contribution)|"
                                r"^Retirement\b|annuity.*IRA", text + " " + typ, re.I) or typ in ("IH", "4K", "PE", "DB", "401k")):
        return "Retirement accounts"
    if typ in ("WU", "5F", "Annuity", "MO", "Trust", "VA") or re.search(
            r"529|college savings|life ins|annuity|\bAZL|structured capital|UTMA|Education|Life Insurance", text + " " + typ, re.I):
        return "Trusts, insurance and other"
    if r["income_type"].startswith("Tax-Deferred"):
        return "Retirement accounts" if "Trust" not in text else "Trusts, insurance and other"
    if typ == "RP" or re.match(r"Real Estate|Farm", typ) or re.search(r"Farmland", text):
        return "Real estate"
    if typ in ("OL", "PS", "HE") or re.search(r"Business Entity|Non-Public|Investment Fund (Private|Hedge)", typ) or r["account"] == "Business Investments":
        return "Private business"
    if re.search(r"\bETF\b|SPDR", text):
        return "Stocks, bonds and funds"
    if typ in ("BA", "Bank Deposit") or re.search(r"money market|money mkt|bank account|checking|savings acc|savings\b(?!.*(plan|annuity))|^\s*CD |credit union|insured cash|^\s*cash|> cash", text, re.I):
        return "Cash"
    if typ in ("OT", "Other", "Trust General Trust"):
        return "Trusts, insurance and other"
    return "Stocks, bonds and funds"


def money(s):
    return [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+(?:\.\d+)?)", s)]


def triple(s):
    """Text range -> (low, mid, high) or None if unknown."""
    if re.match(r"None", s):
        return (0, 0, 1000) if "1,001" in s else (0, 0, 0)
    m = re.search(r"Other \$([\d,.]+)", s)
    if m:  # an exact "Other" amount, sometimes on top of a range
        v = float(m.group(1).replace(",", ""))
        rest = triple(s[:m.start()].strip()) if s[:m.start()].strip() else None
        return tuple(v + x for x in (rest or (0, 0, 0)))
    n = money(s)
    if not n or s.startswith(">"):
        return None
    if re.search("over", s, re.I) or len(n) == 1:
        return n[0], n[0], n[0]
    return n[0], (n[0] + n[1]) / 2, n[1]


def count_debt(r):
    t = r["type"].lower()
    if "guarant" in t: return False, "loan guarantee"
    if re.search(r"minivan|vehicle|auto loan", t) or "camper" in r["notes"].lower(): return False, "vehicle loan"
    if any(f in r["filing"] and re.search(k, r["name"], re.I) for f, k in COUNT_LOAN): return True, ""
    if re.search(r"residence|reidence|home|heloc|co-op|galveston", t) or t.strip() in ("mortgage", "mortgage loan"): return False, "home loan"
    return True, ""


def load(src):
    rows = defaultdict(list)
    for f in sorted(Path(src).glob("*.csv")):
        for r in csv.DictReader(open(f, encoding="utf-8")):
            rows[r["filing"]].append(r)
    return rows


def net_worth(rows, filing):
    """-> ({category: (low, mid, high)}, [(row, category, counted, reason)]); debts are negative."""
    tot, lines = defaultdict(lambda: [0, 0, 0]), []
    for r in rows:
        if r["kind"] == "earned" or r["value_raw"] == "--":
            continue
        cat, counted, why = "Debts", True, ""
        if r["kind"] == "debt":
            counted, why = count_debt(r)
        else:
            cat = category(r)
            if any(f in filing and re.search(k, r["name"].strip(), re.I) for f, k in HOMES):
                counted, why = False, "home"
        v = triple(r["value_raw"])
        if v is None:
            counted, why = False, "value not stated"
        if "Over $1,000,000" in r["value_raw"]:
            why = "open-ended: counted as $1,000,000"
        if counted:
            sign = -1 if cat == "Debts" else 1
            tot[cat] = [a + sign * b for a, b in zip(tot[cat], v)]
        lines.append((r, cat, counted, why))
    return tot, lines


def summarise(tot):
    row = {c: round(tot[c][1]) for c in ASSETS + ["Debts"]}
    row["net_mid"] = round(sum(tot[c][1] for c in ASSETS + ["Debts"]))
    row["net_low"] = round(sum(tot[c][0] for c in ASSETS) + tot["Debts"][2])  # smallest assets, largest debts
    row["net_high"] = round(sum(tot[c][2] for c in ASSETS) + tot["Debts"][0])
    return row


def outside_income(rows):
    """-> ({category: (low, mid, high)}, [sources with no amount]); federal salary not included."""
    inc, unknown = defaultdict(lambda: [0, 0, 0]), []
    earned = [r for r in rows if r["kind"] == "earned"]
    for r in rows:
        if r["kind"] == "debt":
            continue
        if r["kind"] == "asset":
            cat, it = category(r), r["income_type"]
            v = triple(r["income_raw"]) if r["income_raw"] else None
            if v is None: continue
            if re.search("pension", it, re.I):
                if any("Pension" in e["type"] for e in earned): continue  # listed twice in the filing
                ic = "Pensions and other jobs"
            elif cat == "Retirement accounts": continue
            elif cat in ("Real estate", "Private business") or re.search("rent|business", it, re.I): ic = "Rent and business"
            elif re.search("royalt", it, re.I): ic = "Books and royalties"
            else: ic = "Investments"
        else:
            if r["owner"] == "A Charity": continue
            if re.search(r"house of representatives|u\.?s\.? senate", r["name"], re.I): continue  # the federal salary itself
            if re.search(r"(ira|retirement|401|rollover).*distribution|distribution.*(ira|retirement|401|rollover)", r["type"], re.I):
                continue  # moving or drawing down own savings
            if "Member Draw (Royalties" in r["type"]: continue  # same royalties, passed on by own company
            v = triple(r["income_raw"])
            if v is None:
                unknown.append(f'{r["name"]} ({r["type"]})'); continue
            ic = ("Books and royalties" if re.search("royalt|advance", r["type"], re.I) else
                  "Rent and business" if "Draw" in r["type"] else "Pensions and other jobs")
        inc[ic] = [a + b for a, b in zip(inc[ic], v)]
    return inc, unknown


def main(src, out):
    rows = load(src)
    wealth, income, detail, flags = [], [], [], []
    for who, (ch, party, st, early, year, late) in USE.items():
        for when, filing, yr in (("early", early, year), ("2025", late, 2025)):
            tot, lines = net_worth(rows[filing], filing)
            for r, cat, counted, why in lines:
                detail.append(dict(member=who, when=when, year=yr, category=cat, counted=counted, reason=why,
                                   account=r["account"], name=r["name"], type=r["type"], owner=r["owner"], value=r["value_raw"],
                                   income=r["income_raw"], source_filing=filing))
                if why:
                    flags.append((who, when, why, r["name"][:60], r["type"][:60], r["value_raw"]))
            row = dict(member=who, chamber=ch, party=party, state=st, when=when, year=yr)
            row.update(summarise(tot))
            wealth.append(row)
        inc, unknown = outside_income(rows[late])
        inc["Federal salary"] = [SALARY] * 3
        row = dict(member=who, chamber=ch, party=party, state=st)
        row.update({c: round(inc[c][1]) for c in INCOME})
        for i, n in enumerate(("total_low", "total_mid", "total_high")):
            row[n] = round(sum(inc[c][i] for c in INCOME))
        row["amount_not_disclosed"] = "; ".join(unknown)
        income.append(row)
    for name, data in (("pilot_net_worth", wealth), ("pilot_income_2025", income), ("pilot_lines_classified", detail)):
        with open(Path(out) / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, list(data[0]), lineterminator="\n"); w.writeheader(); w.writerows(data)
    for r in wealth:
        print(f'{r["member"]:11}{r["when"]:6}{r["year"]} ' + " ".join(f'{r[c]/1e3:8.0f}' for c in ASSETS + ["Debts"]) +
              f' | {r["net_low"]/1e3:8.0f} {r["net_mid"]/1e3:8.0f} {r["net_high"]/1e3:8.0f}')
    print()
    for r in income:
        print(f'{r["member"]:11}' + " ".join(f'{r[c]:9}' for c in INCOME) + f' | {r["total_low"]} {r["total_mid"]} {r["total_high"]} | {r["amount_not_disclosed"][:90]}')
    print("\nLEFT OUT OR FLAGGED"); [print(" ", *f, sep=" | ") for f in flags]


if __name__ == "__main__":
    main(*sys.argv[1:])
