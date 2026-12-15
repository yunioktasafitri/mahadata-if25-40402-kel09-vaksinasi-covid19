"""Hitung ulang hasil lama dari ekspor tim tanpa pelatihan baru."""

from pathlib import Path
import numpy as np
import pandas as pd
from .run_eval import metrics, MODELS
from .dashboard import render


def audit():
    """Cek target, metrik, pengaruh Niue, nilai negatif, dan kualitas WHO."""
    root = Path("data/raw")
    out = Path("results/historis")
    out.mkdir(exist_ok=True, parents=True)
    df = pd.read_csv(root / "dashboard_data.csv", parse_dates=["minggu"]).sort_values(
        ["iso_code", "minggu"]
    )
    df = df.rename(
        columns=dict(zip(["pred_baseline", "pred_lr", "pred_rf", "pred_gbt"], MODELS))
    )
    assert not df.duplicated(["iso_code", "minggu"]).any()
    df["tanggal_target"] = (df.minggu + pd.Timedelta(days=7)).dt.strftime("%Y-%m-%d")
    nxt = df.groupby("iso_code").kasus_pjm.shift(-1)
    assert (df.groupby("iso_code").minggu.diff().dropna().dt.days == 7).all()
    assert np.allclose(nxt.dropna(), df.loc[nxt.notna(), "target"])
    assert np.allclose(df.Baseline, df.kasus_pjm)
    ref = pd.read_csv(root / "metrik_model.csv").set_index("Model")
    records = []
    for s, g in df.groupby("split"):
        for m, k in zip(
            MODELS,
            [
                "Baseline (kasus minggu ini)",
                "Linear Regression",
                "Random Forest",
                "GBT",
            ],
        ):
            v = metrics(g.target, g[m])
            for metric in ["rmse", "mae", "r2"]:
                assert abs(v[metric] - ref.loc[k, metric + "_" + s]) <= 0.000501
            records.append(dict(split=s, model=m, negatif=int((g[m] < 0).sum()), **v))
    pd.DataFrame(records).to_csv(out / "cek_metrik.csv", index=False)
    t = df.query("split=='uji'").copy()
    for by in ["location", "continent"]:
        pd.DataFrame(
            [
                dict(
                    grup=k,
                    model=m,
                    proporsi_sse=((g.target - g[m]) ** 2).sum()
                    / ((t.target - t[m]) ** 2).sum(),
                    **metrics(g.target, g[m]),
                )
                for k, g in t.groupby(by)
                for m in MODELS
            ]
        ).to_csv(out / f"cek_{by}.csv", index=False)
    u = t[t.location != "Niue"]
    pd.DataFrame([dict(model=m, **metrics(u.target, u[m])) for m in MODELS]).to_csv(
        out / "sensitivitas_tanpa_niue.csv", index=False
    )
    render(Path("work"), t, "Baseline", MODELS, "historis")
    w = pd.read_csv(
        root / "WHO-COVID-19-global-data.csv.xls",
        sep=";",
        keep_default_na=False,
        na_values=[""],
    )
    w["tahun"] = pd.to_datetime(w.Date_reported, format="%d/%m/%Y").dt.year
    assert not w.duplicated(["Country", "Date_reported"]).any()
    pd.DataFrame(
        [
            dict(
                periode=y,
                variabel=c,
                n=len(g),
                kosong=g[c].isna().sum(),
                negatif=(g[c] < 0).sum(),
            )
            for y, g in [
                ("semua", w),
                ("2021-2023", w[w.tahun.between(2021, 2023)]),
                *w.groupby("tahun"),
            ]
            for c in ["New_cases", "New_deaths"]
        ]
    ).to_csv(out / "cek_who.csv", index=False)
    print(len(df), len(nxt.dropna()), "target terkonfirmasi, metrik sesuai")


if __name__ == "__main__":
    Path("work").mkdir(exist_ok=True)
    audit()
