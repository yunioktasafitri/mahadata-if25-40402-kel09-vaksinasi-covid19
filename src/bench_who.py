"""Ukur agregasi paralel Spark pada salinan WHO tim."""

from .ingest import session
from pyspark.sql import functions as F
from statistics import median
from time import perf_counter
import csv


def measure(n):
    """Ukur agregasi negara dan tahun setelah pemanasan."""
    spark = session(n)
    try:
        df = (
            spark.read.csv(
                "data/raw/WHO-COVID-19-global-data.csv.xls", header=True, sep=";"
            )
            .select(
                "Country",
                F.year(F.to_date("Date_reported", "dd/MM/yyyy")).alias("tahun"),
                F.col("New_cases").cast("long").alias("c"),
                F.col("New_deaths").cast("long").alias("d"),
            )
            .where("tahun between 2021 and 2023")
            .cache()
        )
        size = df.count()
        times = []
        for _ in range(4):
            t = perf_counter()
            vals = (
                df.repartition(4)
                .groupBy("Country", "tahun")
                .agg(
                    F.sum("c").alias("kasus"),
                    F.sum("d").alias("kematian"),
                    F.count("c").alias("n"),
                )
                .orderBy("Country", "tahun")
                .collect()
            )
            times.append(round(perf_counter() - t, 5))
        return [n, size, len(vals), *times[1:], median(times[1:])], vals
    finally:
        spark.stop()


if __name__ == "__main__":
    runs = [measure(n) for n in (1, 2, 4)]
    if not runs[0][1] == runs[1][1] == runs[2][1]:
        raise ValueError("Agregat berbeda")
    with open("results/historis/kinerja_who.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "threads baris grup detik1 detik2 detik3 median_detik speedup".split()
        )
        for row, _ in runs:
            w.writerow(row + [round(runs[0][0][-1] / row[-1], 3)])
