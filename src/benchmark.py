"""Ukur agregasi yang sama pada tiga konfigurasi lokal."""

from time import perf_counter
from statistics import median
from pathlib import Path
import csv, sys
from .ingest import session, read
from .processing import weekly


def measure(mode, n):
    """Abaikan pemanasan, gunakan tiga pengukuran dan validasi hasil."""
    spark = session(n)
    try:
        df = read(spark, Path("data") / mode / "owid-covid-data.csv").cache()
        df.count()
        values = []
        for i in range(4):
            start = perf_counter()
            result = (
                weekly(df.repartition(4))
                .selectExpr(
                    "count(*)",
                    "sum(kasus_pjm)",
                    "sum(kematian_pjm)",
                    "sum(vaks_1dosis)",
                )
                .first()
            )
            values.append(round(perf_counter() - start, 5))
        if not result[0]:
            raise ValueError("Panel kosong")
        return [
            n,
            *values[1:],
            median(values[1:]),
            result[0],
            *[round(x, 3) if x is not None else "" for x in result[1:]],
        ]
    finally:
        spark.stop()


if __name__ == "__main__":
    mode = sys.argv[1]
    folder = Path("results") / ("demo" if mode == "sample" else "asli")
    folder.mkdir(parents=True, exist_ok=True)
    rows = [measure(mode, n) for n in (1, 2, 4)]
    if any(r[5:] != rows[0][5:] for r in rows):
        raise ValueError("Hasil agregasi berbeda")
    with (folder / "kinerja.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            "threads detik1 detik2 detik3 median_detik minggu_negara cek_kasus cek_kematian cek_vaks speedup".split()
        )
        for r in rows:
            w.writerow(r + [round(rows[0][4] / r[4], 3)])
