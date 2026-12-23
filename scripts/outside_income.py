"""Where members' money comes from apart from the federal salary (rules: NOTES.md, 2026-12-23, fixed before any total).

Usage: python3 -B scripts/outside_income.py COHORT_CSV REPORTS_CSV EXTRACT_DIR COHORT_NET_WORTH_CSV SHILLER_CSV OUT_DIR
Writes full350_outside_income.csv (one row per person) and full350_income_lines.csv (every line, sorted, counted or not);
prints the results.
"""
import csv
import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from build_cohort import auto
from build_summary import category, load, triple
from compare_market import market
from reviewed_cohort import REVIEWED

INV, RENT, BIZ, BOOK, TALK, PEN, JOB = SOURCES = ["Investments", "Rent, property and farms", "Own businesses", "Books", "Speeches", "Pensions and Social Security", "Other jobs"]
SALARY = 174_000
OWN_SAVINGS = (r"\bIRAs?\b|roll-?over|\b40[13]\W?\(?[kb]|\b457\b|keogh|minimum distribution|\bRMD\b|TIAA|retirement plan distribution|excess deferral|"
               r"(distribution|retirement).*(financial services|schwab|morgan stanley|goldman sachs|fidelity|empower)|northwestern mutual")
# (file, words in the line, source or None = leave out, why): lines read by hand, where the rules get it wrong
BY_HAND = [
    ("comer_last", r"gamaliel stargazer", BOOK, "book sales through own company"),
    ("murphy_last", r"coastal construction group", BIZ, ""),
    ("manning_last", r"echo street goodco|seven bridges multi", INV, "investment funds"),
]


# plain signs of family money: inherited accounts, irrevocable, family or generation-skipping trusts (a "family trust" can also be a person's own)
FAMILY = r"irrevocable|\binherit|\bGST\b|grandchild trust|\bsons trust|\(mother\)|\bestate of\b|family trust"


def earned(r):
    """-> (source or None, reason) for a line in the earned-income table"""
    t, n, who = r["type"], r["name"], r["owner"]
    text = f"{t} | {n}"
    spouse = who == "Spouse" or re.search(r"spouse|\bspose\b|\bwife\b|husband", text, re.I)
    if who == "A Charity": return None, "paid to charity"
    if re.search(r"dependent|\bchild\b", t, re.I) or who == "Dependent": return None, "dependent child's pay"
    if re.search(r"house of rep|(u\.?s\.?|united states) (senate|house|government)|congressman", text, re.I) and not spouse: return None, "federal salary"
    if re.search(OWN_SAVINGS, text, re.I): return None, "own retirement savings"
    if re.search(r"reimburse", t, re.I): return None, "repaid expenses"
    if re.search(r"Member Draw \(Royalties", t): return None, "listed twice"
    if re.search(r"royalt|advance|\bbooks?\b", t, re.I): return BOOK, ""
    if re.search(r"honorari|speech|speaking|sermon", t, re.I): return TALK, ""
    if re.search(r"pension|retire|social security|disabilit|annuity", t, re.I) or re.search(r"retirement system|pension", n, re.I): return PEN, ""
    if re.search(r"\btrust\b", n, re.I) and re.search("distribution", t, re.I): return INV, ""
    if re.search(r"\brent|farm income|agricultur", t, re.I): return RENT, ""
    if re.search(r"draw|partnership|business|self-employ|profit|sales? |dividend", t, re.I): return BIZ, ""
    if spouse: return None, "spouse's pay"
    return JOB, ""


def held(r, counted, why, pensions):
    """-> (source or None, reason) for the income of an asset"""
    it, text, cat = r["income_type"], f'{r["account"]} {r["name"]}', category(r)
    if why.startswith("already included") or "listed separately" in why: return None, "listed twice"
    if re.search("pension", it, re.I): return (None, "listed twice") if pensions else (PEN, "")
    if cat == "Retirement accounts" or it.startswith("Tax-Deferred"): return None, "inside a retirement account"
    if r["type"] == "IP" or cat != "Real estate" and re.search(r"royalt", it, re.I) and re.search(r"book|publish|author|literary|music", text, re.I): return BOOK, ""
    if cat == "Real estate" or re.search(r"\brent|farm|royalt|working in|mineral|oil|\bgas\b|crop", it, re.I): return RENT, ""
    if r["type"] == "HE" or "Investment Fund" in r["type"]: return INV, ""
    if cat == "Private business" and re.search(r"\brentals?\b|realty|apartment|propert(y|ies)|land invest|real estate", text, re.I): return RENT, ""
    if cat == "Private business": return BIZ, ""
    if cat != "Stocks, bonds and funds" and re.search(r"s-? ?corp|\bLLC\b|business|partnership|net profit", it, re.I): return BIZ, ""
    return INV, ""


