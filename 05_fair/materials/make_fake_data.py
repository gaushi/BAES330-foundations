#!/usr/bin/env python3
"""Create the fake data used in the FAIR lessons, inside the current directory.

  ref/ecoli_fake.fa            a 5 kb random "genome" (a stand-in for a real reference)
  data/S01_R1.fastq.gz ...     tiny paired-end FASTQ for samples S01-S06
  results/variants.vcf         a small VCF with an INCOMPLETE header (you will fix it)

Everything is random but seeded, so every student gets identical files and checksums.
"""
import gzip
import os
import random

SAMPLES = ["S01", "S02", "S03", "S04", "S05", "S06"]
GENOME_LEN = 5000
READS = 200
READ_LEN = 100


def main():
    rng = random.Random(42)
    os.makedirs("ref", exist_ok=True)
    os.makedirs("data", exist_ok=True)
    os.makedirs("results", exist_ok=True)

    genome = "".join(rng.choice("ACGT") for _ in range(GENOME_LEN))
    with open("ref/ecoli_fake.fa", "w") as fh:
        fh.write(">chrFake\n")
        for i in range(0, len(genome), 60):
            fh.write(genome[i:i + 60] + "\n")

    for s in SAMPLES:
        for mate in ("R1", "R2"):
            # mtime=0 makes the gzip bytes (and so the md5) reproducible
            with gzip.GzipFile("data/%s_%s.fastq.gz" % (s, mate), "wb", mtime=0) as gz:
                for i in range(READS):
                    start = rng.randrange(0, GENOME_LEN - READ_LEN)
                    seq = genome[start:start + READ_LEN]
                    rec = "@%s_%s_read%d\n%s\n+\n%s\n" % (s, mate, i, seq, "I" * READ_LEN)
                    gz.write(rec.encode())

    with open("results/variants.vcf", "w") as fh:
        fh.write("##fileformat=VCFv4.2\n")
        fh.write('##INFO=<ID=DP,Number=1,Type=Integer,Description="Read depth">\n')
        fh.write("#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\n")
        for pos in sorted(rng.sample(range(100, GENOME_LEN - 100), 5)):
            ref = genome[pos - 1]
            alt = rng.choice([b for b in "ACGT" if b != ref])
            fh.write("chrFake\t%d\t.\t%s\t%s\t50\tPASS\tDP=%d\n" % (pos, ref, alt, rng.randint(10, 60)))
    print("Created ref/, data/ (12 FASTQ files) and results/variants.vcf")


if __name__ == "__main__":
    main()
