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

    def test_income_converts_each_common_year_at_its_own_rate(self):
        import pandas as pd

        from dashboard.comparison import common_finances

        years = [2021, 2022, 2023, 2024, 2025]
        upv = pd.DataFrame({"AÑO": years, "INGRESOS_RECONOCIDOS": [2_000_000] * 5})
        kth = pd.DataFrame({"AÑO": years[1:], "INGRESOS_TOTALES_EUR": [3_000_000] * 4})
        chalmers = pd.DataFrame({"AÑO": years, "INGRESOS_GRUPO_MSEK": [120, 120, None, 120, 120]})
        rates = pd.DataFrame({"AÑO": years, "SEK_POR_EUR": [10, 10, 10, 12, 0]})
        result = common_finances(upv, kth, chalmers, rates, "ingresos")
        self.assertEqual(result["AÑO"].tolist(), [2022, 2024])
        self.assertEqual(result["Chalmers"].tolist(), [12, 10])
        self.assertEqual(result["UPV"].tolist(), [2, 2])
        self.assertEqual(result["KTH"].tolist(), [3, 3])

    def test_expense_series_matches_consolidated_accounts(self):
        from dashboard.comparison import common_finances

        frames = [data_loader.load_table(key) for key in ("liquidacion", "kth_economia", "chalmers", "cambio_anual")]
        expenses = common_finances(*frames, "gastos")
        self.assertEqual(expenses["AÑO"].tolist(), list(range(2019, 2025)))
        self.assertEqual(expenses["Chalmers (MSEK)"].tolist(), [4191.307, 4205.332, 3821.797, 4002.093, 4237.491, 4551.193])
        self.assertAlmostEqual(expenses.iloc[-1]["Chalmers"], 4551.193 / 11.433)
        self.assertAlmostEqual(expenses.iloc[-1]["UPV"], 457.07256658)
