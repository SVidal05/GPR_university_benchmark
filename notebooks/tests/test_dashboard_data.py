import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dashboard import data_loader


class DashboardDataTests(unittest.TestCase):
    def test_published_tables_match_contract(self):
        for key in data_loader.FILES:
            with self.subTest(key=key):
                self.assertFalse(data_loader.load_table(key).empty)

    def test_missing_empty_and_invalid_files(self):
        with tempfile.TemporaryDirectory() as temp, patch.object(data_loader, "DATA_DIR", Path(temp)):
            key = "liquidacion"
            self.assertIsNone(data_loader.load_table(key))
            path = Path(temp) / data_loader.FILES[key]
            path.write_text("AÑO,GASTO_EJECUTADO,INGRESOS_RECONOCIDOS\n", encoding="utf-8")
            self.assertTrue(data_loader.load_table(key).empty)
            path.write_text("AÑO,IMPORTE\n2024,10\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "faltan columnas"):
                data_loader.load_table(key)

    def test_chalmers_academic_years(self):
        data = data_loader.load_table("chalmers_movilidad").set_index("CURSO")
        self.assertEqual(data.loc["2023-24", "MOVILIDAD_ENTRANTE"], 368 + 264)
        self.assertEqual(data.loc["2024-25", "MOVILIDAD_SALIENTE"], 310 + 183)
        annual = data_loader.load_table("chalmers").set_index("AÑO")
        self.assertTrue(annual.loc[[2023], "HST"].isna().all())
