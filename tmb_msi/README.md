# TMB, MSI and POLE in TCGA endometrial cancer

A learning analysis, separate from the HCC1143 pipeline. **Not for clinical use.**

## Data
cBioPortal study `ucec_tcga_pan_can_atlas_2018` (529 samples; 515 with both TMB and MANTIS scores).

## Run (from the repository root, internet needed)
    python tmb_msi/01_get_clinical.py
    python tmb_msi/02_tmb_vs_msi.py
    python tmb_msi/03_pole_check.py
    python tmb_msi/04_pole_by_group.py
    python tmb_msi/05_compute_tmb.py

## Definitions
- TMB-high: 13 mutations/Mb or more
- MSI-H: MANTIS score above 0.4
- POLE candidate: missense mutation in residues 268-471 (exonuclease domain)

## Results (run 7 Dec 2026)
| Group | Samples | With POLE candidate |
|---|---|---|
| MSI-H, TMB-high | 124 | 18 |
| MSI-H, TMB-low | 37 | 0 |
| Not MSI-H, TMB-high | 40 | 37 |
| Not MSI-H, TMB-low | 314 | 2 |

## TMB check (20 samples)
Published TMB matches nonsynonymous count divided by about 29.4 Mb (median). One sample, TCGA-BK-A4ZD-01, gave 14.4 Mb. Its published TMB (4.73) implies 142 mutations at 30 Mb, but its MUTATION_COUNT is 70. Cause unknown.

## Limitations
- TMB and MSI scores are cBioPortal's published values, not calculated here
- The FDA TMB cutoff applies to authorized tests, not directly to these exome values
- POLE variants were not checked for pathogenicity; this shows association, not cause

Developed with AI assistance.
