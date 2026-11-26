#!/usr/bin/env python3
"""Simplified therapeutic tiering after AMP/ASCO/CAP 2017. Not for clinical use."""
import argparse, csv
from collections import Counter

def read_tsv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f, delimiter="\t"))

def assign_tier(variant, rules, tumor_type):
    protein = variant["hgvsp"].split(":")[-1]
    hits = [r for r in rules if r["verified"] == "yes"
            and r["gene"] == variant["gene"] and r["protein_change"] == protein]
    if hits:
        same = [r for r in hits if r["tumor_type"] == tumor_type]
        best = min(same or hits, key=lambda r: r["level"])
        level = best["level"] if same else max(best["level"], "C")
        tier = "Tier I" if level in ("A", "B") else "Tier II"
        return tier, level, best["drug"], best["source"]
    if variant["impact"] in ("HIGH", "MODERATE"):
        return "Tier III", "", "", "no matching therapy rule"
    return "Not reported", "", "", "not protein-altering by VEP impact"

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--input", default="results/vep_annotated.tsv")
    p.add_argument("--rules", default="config/curated_drug_rules.tsv")
    p.add_argument("--tumor-type", default="breast cancer")
    p.add_argument("--output", default="results/sample_clinical_report.tsv")
    a = p.parse_args()
    rules, variants = read_tsv(a.rules), read_tsv(a.input)
    for v in variants:
        v.update(zip(("tier", "level", "drug", "evidence"),
                     assign_tier(v, rules, a.tumor_type)))
    with open(a.output, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(variants[0]), delimiter="\t")
        w.writeheader()
        w.writerows(variants)
    print(dict(Counter(v["tier"] for v in variants)))

if __name__ == "__main__":
    main()
