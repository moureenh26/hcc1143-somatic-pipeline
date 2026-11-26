#!/bin/bash
# Run inside the conda env, after 00_download_data.sh
set -euo pipefail
cd "$(dirname "$0")/.."
export _JAVA_OPTIONS="-Xmx4g"
mkdir -p fastq bam qc mutect2 results
gunzip -kf ref/chr17.fa.gz
samtools faidx ref/chr17.fa
rm -f ref/chr17.dict
gatk CreateSequenceDictionary -R ref/chr17.fa
bwa index ref/chr17.fa
set -euo pipefail
for r in pon gnomad exac; do
  bcftools view -t chr17 resources/raw_$r.vcf.gz -Oz -o resources/tmp_$r.vcf.gz
  bcftools index -t -f resources/tmp_$r.vcf.gz
  gatk UpdateVCFSequenceDictionary -V resources/tmp_$r.vcf.gz --source-dictionary ref/chr17.dict --replace true -O resources/$r.vcf.gz
done
rm -f resources/tmp_*.vcf.gz*
for s in tumor normal; do
  samtools collate -u -O raw_bams/$s.bam fastq/tmp_$s | samtools fastq -n -1 fastq/${s}_R1.fastq.gz -2 fastq/${s}_R2.fastq.gz -0 /dev/null -s /dev/null -
done
rm -f resources/tmp_*.vcf.gz*
echo PREP_DONE
set -euo pipefail
export _JAVA_OPTIONS="-Xmx4g"
for s in tumor normal; do
  echo "STEP align $s"
  bwa mem -t $(nproc) -R "@RG\tID:HCC1143_$s\tSM:HCC1143_$s\tPL:ILLUMINA\tLB:lib_$s" ref/chr17.fa fastq/${s}_R1.fastq.gz fastq/${s}_R2.fastq.gz | samtools sort -@ 2 -o bam/$s.sorted.bam -
  echo "STEP markdup $s"
  gatk MarkDuplicates -I bam/$s.sorted.bam -O bam/$s.dedup.bam -M qc/$s.dup_metrics.txt --CREATE_INDEX true
  samtools flagstat bam/$s.dedup.bam > qc/$s.flagstat.txt
done
echo "STEP mutect2"
gatk Mutect2 -R ref/chr17.fa -I bam/tumor.dedup.bam -I bam/normal.dedup.bam -normal HCC1143_normal --germline-resource resources/gnomad.vcf.gz --panel-of-normals resources/pon.vcf.gz --f1r2-tar-gz mutect2/f1r2.tar.gz -O mutect2/unfiltered.vcf.gz
echo CALL_DONE
set -euo pipefail
export _JAVA_OPTIONS="-Xmx4g"
for s in tumor normal; do
  gatk GetPileupSummaries -I bam/$s.dedup.bam -V resources/exac.vcf.gz -L resources/exac.vcf.gz -O qc/$s.pileups.table
done
gatk CalculateContamination -I qc/tumor.pileups.table -matched qc/normal.pileups.table -O qc/contamination.table --tumor-segmentation qc/segments.table
gatk LearnReadOrientationModel -I mutect2/f1r2.tar.gz -O mutect2/orientation.tar.gz
gatk FilterMutectCalls -R ref/chr17.fa -V mutect2/unfiltered.vcf.gz --contamination-table qc/contamination.table --tumor-segmentation qc/segments.table --ob-priors mutect2/orientation.tar.gz -O mutect2/filtered.vcf.gz
bcftools view -f PASS mutect2/filtered.vcf.gz -Oz -o mutect2/pass.vcf.gz
bcftools index -f -t mutect2/pass.vcf.gz
python scripts/02_annotate_vep.py
python scripts/03_tier_variants.py
bash scripts/04_qc_summary.sh
