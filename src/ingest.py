"""Baca subset OWID dan tolak kunci lokasi-waktu yang ambigu."""

import json
from pathlib import Path
from pyspark.sql import SparkSession, functions as F

CFG = json.loads(Path("config/pipeline.json").read_text())
STATIC = "median_age aged_65_older gdp_per_capita population_density".split()
VAX = ["people_vaccinated_per_hundred", "people_fully_vaccinated_per_hundred"]


def session(n):
    """Jalankan Spark lokal dengan jumlah thread eksplisit."""
    return (
        SparkSession.builder.master(f"local[{n}]")
        .appName("Kel09")
        .config("spark.ui.enabled", "false")
        .config("spark.sql.shuffle.partitions", CFG["partisi"])
        .config("spark.sql.adaptive.enabled", "false")
        .getOrCreate()
    )


def read(spark, path):
    """Ambil CSV, pertahankan Kosovo dan singkirkan agregat OWID."""
    df = spark.read.csv(str(path), header=True, mode="FAILFAST")
    numbers = [
        "new_cases",
        "new_deaths",
        "population",
        "stringency_index",
        *VAX,
        *STATIC,
    ]
    df = df.select(
        "iso_code",
        "location",
        "continent",
        F.to_date("date").alias("date"),
        *[
            F.nanvl(F.col(c).cast("double"), F.lit(None).cast("double")).alias(c)
            for c in numbers
        ],
    )
    df = df.where(
        ~F.col("iso_code").startswith("OWID_") | (F.col("iso_code") == "OWID_KOS")
    )
    if df.where("date is null").take(1):
        raise ValueError("Tanggal OWID kosong")
    df = df.where(F.col("date").between(CFG["mulai"], CFG["akhir"]))
    if df.groupBy("iso_code", "date").count().where("count > 1").take(1):
        raise ValueError("Duplikat ISO dan tanggal")
    return df
