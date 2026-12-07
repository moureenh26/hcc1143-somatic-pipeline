import csv, json, statistics, urllib.request
from collections import Counter

STUDY = "ucec_tcga_pan_can_atlas_2018"
URL = f"https://www.cbioportal.org/api/molecular-profiles/{STUDY}_mutations/mutations/fetch"
# Mutation types that change the protein (or its splicing)
NONSYNONYMOUS = {"Missense_Mutation", "Nonsense_Mutation", "Nonstop_Mutation",
                 "Frame_Shift_Del", "Frame_Shift_Ins", "In_Frame_Del", "In_Frame_Ins",
                 "Splice_Site", "Translation_Start_Site"}

with open("tmb_msi/data/clinical.tsv") as f:
    published = {r["sampleId"]: float(r["TMB_NONSYNONYMOUS"])
                 for r in csv.DictReader(f, delimiter="\t") if float(r["TMB_NONSYNONYMOUS"] or 0) > 0}

# 20 samples spread evenly from lowest to highest TMB (keeps the download small)
ordered = sorted(published, key=published.get)
chosen = [ordered[i * (len(ordered) - 1) // 19] for i in range(20)]

req = urllib.request.Request(URL, data=json.dumps({"sampleIds": chosen}).encode(),
                             headers={"Content-Type": "application/json"})
with urllib.request.urlopen(req, timeout=600) as r:
    mutations = json.load(r)

types = Counter(m["mutationType"] for m in mutations)
count = Counter(m["sampleId"] for m in mutations if m["mutationType"] in NONSYNONYMOUS)
print("Types found:", dict(types))
print(f"{'sample':16} {'count':>6} {'published':>9} {'implied_Mb':>10}")
implied = []
for s in chosen:
    mb = count[s] / published[s]
    implied.append(mb)
    print(f"{s:16} {count[s]:6} {published[s]:9.2f} {mb:10.1f}")
print(f"Median implied size: {statistics.median(implied):.1f} Mb")
