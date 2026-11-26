#!/usr/bin/env python3
"""Annotate PASS somatic variants (GRCh38) with the Ensembl VEP REST API."""
import csv, json, subprocess, sys, urllib.request

VCF = sys.argv[1] if len(sys.argv) > 1 else "mutect2/pass.vcf.gz"
OUT = sys.argv[2] if len(sys.argv) > 2 else "results/vep_annotated.tsv"
SERVER = "https://rest.ensembl.org"

def call(path, payload=None):
    data = json.dumps(payload).encode() if payload else None
    headers = {"Content-Type": "application/json", "Accept": "application/json"}
    req = urllib.request.Request(SERVER + path, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

norm = subprocess.run(["bcftools", "norm", "-m-", VCF], check=True, capture_output=True).stdout
rows = subprocess.run(
    ["bcftools", "query", "-s", "HCC1143_tumor", "-f",
     r"%CHROM\t%POS\t%REF\t%ALT[\t%AF\t%AD\t%DP]\n", "-"],
    input=norm, check=True, capture_output=True).stdout.decode().splitlines()
variants = [line.split("\t") for line in rows]
queries = [f"{v[0].removeprefix('chr')} {v[1]} . {v[2]} {v[3]} . . ." for v in variants]

results = call("/vep/human/region", {"variants": queries, "hgvs": 1, "mane": 1, "canonical": 1})
with open(OUT.replace(".tsv", "_raw.json"), "w") as f:
    json.dump(results, f, indent=1)
by_input = {r["input"]: r for r in results}

fields = ["chrom", "pos", "ref", "alt", "tumor_af", "tumor_ad", "tumor_dp",
          "gene", "consequence", "impact", "transcript", "hgvsc", "hgvsp"]
with open(OUT, "w", newline="") as f:
    out = csv.DictWriter(f, fieldnames=fields, delimiter="\t")
    out.writeheader()
    for v, q in zip(variants, queries):
        r = by_input[q]
        worst = r.get("most_severe_consequence", "")
        # Prefer the highest impact tier, then MANE Select, then canonical
        t = max(r.get("transcript_consequences", []), default={}, key=lambda x: (
            ["MODIFIER","LOW","MODERATE","HIGH"].index(x["impact"]), "mane_select" in x, x.get("canonical", 0)))
        row = dict(zip(fields[:7], v))
        row.update(gene=t.get("gene_symbol", ""),
                   consequence=",".join(t.get("consequence_terms", [worst])),
                   impact=t.get("impact", ""), transcript=t.get("transcript_id", ""),
                   hgvsc=t.get("hgvsc", ""), hgvsp=t.get("hgvsp", ""))
        out.writerow(row)

print("Annotated", len(variants), "variants; Ensembl release", call("/info/software")["release"])
