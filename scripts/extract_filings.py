"""Extract assets, debts and income from House PDFs (text, not scans) and Senate HTML.

Usage: python3 scripts/extract_filings.py OUTPUT_CSV FILE [FILE ...]
Output: one row per disclosed line, kind = asset | debt | earned. Values are kept as
reported ranges (low/high); high is blank where the range is open-ended.
"""
import csv, html, re, sys
from pathlib import Path

FIELDS = ["filing", "kind", "line", "account", "name", "type", "owner", "value_raw", "low", "high",
          "income_type", "income_raw", "income_prev_raw", "notes"]
MONEY = r"\$[\d,]+(?:\.\d+)?"


def rng(s):
    """'$1,001 - $15,000' -> (1001, 15000); open-ended -> (low, ''); unknown -> ('', '')."""
    s = (s or "").strip()
    nums = [float(x.replace(",", "").replace("$", "")) for x in re.findall(MONEY, s)]
    if re.match(r"none|less than", s, re.I):
        return (0, 1000) if "1,001" in s else (0, 200) if "$201" in s else (0, 0)
    if not nums:
        return "", ""
    if re.search(r"over|>", s, re.I):
        return nums[0], ""
    return (nums[0], nums[1]) if len(nums) > 1 else (nums[0], nums[0])


def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s))).strip()


# ---------- Senate ----------
def senate(path):
    s = path.read_text(encoding="utf-8", errors="replace")
    part, out = "", []
    for m in re.finditer(r"(?s)<h3[^>]*>.*?</h3>|<table.*?</table>", s):
        t = m.group(0)
        if t.startswith("<h3"):
            part = clean(t)
            continue
        rows = [[clean(c) for c in re.findall(r"(?s)<td[^>]*>(.*?)</td>", r)]
                for r in re.findall(r"(?s)<tr.*?</tr>", t)]
        rows = [r for r in rows if r]
        if part.startswith("Part 3."):
            names = {r[0]: r for r in rows}
            for r in rows:
                num, name, typ, owner, val, ityp, inc = r[:7]
                up, path_names = num, []
                while "." in up:
                    up = up.rsplit(".", 1)[0]
                    if up in names:
                        path_names.insert(0, names[up][1] + " {" + names[up][2] + "}")
                out.append(dict(kind="asset", line=num, account=" > ".join(path_names), name=name, type=typ,
                                owner=owner, value_raw=val, income_type=ityp, income_raw=inc))
        elif part.startswith("Part 2."):
            for r in rows:
                out.append(dict(kind="earned", line=r[1], owner=r[2], type=r[3], name=r[4], income_raw=r[5], notes=r[6]))
        elif part.startswith("Part 1."):
            for r in rows:
                out.append(dict(kind="earned", line=r[1], owner=r[6], type="Honoraria: " + r[3], name=r[5],
                                income_raw=r[4], notes=r[7]))
        elif part.startswith("Part 7."):
            for r in rows:
                out.append(dict(kind="debt", line=r[1], owner=r[3], type=r[4], name=r[8], value_raw=r[7], notes=r[9]))
    return out


# ---------- House ----------
FULL = re.compile(r"(?:\$[\d,]+ - (?:\$[\d,]+)?|None|Undetermined)")
SECTIONS = {"A": "asset", "C": "earned", "D": "debt"}