def lines_of(rows, f, year):
    out, pensions = [], any(r["kind"] == "earned" and earned(r)[0] == PEN for r in rows)
    for r in rows:
        if r["kind"] == "debt" or not r["income_raw"] and r["kind"] == "asset": continue
        if r["kind"] == "asset":
            c, why = auto(r, year)
            for k, kind, pat, yes, reason in REVIEWED:
                if k in f and kind == "asset" and re.search(pat, f'{r["name"]}\n{r["type"]}\n{r["notes"]}\n{r["value_raw"]}', re.I | re.M): c, why = yes, reason
            src, why = held(r, c, why, pensions)
        else:
            src, why = earned(r)
        for k, pat, s, reason in BY_HAND:
            if k in f and re.search(pat, f'{r["account"]} {r["name"]} {r["type"]} {r["income_type"]} {r["income_raw"]}', re.I): src, why = s, reason
        v = triple(r["income_raw"])
        if src and v is None: src, why = None, "no amount stated"
        out.append(dict(kind=r["kind"], source=src or "", left_out=why if not src else "", account=r["account"], name=r["name"], type=r["type"], owner=r["owner"],
                        income_type=r["income_type"], income=r["income_raw"], low=v[0] if v else "", mid=v[1] if v else "", high=v[2] if v else ""))
    return out


def total(lines, how=lambda x: x["mid"]):
    t = Counter()
    for x in lines:
        if x["source"]: t[x["source"]] += how(x)
    return t


def rank_p(a, b, rng, n=10_000):
    v = np.concatenate([a, b]); o = v.argsort().argsort().astype(float)
    for u in np.unique(v): o[v == u] = o[v == u].mean()
    seen = abs(o[:len(a)].mean() - o[len(a):].mean())
    return np.mean([abs(p[:len(a)].mean() - p[len(a):].mean()) >= seen - 1e-9 for p in (rng.permutation(o) for _ in range(n))])


