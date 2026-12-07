import csv, runpy
from collections import Counter

exo = runpy.run_path("tmb_msi/03_pole_check.py")["exo"]   # reuse script 03's list

total, with_pole = Counter(), Counter()
with open("tmb_msi/data/clinical.tsv") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        try:
            tmb = float(row["TMB_NONSYNONYMOUS"])
            mantis = float(row["MSI_SCORE_MANTIS"])
        except ValueError:
            continue
        group = ("MSI-H" if mantis > 0.4 else "not MSI-H") + (", TMB-high" if tmb >= 13 else ", TMB-low")
        total[group] += 1
        with_pole[group] += row["sampleId"] in exo

for group in sorted(total):
    print(f"{group}: {with_pole[group]} of {total[group]}")
