"""Regenerate the 'S. Fig 4b' step-size columns of NIHMS1543378-supplement-source_data7.xlsx.

Recipe (NumPy only): seed 5489, skip the first 6804 uniform draws, then for each force
column in ascending force order (-1.4 pN first, 12.5 pN last) and each 2-unit-wide bin
`[lo, lo+2)` in ascending order, draw as many uniforms as the published column has values
in that bin and write `lo + 2 * u`.  The only things taken from the published column are
the bin counts (how many values fall in each bin).  The draws themselves are not.

Writes compare.csv; exits non-zero unless every value equals the published one to the
1e-13 (the spreadsheet stores 15 significant digits).
"""
import csv, math, sys
import numpy as np

CSV = "Nature-physics-2020-PMC8049612-10.1038--s41567-019-0757-4-dynein-step-sizes.csv"
SEED = 5489
SKIP = 6804          # uniform draws consumed before the first value of the sheet (not explained)
WIDTH = 2.0


# The spreadsheet stores 15 significant digits (values run from -40 to +40), so the published
# and generated numbers agree to about 1e-14; the largest difference found is 5.7e-14.
TOL = 1e-13


rows = list(csv.reader(open(CSV)))
header = rows[0]
force_cols = list(range(2, len(header)))
data = [r for r in rows[1:] if r[1] == ""]          # drop the 'mean' and 's.e.' rows
published = {c: [(int(r[0]), float(r[c])) for r in data if r[c] != ""] for c in force_cols}

rs = np.random.RandomState(SEED)
rs.random_sample(SKIP)
pos = SKIP
gen = {}
ranges = {}
for c in sorted(force_cols, key=lambda c: float(header[c])):    # -1.4, -1.05, ..., 12.5
    start = pos
    vals = [v for _, v in published[c]]
    los = [int(WIDTH * math.floor(v / WIDTH)) for v in vals]
    assert los == sorted(los), f"column {header[c]} is not ordered by bin"
    out = []
    for lo in sorted(set(los)):
        n = los.count(lo)
        u = rs.random_sample(n)
        out.extend(lo + WIDTH * u)
        pos += n
    gen[c] = out
    ranges[c] = (start, pos - 1)

n_ok = n_all = 0
bad = []
for c in force_cols:
    for (row, p), g in zip(published[c], gen[c]):
        n_all += 1
        if abs(p - g) <= TOL:
            n_ok += 1
        else:
            bad.append((header[c], row, p, g))

# compare.csv: one published / generated / diff triplet per force column (sheet order)
nmax = max(len(published[c]) for c in force_cols)
cols = ["sheet_row"]
for c in force_cols:
    cols += [f"{header[c]}_published", f"{header[c]}_generated", f"{header[c]}_diff"]
with open("compare.csv", "w", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n")
    w.writerow(cols)
    for i in range(nmax):
        row = [i + 2]
        for c in force_cols:
            if i < len(published[c]):
                p = published[c][i][1]
                g = gen[c][i]
                d = p - g
                row += [repr(p), repr(float(g)), "0" if d == 0 else f"{d:.2e}"]
            else:
                row += ["", "", ""]
        w.writerow(row)

print("force column (pN): draws used (0-based stream positions) / values")
for c in sorted(force_cols, key=lambda c: float(header[c])):
    print(f"  {header[c]:>6}: {ranges[c][0]}-{ranges[c][1]}  ({len(published[c])} values)")
print(f"stream 0-based positions {ranges[sorted(force_cols, key=lambda c: float(header[c]))[0]][0]}"
      f"-{pos - 1}, {pos - SKIP} draws, contiguous")
for b in bad[:10]:
    print("MISMATCH", b)
print(f"{n_ok} of {n_all} values reproduced.")
sys.exit(0 if n_ok == n_all else 1)
