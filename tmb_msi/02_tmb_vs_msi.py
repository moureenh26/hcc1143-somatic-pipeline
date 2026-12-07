import csv
from collections import Counter

TMB_CUTOFF = 13       # mut/Mb, FDA TMB-high definition since 16 Oct 2026 (was 10)
MANTIS_CUTOFF = 0.4   # above this = MSI-high

with open("tmb_msi/data/clinical.tsv") as f:
    rows = list(csv.DictReader(f, delimiter="\t"))

counts = Counter()
skipped = 0
for row in rows:
    try:
        tmb = float(row["TMB_NONSYNONYMOUS"])
        mantis = float(row["MSI_SCORE_MANTIS"])
    except ValueError:
        skipped += 1   # a value is missing
        continue
    msi = "MSI-H" if mantis > MANTIS_CUTOFF else "not MSI-H"
    burden = "TMB-high" if tmb >= TMB_CUTOFF else "TMB-low"
    counts[(msi, burden)] += 1

print("Used:", sum(counts.values()), " Skipped:", skipped)
for (msi, burden), n in sorted(counts.items()):
    print(f"{msi:10} {burden:9} {n}")
