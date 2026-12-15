"""Jalankan eksperimen OWID dan simpan bukti eksekusi."""

import sys, hashlib, json, platform, time
from pathlib import Path
from .ingest import session, read, CFG
from .processing import weekly, features, split
from .modeling import predict


def main(mode):
    """Pisahkan seluruh keluaran sampel dari keluaran empiris."""
    start = time.perf_counter()
    path = Path("data") / mode / "owid-covid-data.csv"
    if not path.exists():
        raise FileNotFoundError(f"Siapkan {path} sesuai data/README.md")
    folder = Path("results") / ("demo" if mode == "sample" else "asli")
    folder.mkdir(exist_ok=True, parents=True)
    (folder / "run.json").unlink(missing_ok=True)
    spark = session(CFG["threads"])
    try:
        df = read(spark, path).cache()
        n = df.count()
        parquet = f"work/{mode}/panel.parquet"
        weekly(df).write.mode("overwrite").parquet(parquet)
        panel = spark.read.parquet(parquet).cache()
        panel.orderBy("iso_code", "minggu").toPandas().to_csv(
            folder / "mingguan.csv", index=False
        )
        data = split(features(panel)).cache()
        out, times = predict(data)
        out.to_csv(folder / "prediksi.csv", index=False)
        meta = dict(
            mode=mode,
            sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
            spark=spark.version,
            os=platform.platform(),
            python=platform.python_version(),
            config=CFG,
            baris_disaring=n,
            split=out["split"].value_counts().to_dict(),
            model_detik=times,
            detik=round(time.perf_counter() - start, 2),
        )
        (folder / "run.json").write_text(json.dumps(meta, indent=2) + "\n")
        print(meta)
    finally:
        spark.stop()


if __name__ == "__main__":
    main(sys.argv[1])
