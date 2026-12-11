
import unittest
import tempfile
import gzip
from pathlib import Path

from analysis.fastq_analyzer import analyze_fastq


class TestFastqAnalyzer(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.folder = Path(self.temp.name)

    def tearDown(self):
        self.temp.cleanup()

    def create_fastq(self, content):
        path = self.folder / "sample.fastq"
        path.write_text(content, encoding="ascii")
        return path

    def analyze_sample(self):
        path = self.create_fastq(
            "@read1\nATGCATGC\n+\nIIIIIIII\n"
            "@read2\nGGCCATNN\n+\nIIIIIIII\n"
        )
        return analyze_fastq(path)

    def test_read_count(self):
        self.assertEqual(self.analyze_sample()["reads"], 2)

    def test_total_bases(self):
        self.assertEqual(self.analyze_sample()["total_bases"], 16)

    def test_gc_content(self):
        self.assertEqual(self.analyze_sample()["gc_content"], 50.0)

    def test_quality_score(self):
        self.assertEqual(self.analyze_sample()["quality_score"], 40.0)

    def test_ambiguous_bases(self):
        self.assertEqual(self.analyze_sample()["ambiguous_bases"], 2)

    def test_average_read_length(self):
        self.assertEqual(self.analyze_sample()["average_read_length"], 8.0)

    def test_q20(self):
        self.assertEqual(self.analyze_sample()["q20"], 100.0)

    def test_q30(self):
        self.assertEqual(self.analyze_sample()["q30"], 100.0)

    def test_empty_file(self):
        path = self.create_fastq("")
        with self.assertRaises(ValueError):
            analyze_fastq(path)

    def test_invalid_nucleotide(self):
        path = self.create_fastq("@read1\nATGX\n+\nIIII\n")
        with self.assertRaises(ValueError):
            analyze_fastq(path)

    def test_invalid_fastq_format(self):
        path = self.create_fastq("Invalid FASTQ content")
        with self.assertRaises(ValueError):
            analyze_fastq(path)

    def test_quality_length_mismatch(self):
        path = self.create_fastq("@read1\nATGC\n+\nII\n")
        with self.assertRaises(ValueError):
            analyze_fastq(path)

    def test_lowercase_sequence(self):
        path = self.create_fastq("@read1\natgc\n+\nIIII\n")
        self.assertEqual(analyze_fastq(path)["gc_content"], 50.0)

    def test_zero_gc_content(self):
        path = self.create_fastq("@read1\nATAT\n+\nIIII\n")
        self.assertEqual(analyze_fastq(path)["gc_content"], 0.0)

    def test_full_gc_content(self):
        path = self.create_fastq("@read1\nGCGC\n+\nIIII\n")
        self.assertEqual(analyze_fastq(path)["gc_content"], 100.0)

    def test_low_quality(self):
        path = self.create_fastq("@read1\nATGC\n+\n!!!!\n")
        result = analyze_fastq(path)
        self.assertEqual(result["quality_score"], 0.0)
        self.assertEqual(result["q20"], 0.0)
        self.assertEqual(result["q30"], 0.0)

    def test_quality_thresholds(self):
        path = self.create_fastq("@read1\nATGC\n+\n!5?I\n")
        result = analyze_fastq(path)
        self.assertEqual(result["q20"], 75.0)
        self.assertEqual(result["q30"], 50.0)

    def test_gzip_fastq(self):
        path = self.folder / "sample.fastq.gz"

        with gzip.open(path, "wt", encoding="ascii") as file:
            file.write("@read1\nATGC\n+\nIIII\n")

        result = analyze_fastq(path)
        self.assertEqual(result["reads"], 1)
        self.assertEqual(result["total_bases"], 4)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            analyze_fastq(self.folder / "missing.fastq")


if __name__ == "__main__":
    unittest.main()
