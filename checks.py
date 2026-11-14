"""Consistency checks that need no knowledge of the generator's internals.

Part 1-4 use only the transcribed CSV and NumPy.  Part 5 needs the downloaded workbook in
sources/ and openpyxl (skipped if either is missing).
"""
import csv, math, os, collections
import numpy as np

CSV = "Nature-physics-2020-PMC8049612-10.1038--s41567-019-0757-4-dynein-step-sizes.csv"
rows = list(csv.reader(open(CSV)))
hdr = rows[0]
cols = list(range(2, len(hdr)))
data = [r for r in rows[1:] if r[1] == ""]
mean_row = next(r for r in rows if r[1] == "mean")
se_row = next(r for r in rows if r[1] == "s.e.")
pub = {c: np.array([float(r[c]) for r in data if r[c] != ""]) for c in cols}
by_force = sorted(cols, key=lambda c: float(hdr[c]))

# Extended Data Fig. 4b legend: "n = 447, 428, ... steps from hindering to assisting forces"
LEGEND_N = [447, 428, 492, 430, 440, 460, 442, 291, 314, 381, 335, 298, 340]

print("1. Order-free lookup: is each value lo + 2*u for some draw u of the seed-5489 stream?")
STREAM = np.random.RandomState(5489).random_sample(20000)
order = np.argsort(STREAM)
sorted_u = STREAM[order]


def find(v, width=2.0, tol=1e-13):
    lo = width * math.floor(v / width)
    x = (v - lo) / width
    i = np.searchsorted(sorted_u, x)
    for j in (i - 1, i):
        if 0 <= j < len(sorted_u) and abs(sorted_u[j] - x) * width <= tol:
            return int(order[j])
    return -1


positions = []
for c in by_force:
    positions += [find(v) for v in pub[c]]
positions = np.array(positions)
print(f"   seed 5489: {(positions >= 0).sum()} of {len(positions)} values found among the first 20000 draws")
print(f"   positions run {positions.min()}..{positions.max()}, each step +1: "
      f"{bool((np.diff(positions) == 1).all())}")
allv = np.concatenate([pub[c] for c in by_force])
gen = 2.0 * np.floor(allv / 2.0) + 2.0 * STREAM[positions]
d = np.abs(allv - gen)
unit15 = 10.0 ** (np.floor(np.log10(np.abs(allv))) - 14)       # last of the 15 digits the workbook stores
print(f"   |published - generated|: largest {d.max():.2e}; "
      f"within half a unit of the 15th significant digit: {int((d <= 0.5001 * unit15).sum())}; "
      f"within one unit: {int((d <= 1.0001 * unit15).sum())}; larger than that: {int((d > 1.0001 * unit15).sum())}")
print(f"   of the values larger than one unit, largest |value| is {np.abs(allv[d > 1.0001 * unit15]).max():.2f}")
for seed in (0, 1, 42, 2020, 12345):
    s = np.random.RandomState(seed).random_sample(20000)
    o = np.argsort(s); su = s[o]
    n = 0
    for c in by_force:
        for v in pub[c]:
            lo = 2.0 * math.floor(v / 2.0); x = (v - lo) / 2.0
            i = np.searchsorted(su, x)
            n += any(0 <= j < len(su) and abs(su[j] - x) * 2 <= 1e-13 for j in (i - 1, i))
    print(f"   control seed {seed}: {n} of {len(positions)} found")

print("2. Column sizes against the Extended Data Fig. 4b legend")
ns = [len(pub[c]) for c in by_force]
print("   values per column, force -1.4 ... 12.5 :", ns)
print("   legend n                              :", LEGEND_N)
print("   identical:", ns == LEGEND_N, "; total", sum(ns))

print("3. Layout of each column: ordered by 2-unit bin, free order inside a bin")
for c in by_force:
    v = pub[c]; lo = np.floor(v / 2) * 2
    n_sorted_bins = bool((np.diff(lo) >= 0).all())
    inside = int(sum(1 for i in range(len(v) - 1) if lo[i] == lo[i + 1] and v[i + 1] < v[i]))
    print(f"   {hdr[c]:>6} pN: bins {int(lo.min()):>4}..{int(lo.max()):>3} ({len(set(lo))} used), "
          f"ordered by bin: {n_sorted_bins}, falls inside a bin: {inside}")

print("4. Summary rows ('mean', 's.e.') against the 13 columns above them")
n_mean = n_se = 0
for c in by_force:
    v = pub[c]
    m, se = v.mean(), v.std(ddof=1) / math.sqrt(len(v))
    sm, ss = float(mean_row[c]), float(se_row[c])
    # the sheet prints means to 0.1 (one cell to 0.01) and s.e. to 0.01: "consistent" = within half of that
    um = 0.01 if "." in mean_row[c] and len(mean_row[c].split(".")[1]) >= 2 else 0.1
    ok_m = abs(m - sm) <= um / 2 + 1e-9
    ok_s = abs(se - ss) <= 0.005 + 1e-9
    n_mean += ok_m; n_se += ok_s
    print(f"   {hdr[c]:>6} pN: mean of column {m:8.3f} vs sheet {mean_row[c]:>6} {'ok  ' if ok_m else 'DIFF'}"
          f" | s.e. of column {se:.4f} vs sheet {se_row[c]:>5} {'ok' if ok_s else 'DIFF'}")
print(f"   means within half a printed unit of the sheet value: {n_mean} of 13; s.e.: {n_se} of 13")
print("   (the 'mean' and 's.e.' cells are typed numbers, not formulas, in the workbook)")

print("5. S. Fig 3b (another sheet of the same source data, no ATP) for comparison")
src = "sources/NIHMS1543378-supplement-source_data6.xlsx"
try:
    import openpyxl
    ws = openpyxl.load_workbook(src, data_only=True).active
except Exception as e:                                   # noqa: BLE001
    print("   skipped:", type(e).__name__, "(needs sources/ and openpyxl)")
else:
    r6 = list(ws.iter_rows(values_only=True))
    h6 = r6[0]
    c6 = {j: [r[j] for r in r6[1:] if isinstance(r[j], (int, float))][:-2] for j in range(1, len(h6))}
    found = sum(1 for j in c6 for v in c6[j] if find(v) >= 0)
    tot = sum(len(c6[j]) for j in c6)
    print(f"   values that are lo + 2*u of a seed-5489 draw: {found} of {tot}")
    print("   values per column (sheet order, 13.2 ... -6.75):", [len(c6[j]) for j in c6])
    print("   legend n, Extended Data Fig. 3b           :", [214, 207, 204, 203, 266, 316, 308, 400, 211,
                                                           233, 247, 233, 202, 204, 238, 205, 226, 203, 208, 265])
    for a, b in (("2.25", "1.5"), ("-5.25", "-6")):
        ja = [j for j in c6 if str(h6[j]) == a][0]; jb = [j for j in c6 if str(h6[j]) == b][0]
        print(f"   column {a} equals column {b} cell for cell: {c6[ja] == c6[jb]} ({len(c6[ja])} values)")
