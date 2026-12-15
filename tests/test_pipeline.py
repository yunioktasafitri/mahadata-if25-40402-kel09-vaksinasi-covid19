import unittest
from datetime import date, timedelta
import pandas as pd
from pyspark.sql import functions as F
from src.ingest import session, read
from src.processing import weekly, features, split
from src.run_eval import metrics, correlations


class Metrics(unittest.TestCase):
    def test_metrics(self):
        self.assertEqual(metrics([1, 3], [2, 2]), dict(n=2, rmse=1, mae=1, r2=0))

    def test_missing(self):
        with self.assertRaises(ValueError):
            metrics([1, 3], [2, float("nan")])

    def test_rank(self):
        a = pd.DataFrame(
            dict(
                minggu=["2021-01-04"] * 3,
                continent=["A"] * 3,
                iso_code=list("ABC"),
                vaks_penuh=[1, 2, 3],
                kasus_pjm=[3, 2, 1],
                kematian_pjm=[1, 1, 1],
            )
        )
        r = correlations(a)
        self.assertAlmostEqual(r.rho.iloc[0], -1)
        self.assertTrue(pd.isna(r.rho.iloc[1]))


class Panel(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.spark = session(2)
        cls.df = read(cls.spark, "data/sample/owid-covid-data.csv").where(
            "iso_code='X00'"
        )

    @classmethod
    def tearDownClass(cls):
        cls.spark.stop()

    def test_missing_case(self):
        df = self.df.withColumn(
            "new_cases", F.when(F.col("date") != "2021-01-04", F.col("new_cases"))
        )
        self.assertIsNone(weekly(df).orderBy("minggu").first().kasus_pjm)

    def test_gap(self):
        p = weekly(self.df).where("minggu!='2021-02-01'")
        self.assertEqual(features(p).count(), 17)

    def test_split(self):
        rows = split(features(weekly(self.df))).orderBy("minggu").collect()
        self.assertEqual(len(rows), 22)
        self.assertEqual(rows[0].tanggal_target, date(2021, 2, 1))
        self.assertTrue(
            all(r.tanggal_target - r.minggu == timedelta(days=7) for r in rows)
        )
        self.assertEqual(
            list(dict.fromkeys(r.split for r in rows)), ["latih", "validasi", "uji"]
        )
