# Matched tumor-normal somatic variant calling (HCC1143, chr17)

A learning project on the GATK tutorial HCC1143 chr17 data (GRCh38). **Not for clinical use.**

## Workflow
FASTQ (reverted from tutorial BAMs) → BWA-MEM → MarkDuplicates → Mutect2 (matched, gnomAD + panel of normals) → contamination and orientation-bias modelling → FilterMutectCalls → Ensembl VEP REST (release 116) → simplified tiering

## Run
    conda env create -f environment.yml
    conda activate somatic_ngs
    bash scripts/00_download_data.sh
    bash scripts/01_run_somatic_pipeline.sh
    pytest -q tests

Checked from fresh clones. 29 Nov 2026: tests and pipeline ran in a new conda environment on previously downloaded inputs. 7 Dec 2026: `00_download_data.sh` completed, and the pipeline run on those files gave the same alignment metrics, record, PASS and tier counts as below.

## Results
| Sample | Mapped | Properly paired | Duplicates |
|---|---|---|---|
| Tumor | 98.21% | 96.67% | 12.97% |
| Normal | 97.69% | 95.43% | 14.31% |

- Tumor contamination estimate: 1.16% (error 0.21%)
- Mutect2 records: 185, of which 33 PASS
- Most frequent filters (a record can have several): weak_evidence 101, normal_artifact 63, contamination 47, strand_bias 37
- PASS variants by VEP impact: 12 moderate (all missense), 7 low, 13 modifier, 1 intergenic
- Tiering: 12 Tier III, 21 not reported, no therapy matches
- TP53 c.743G>A (p.Arg248Gln): tumor 69/69 alt reads, normal 0/50

## Tiering
Simplified from AMP/ASCO/CAP 2017. Therapy rules come from CIViC (EID11219, EID6178, EID9431). CIViC evidence levels are used directly, although they are not identical to AMP levels. Transcript choice: highest impact, then MANE Select, then canonical.

## Tests
A synthetic 5-variant control (not patient data) checks tier assignment, and that unverified rules are ignored.

## Scope and limitations
- chr17 subset only; reads are aligned to a chr17-only reference, which can force off-target alignments
- BQSR omitted for simplicity; unpaired reads dropped during FASTQ conversion
- No copy-number, fusion or structural variant calling
- No truth-set benchmarking, so sensitivity and precision are unknown
- No Tier IV and no oncogenicity assessment; Tier III here means no therapy rule matched
- Somatic only: no germline analysis or ACMG/AMP classification
- No ClinVar or population-frequency columns in the output table; gnomAD is used only inside Mutect2
- Annotation needs internet access and may change with Ensembl releases

