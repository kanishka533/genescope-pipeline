
import gzip
from Bio.SeqIO.QualityIO import FastqGeneralIterator


def analyze_fastq(filepath):

    reads = 0
    total_bases = 0
    gc_count = 0
    ambiguous_bases = 0
    total_quality = 0
    q20_count = 0
    q30_count = 0

    opener = gzip.open if str(filepath).endswith(".gz") else open

    with opener(filepath, "rt", encoding="ascii") as file:

        for title, sequence, quality in FastqGeneralIterator(file):

            sequence = sequence.upper()

            if not sequence:
                raise ValueError("Empty sequence detected")

            if any(base not in "ACGTN" for base in sequence):
                raise ValueError("Invalid nucleotide detected")

            reads += 1
            total_bases += len(sequence)

            gc_count += sequence.count("G")
            gc_count += sequence.count("C")

            ambiguous_bases += sequence.count("N")

            for char in quality:

                score = ord(char) - 33

                if not 0 <= score <= 93:
                    raise ValueError("Invalid Phred quality score")

                total_quality += score

                if score >= 20:
                    q20_count += 1

                if score >= 30:
                    q30_count += 1

    if reads == 0 or total_bases == 0:
        raise ValueError("FASTQ file is empty")

    return {
        "reads": reads,
        "total_bases": total_bases,
        "gc_content": round(
            gc_count / total_bases * 100, 2
        ),
        "quality_score": round(
            total_quality / total_bases, 2
        ),
        "ambiguous_bases": ambiguous_bases,
        "mutations": ambiguous_bases,
        "average_read_length": round(
            total_bases / reads, 2
        ),
        "q20": round(
            q20_count / total_bases * 100, 2
        ),
        "q30": round(
            q30_count / total_bases * 100, 2
        )
    }
