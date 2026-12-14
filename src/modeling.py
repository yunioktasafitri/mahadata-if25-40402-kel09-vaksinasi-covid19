"""Latih tiga model dan hitung prediksi pembanding pada panel yang sama."""

from time import perf_counter
from pyspark.ml import Pipeline
from pyspark.ml.feature import (
    Imputer,
    StringIndexer,
    OneHotEncoder,
    VectorAssembler,
    StandardScaler,
)
from pyspark.ml.regression import LinearRegression, RandomForestRegressor, GBTRegressor
from .ingest import CFG, STATIC


def predict(df):
    """Fit semua transformasi hanya pada bagian latih."""
    train = df.where("split='latih'")
    cols = ["vaks_1dosis", "vaks_penuh", "stringency", *STATIC]
    filled = [c + "_imp" for c in cols]
    variables = ["kasus_pjm", "lag1", "lag2", "lag3", "ma4", *filled, "benua"]
    pre = Pipeline(
        stages=[
            Imputer(inputCols=cols, outputCols=filled, strategy="median"),
            StringIndexer(inputCol="continent", outputCol="idx", handleInvalid="keep"),
            OneHotEncoder(inputCols=["idx"], outputCols=["benua"]),
            VectorAssembler(inputCols=variables, outputCol="features"),
            VectorAssembler(
                inputCols=[v for v in variables if v != "ma4"], outputCol="lr_raw"
            ),
            StandardScaler(inputCol="lr_raw", outputCol="scaled"),
        ]
    ).fit(train)
    panel = pre.transform(df).cache()
    panel.count()
    models = {
        "LR": LinearRegression(featuresCol="scaled", labelCol="target", regParam=0.01),
        "RF": RandomForestRegressor(
            numTrees=50, maxDepth=5, seed=CFG["seed"], labelCol="target"
        ),
        "GBT": GBTRegressor(
            maxIter=20, maxDepth=5, seed=CFG["seed"], labelCol="target"
        ),
    }
    out = panel.select(
        "iso_code",
        "location",
        "continent",
        "minggu",
        "tanggal_target",
        "split",
        "target",
        "kasus_pjm",
        "vaks_penuh",
        "kematian_pjm",
    ).toPandas()
    out["Baseline"] = out.kasus_pjm
    times = {"Baseline": 0}
    for name, est in models.items():
        start = perf_counter()
        fitted = est.fit(panel.where("split='latih'"))
        preds = (
            fitted.transform(panel)
            .select("iso_code", "minggu", "prediction")
            .toPandas()
        )
        times[name] = round(perf_counter() - start, 3)
        out = out.merge(
            preds.rename(columns={"prediction": name}),
            on=["iso_code", "minggu"],
            validate="one_to_one",
            how="left",
        )
    return out.sort_values(["iso_code", "minggu"]), times