def house(path):
    import pdfplumber
    out, sec, cols, cur, last_y = [], None, None, None, None
    with pdfplumber.open(path) as pdf:
        for page in pdf.pages:
            words = [w for w in page.extract_words(extra_attrs=["size", "fontname"]) if w["text"].strip()]
            words.sort(key=lambda w: (w["top"], w["x0"]))
            lines = []
            for w in words:  # group words whose tops lie within 4 points
                if lines and w["top"] - lines[-1][0]["top"] < 4:
                    lines[-1].append(w)
                else:
                    lines.append([w])
            last_y = None
            in_header = 0
            for ln in lines:
                ln.sort(key=lambda w: w["x0"])
                y = ln[0]["top"]
                big = [w for w in ln if w["size"] > 11 and "Bold" in w["fontname"]]
                if big:
                    m = next((w for w in big if re.fullmatch(r"[A-Ja-j]:", w["text"])), None)
                    sec, cols, cur = (m["text"][0].upper() if m else None), None, None
                    continue
                if sec not in SECTIONS:
                    continue
                bold = all("Bold" in w["fontname"] for w in ln)
                low = [w["text"].lower() for w in ln]
                if bold and low[0] in ("asset", "source", "owner") and len(ln) > 2:
                    cols = header(sec, ln, low)
                    in_header, last_y = 1, None
                    continue
                if bold and in_header:
                    continue
                in_header = 0
                if cols is None or re.match(r"none disclosed", " ".join(low)):
                    continue
                if ln[0]["text"].startswith("*"):
                    continue
                if max(w["size"] for w in ln) < 8.8:  # small print = comment on the current row
                    if cur is not None:
                        txt = " ".join(w["text"] for w in ln if w["size"] > 7)
                        cur["notes"] = (cur.get("notes", "") + " " + txt).strip()
                    last_y = y
                    continue
                cells = {}
                for w in ln:
                    if w["size"] < 7:
                        continue
                    name = [c for c, x in cols if x - 4 <= w["x0"]]
                    cells.setdefault(name[-1] if name else cols[0][0], []).append(w["text"])
                cells = {k: " ".join(v) for k, v in cells.items()}
                gap = last_y is None or y - last_y > 14
                key = {"A": "value_raw", "C": "type", "D": "value_raw"}[sec]
                val, prev = cells.get(key, ""), cur.get(key, "") if cur else ""
                rest = bool(re.search(r"[-–]$", prev)) and re.fullmatch(MONEY, val)  # range split over a page break
                again = key == "value_raw" and FULL.match(val) and FULL.match(prev)  # tightly spaced rows
                if val and (gap or again) and not rest:
                    cur = dict(kind=SECTIONS[sec])
                    out.append(cur)
                    cur["line"] = len(out)
                if cur is not None:
                    for k, v in cells.items():
                        cur[k] = (cur.get(k, "") + " " + v).strip()
                last_y = y
    for r in out:
        if r["kind"] == "asset":
            parts = [p.strip() for p in r.get("name", "").split("⇒")]
            r["account"], r["name"] = " > ".join(parts[:-1]), parts[-1]
            m = re.search(r"\[([A-Za-z0-9]{2})\]", r["name"])  # small capitals come out as [Ba]
            r["type"] = m.group(1).upper() if m else ""
    return out


def header(sec, ln, low):
    if sec == "A":
        cols, inc = [("name", ln[0]["x0"])], ["income_type", "income_raw", "income_prev_raw"]
        for w, t in zip(ln[1:], low[1:]):
            if t == "owner": cols.append(("owner", w["x0"]))
            elif t == "value": cols.append(("value_raw", w["x0"]))
            elif t == "income" and inc: cols.append((inc.pop(0), w["x0"]))
            elif t == "tx.": cols.append(("tx", w["x0"]))
        return cols
    names = {"C": ["name", "type", "income_raw", "income_prev_raw"],
             "D": ["owner", "name", "incurred", "type", "value_raw"]}[sec]
    want = {"C": ("source", "type", "amount"), "D": ("owner", "creditor", "date", "type", "amount")}[sec]
    xs = [w["x0"] for w, t in zip(ln, low) if t in want]
    return list(zip(names, xs))


def main(out_csv, *files):
    rows = []
    for f in map(Path, files):
        got = house(f) if f.suffix == ".pdf" else senate(f)
        for r in got:
            r["filing"] = f.stem
            r["low"], r["high"] = rng(r.get("value_raw")) if r["kind"] != "earned" else ("", "")
            rows.append({k: r.get(k, "") for k in FIELDS})
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(len(rows), "rows from", len(files), "files")


if __name__ == "__main__":
    main(sys.argv[1], *sys.argv[2:])
