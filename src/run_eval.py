"""Evaluasi prediksi dan hubungan ekologis deskriptif."""

from pathlib import Path
import json, sys
import numpy as np
import pandas as pd
from .dashboard import render

MODELS = ["Baseline", "LR", "RF", "GBT"]


def metrics(y, p):
    """Hitung galat per juta dan R², kosong jika target konstan."""
    y, p = np.asarray(y, float), np.asarray(p, float)
    if not len(y) or not np.isfinite([y, p]).all():
        raise ValueError("Nilai prediksi/target tidak lengkap")
    e = y - p
    den = ((y - y.mean()) ** 2).sum()
    return dict(
        n=len(y),
        rmse=np.sqrt(np.mean(e**2)),
        mae=np.abs(e).mean(),
        r2=1 - (e**2).sum() / den if den else np.nan,
    )


def correlations(panel):
    """Satu pasangan per negara dan indikator per tahun, minimal tiga negara."""
    panel["tahun"] = pd.to_datetime(panel.minggu).dt.year
    rows = []
    for (year, continent), g in panel.groupby(["tahun", "continent"]):
        for c in ["kasus_pjm", "kematian_pjm"]:
            a = (
                g.dropna(subset=["vaks_penuh", c])
                .groupby("iso_code")[["vaks_penuh", c]]
                .mean()
            )
            r = a.rank(method="average")
            rho = (
                r.iloc[:, 0].corr(r.iloc[:, 1])
                if len(a) >= 3 and r.nunique().min() > 1
                else np.nan
            )
            rows.append(
                dict(tahun=year, benua=continent, indikator=c, n=len(a), rho=rho)
            )
    return pd.DataFrame(rows)


def main(mode):
    """Pilih menurut validasi, lalu laporkan uji untuk semua model."""
    folder = Path("results") / ("demo" if mode == "sample" else "asli")
    meta = json.loads((folder / "run.json").read_text())
    if meta["mode"] != mode:
        raise ValueError("Mode berbeda")
    df = pd.read_csv(folder / "prediksi.csv")
    scores = pd.DataFrame(
        [
            dict(split=s, model=m, **metrics(g.target, g[m]))
            for s, g in df.groupby("split")
            for m in MODELS
        ]
    )
    winner = (
        scores.query("split=='validasi'").sort_values(["rmse", "mae"]).iloc[0].model
    )
    scores["pilihan_validasi"] = scores.model == winner
    scores.to_csv(folder / "metrik.csv", index=False)
    test = df.query("split=='uji'").copy()
    for by in ["continent", "location"]:
        pd.DataFrame(
            [
                dict(grup=k, model=m, **metrics(g.target, g[m]))
                for k, g in test.groupby(by)
                for m in MODELS
            ]
        ).to_csv(folder / f"galat_{by}.csv", index=False)
    correlations(pd.read_csv(folder / "mingguan.csv")).to_csv(
        folder / "spearman.csv", index=False
    )
    render(folder, test, winner, MODELS, mode)
    print(scores.to_string(index=False))


if __name__ == "__main__":
    main(sys.argv[1])
