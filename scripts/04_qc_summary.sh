#!/bin/bash
# Build qc/alignment_summary.tsv from flagstat, MarkDuplicates metrics and samtools stats.
set -euo pipefail
cd "$(dirname "$0")/.."
out=qc/alignment_summary.tsv
printf "sample\ttotal_reads\tmapped_pct\tproperly_paired_pct\tduplicate_pct\tmean_insert_size\tmean_depth_chr17\n" > $out
for s in tumor normal; do
  f=qc/$s.flagstat.txt
  total=$(awk 'NR==1{print $1}' $f)
  mapped=$(grep -m1 ' mapped (' $f | sed -E 's/.*\(([0-9.]+)%.*/\1/')
  pp=$(grep 'properly paired' $f | sed -E 's/.*\(([0-9.]+)%.*/\1/')
  dup=$(awk -F'\t' '/^LIBRARY/{getline; printf "%.2f", $9*100}' qc/$s.dup_metrics.txt)
  samtools stats bam/$s.dedup.bam > qc/$s.stats.txt
  ins=$(grep -P '^SN\tinsert size average' qc/$s.stats.txt | cut -f3)
  depth=$(samtools depth -a bam/$s.dedup.bam | awk '{s+=$3} END{printf "%.2f", s/NR}')
  printf "%s\t%s\t%s\t%s\t%s\t%s\t%s\n" $s $total $mapped $pp $dup $ins $depth >> $out
done
column -t $out
