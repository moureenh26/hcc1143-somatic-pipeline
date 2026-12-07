import csv, json, re, urllib.request
from collections import Counter

STUDY = "ucec_tcga_pan_can_atlas_2018"
URL = f"https://www.cbioportal.org/api/molecular-profiles/{STUDY}_mutations/mutations/fetch"
query = {"sampleListId": f"{STUDY}_all", "entrezGeneIds": [5426]}   # 5426 = POLE

req = urllib.request.Request(URL, data=json.dumps(query).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=120) as r:
    mutations = json.load(r)

# Missense changes in the proofreading (exonuclease) domain, residues 268-471
exo = set()
for m in mutations:
    pos = re.search(r"\d+", m.get("proteinChange", ""))
    if m.get("mutationType") == "Missense_Mutation" and pos and 268 <= int(pos.group()) <= 471:
        exo.add(m["sampleId"])

counts = Counter()
with open("tmb_msi/data/clinical.tsv") as f:
    for row in csv.DictReader(f, delimiter="\t"):
        try:
            tmb = float(row["TMB_NONSYNONYMOUS"])
            mantis = float(row["MSI_SCORE_MANTIS"])
        except ValueError:
            continue
        if tmb >= 13 and mantis <= 0.4:
            counts["POLE exonuclease mutation" if row["sampleId"] in exo else "no such mutation"] += 1

print("TMB-high but not MSI-H:", dict(counts))
