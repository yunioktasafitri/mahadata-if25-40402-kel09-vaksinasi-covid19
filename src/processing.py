"""Bentuk panel mingguan dan target satu minggu ke depan."""

from pyspark.sql import Window, functions as F
from .ingest import STATIC, VAX, CFG


def weekly(df):
    """Teruskan catatan terakhir tanpa menganggap data awal kosong sebagai nol."""
    w = (
        Window.partitionBy("iso_code")
        .orderBy("date")
        .rowsBetween(Window.unboundedPreceding, 0)
    )
    for c in VAX + ["stringency_index"]:
        df = df.withColumn(c, F.last(c, ignorenulls=True).over(w))
    for c in VAX:
        df = df.withColumn(c, F.when(F.col(c) > 100, 100).otherwise(F.col(c)))
    df = df.withColumn("minggu", F.date_trunc("week", "date").cast("date"))
    return (
        df.groupBy("iso_code", "location", "continent", "minggu")
        .agg(
            F.countDistinct("date").alias("hari"),
            F.count("new_cases").alias("n_kasus"),
            F.sum("new_cases").alias("kasus"),
            F.when(F.count("new_deaths") == 7, F.sum("new_deaths")).alias("kematian"),
            F.max("population").alias("pop"),
            F.avg("stringency_index").alias("stringency"),
            *[
                F.max_by(c, "date").alias(k)
                for c, k in zip(VAX, ["vaks_1dosis", "vaks_penuh"])
            ],
            *[F.max(c).alias(c) for c in STATIC],
        )
        .where("hari=7 AND pop>0 AND continent IS NOT NULL")
        .withColumn(
            "kasus_pjm",
            F.when(F.col("n_kasus") == 7, F.col("kasus") * 1e6 / F.col("pop")),
        )
        .withColumn("kematian_pjm", F.col("kematian") * 1e6 / F.col("pop"))
    )


def features(df):
    """Hanya gunakan lima minggu berurutan dengan kasus lengkap."""
    w = Window.partitionBy("iso_code").orderBy("minggu")
    for i in range(1, 4):
        df = df.withColumn(f"lag{i}", F.lag("kasus_pjm", i).over(w))
    return (
        df.withColumn("ma4", F.avg("kasus_pjm").over(w.rowsBetween(-3, 0)))
        .withColumn("awal", F.lag("minggu", 3).over(w))
        .withColumn("tanggal_target", F.lead("minggu").over(w))
        .withColumn("target", F.lead("kasus_pjm").over(w))
        .where("datediff(tanggal_target,minggu)=7 AND datediff(minggu,awal)=21")
        .dropna(subset=["kasus_pjm", "lag1", "lag2", "lag3", "target"])
    )


def split(df):
    """Bagi berdasarkan Senin target, bukan pengacakan baris."""
    dates = [
        r[0]
        for r in df.select("tanggal_target")
        .distinct()
        .orderBy("tanggal_target")
        .collect()
    ]
    if len(dates) < 6:
        raise ValueError("Minimal enam minggu target")
    a, b = [dates[int(len(dates) * CFG[c])] for c in ("latih", "awal_uji")]
    return df.withColumn(
        "split",
        F.when(F.col("tanggal_target") < a, "latih")
        .when(F.col("tanggal_target") < b, "validasi")
        .otherwise("uji"),
    )
