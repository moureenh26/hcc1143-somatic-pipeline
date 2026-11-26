import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("tier", ROOT / "scripts/03_tier_variants.py")
tier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tier)
NSCLC = "non-small cell lung cancer"

def rule(gene, change, tumor, verified="yes"):
    return dict(gene=gene, protein_change=change, tumor_type=tumor, drug="test_drug",
                level="A", source="test_fixture", verified=verified)

RULES = [rule("EGFR", "p.Leu858Arg", NSCLC), rule("BRAF", "p.Val600Glu", "melanoma"),
         rule("KRAS", "p.Gly12Cys", NSCLC)]
CONTROL = tier.read_tsv(ROOT / "tests/data/control_annotated.tsv")

def test_synthetic_control():
    got = [(v["gene"], tier.assign_tier(v, RULES, NSCLC)[0]) for v in CONTROL]
    assert got == [("EGFR", "Tier I"), ("BRAF", "Tier II"), ("KRAS", "Tier I"),
                   ("TP53", "Tier III"), ("TP53", "Not reported")]

def test_unverified_rule_is_ignored():
    unverified = [rule("EGFR", "p.Leu858Arg", NSCLC, verified="no")]
    assert tier.assign_tier(CONTROL[0], unverified, NSCLC)[0] == "Tier III"
