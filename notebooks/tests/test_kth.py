import sys
import tempfile
import unittest
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from notebooks.scripts.build_kth import build


class KTHTests(unittest.TestCase):
    def test_rebuild_matches_committed_data(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp)
            tables = build(ROOT/'data/raw/kth',out)
            self.assertEqual(len(tables),10)
            for name in tables:
                with self.subTest(file=name):
                    actual = pd.read_csv(out/name)
                    expected = pd.read_csv(ROOT/'data/processed/kth'/name)
                    pd.testing.assert_frame_equal(actual,expected,check_dtype=False,rtol=1e-10,atol=1e-6)

if __name__ == '__main__': unittest.main()
