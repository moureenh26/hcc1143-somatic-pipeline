import csv, json, os, urllib.request

STUDY = "ucec_tcga_pan_can_atlas_2018"
URL = f"https://www.cbioportal.org/api/studies/{STUDY}/clinical-data?clinicalDataType=SAMPLE&pageSize=100000"

with urllib.request.urlopen(URL, timeout=120) as r:
    records = json.load(r)

# The API gives one record per (sample, attribute). Group them by sample.
samples = {}
for rec in records:
    samples.setdefault(rec["sampleId"], {})[rec["clinicalAttributeId"]] = rec["value"]

fields = sorted({name for values in samples.values() for name in values})
os.makedirs("tmb_msi/data", exist_ok=True)
with open("tmb_msi/data/clinical.tsv", "w", newline="") as f:
    out = csv.DictWriter(f, fieldnames=["sampleId"] + fields, delimiter="\t")
    out.writeheader()
    for sample_id, values in sorted(samples.items()):
        out.writerow({"sampleId": sample_id, **values})

print("Samples:", len(samples))
print("Columns:", ", ".join(fields))
