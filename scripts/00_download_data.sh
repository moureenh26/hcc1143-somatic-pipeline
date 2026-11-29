#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p ref resources raw_bams
BASE="https://storage.googleapis.com/gatk-tutorials/workshop_1903/3-somatic"
dl() { curl -fL --connect-timeout 30 --speed-limit 1000 --speed-time 60 -C - --retry 5 -o "$1" "$2" && echo "OK $1" || { echo "FAILED $1"; exit 1; }; }
dl ref/chr17.fa.gz https://hgdownload.soe.ucsc.edu/goldenPath/hg38/chromosomes/chr17.fa.gz
dl raw_bams/tumor.bam "$BASE/bams/tumor.bam"
dl raw_bams/normal.bam "$BASE/bams/normal.bam"
dl resources/raw_pon.vcf.gz "$BASE/resources/chr17_m2pon.vcf.gz"
dl resources/raw_gnomad.vcf.gz "$BASE/resources/chr17_af-only-gnomad_grch38.vcf.gz"
dl resources/raw_exac.vcf.gz "$BASE/resources/chr17_small_exac_common_3_grch38.vcf.gz"