def main(reports, ext, net_worth_csv, shiller, out):
    rng = np.random.default_rng(20261223)
    rows, (_, cpi) = load(ext), market(shiller)
    keep = {r["bioguide"]: r for r in csv.DictReader(open(net_worth_csv))}
    got, table, detail = defaultdict(dict), [], []
    for q in csv.DictReader(open(reports, encoding="utf-8")):
        if q["status"] != "readable" or q["bioguide"] not in keep: continue
        f = q["file"].rsplit(".", 1)[0]
        got[q["bioguide"]][q["end"]] = (q, lines_of(rows[f], f, int(q["year"])), rows[f])
    for b, e in got.items():
        q, L, raw = e["last"]
        for x in L: detail.append(dict(bioguide=b, member=q["member"], year=q["year"], **x))
        t = total(L); low, high = sum(total(L, lambda x: x["low"]).values()), sum(total(L, lambda x: x["high"]).values())
        job = any(r["kind"] == "earned" and (r["owner"] == "Spouse" or re.search(r"spouse|spose|wife", r["type"] + r["name"], re.I)) and not re.search(r"pension|retire|IRA|distribution|social sec|royalt|honorar", r["type"], re.I) for r in raw)
        trust = any(x["source"] and x["mid"] >= 500 and re.search(FAMILY, f'{x["account"]} {x["name"]}', re.I) for x in L)
        table.append(dict(bioguide=b, member=q["member"], party=q["party"], state=q["state"], year=q["year"], **{s: round(t[s]) for s in SOURCES},
                          outside_low=round(low), outside_mid=round(sum(t.values())), outside_high=round(high), largest=max(SOURCES, key=lambda s: t[s]) if sum(t.values()) > 1000 else "none",
                          log_mid=round(sum(total(L, lambda x: math.sqrt(x["low"] * x["high"]) if x["low"] else x["mid"]).values())), spouse_job=int(job), trust=int(trust)))
    for name, data in (("full350_outside_income", table), ("full350_income_lines", detail)):
        with open(Path(out) / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, list(data[0]), lineterminator="\n"); w.writeheader(); w.writerows(data)
    n, m = len(table), np.array([r["outside_mid"] for r in table], float)
    lo, hi, lg = (np.array([r[k] for r in table], float) for k in ("outside_low", "outside_high", "log_mid"))
    pct = lambda x: f"{np.sum(x)} ({np.mean(x):.0%})"
    print(f"{n} people; report years {dict(sorted(Counter(r['year'] for r in table).items()))}")
    print(f"any outside income over $1,000: {pct(m > 1000)}")
    print(f"typical outside income: ${np.median(m):,.0f} (typical lowest figure ${np.median(lo):,.0f}, highest ${np.median(hi):,.0f}); quarter have ${np.percentile(m, 75):,.0f} or more; tenth ${np.percentile(m, 90):,.0f} or more")
    print(f"above the ${SALARY:,} salary: {pct(m > SALARY)} at the middle, {pct(lo > SALARY)} surely, {pct(hi > SALARY)} at the highest")
    print(f"  with ranges read at their geometric middle: typical ${np.median(lg):,.0f}; above the salary {pct(lg > SALARY)}")
    print(f"spouse with a job listed: {pct(np.array([r['spouse_job'] for r in table]))}; an inherited account or a family or irrevocable trust pays $500 or more: {pct(np.array([r['trust'] for r in table]))}")
    top = set(np.argsort(-m)[:10])
    print("\nSOURCES: people with over $1,000 | largest source for | share of all dollars | without the 10 highest people | geometric | typical amount among those with it")
    big = Counter(r["largest"] for r in table)
    G = defaultdict(float)
    for b, e in got.items():
        for s, v in total(e["last"][1], lambda x: math.sqrt(x["low"] * x["high"]) if x["low"] else x["mid"]).items(): G[s] += v
    for s in SOURCES:
        v = np.array([r[s] for r in table], float); rest = [i for i in range(n) if i not in top]
        print(f"  {s}: {pct(v > 1000)} | {big[s]} | {v.sum() / m.sum():.0%} | {v[rest].sum() / m[rest].sum():.0%} | {G[s] / sum(G.values()):.0%} | ${np.median(v[v > 1000]) if (v > 1000).any() else 0:,.0f}")
    print(f"  no outside income over $1,000: {big['none']}")
    print(f"total ${m.sum() / 1e6:,.0f} million (${lo.sum() / 1e6:,.0f} to ${hi.sum() / 1e6:,.0f} million); the 10 highest people have {m[list(top)].sum() / m.sum():.0%}")
    R, D = (np.array([r["outside_mid"] for r in table if r["party"] == p], float) for p in ("Republican", "Democrat"))
    print(f"\nPARTY: typical Republican ${np.median(R):,.0f} ({len(R)}), Democrat ${np.median(D):,.0f} ({len(D)}); above the salary {np.mean(R > SALARY):.0%} and {np.mean(D > SALARY):.0%}; chance of a rank gap this big {rank_p(R, D, rng):.3f}")
    for p, v in (("Republican", R), ("Democrat", D)):
        c = Counter(r["largest"] for r in table if r["party"] == p)
        print(f"  {p}: " + ", ".join(f"{s} {c[s] / len(v):.0%}" for s in SOURCES + ["none"]))
    pairs = []
    for b, e in got.items():
        a, z = e["first"], e["last"]; y0, y1 = int(a[0]["year"]), int(z[0]["year"])
        if a[0]["bioguide"] in FULL and y0 >= FULL[a[0]["bioguide"]] and y1 > y0:
            k = lambda y: cpi["2025-12"] / cpi[f"{y}-12"]
            pairs.append((sum(total(a[1]).values()) * k(y0), sum(total(z[1]).values()) * k(y1), y0, y1))
    P = np.array(pairs, float)
    d = P[:, 1] - P[:, 0]
    boot = np.median(d[rng.integers(0, len(d), (10_000, len(d)))], axis=1)
    print(f"\nFIRST AND LAST REPORT (2025 dollars): {len(P)} people, typical {np.median(P[:, 3] - P[:, 2]):.0f} years apart; typical ${np.median(P[:, 0]):,.0f} then, ${np.median(P[:, 1]):,.0f} at the end; "
          f"typical change ${np.median(d):+,.0f} (${np.percentile(boot, 2.5):+,.0f} to ${np.percentile(boot, 97.5):+,.0f}); up for {np.mean(d > 0):.0%}, down for {np.mean(d < 0):.0%}; above the salary {np.mean(P[:, 0] > SALARY):.0%} then, {np.mean(P[:, 1] > SALARY):.0%} at the end")


FULL = {}  # first full calendar year in Congress, by person

if __name__ == "__main__":
    for r in csv.DictReader(open(sys.argv.pop(1), encoding="utf-8")):
        FULL[r["bioguide"]] = int(r["start"][:4]) + (r["start"][5:] > "01-10")
    main(*sys.argv[1:])
