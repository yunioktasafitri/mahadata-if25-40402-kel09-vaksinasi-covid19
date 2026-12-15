"""Verifikasi panel Spark dari CSV asli dan bandingkan dua protokol pada kunci sama."""

from pathlib import Path
import pandas as pd
import numpy as np
from .run_eval import metrics, MODELS


def verify():
    """Periksa semua target lama dan baru dari data harian tanpa imputasi kasus."""
    src = Path("data/raw")
    folder = Path("results/asli")
    old = pd.read_csv(src / "dashboard_data.csv", parse_dates=["minggu"]).rename(
        columns=dict(zip(["pred_baseline", "pred_lr", "pred_rf", "pred_gbt"], MODELS))
    )
    old["tanggal_target"] = old.minggu + pd.Timedelta(days=7)
    now = pd.read_csv(folder / "prediksi.csv", parse_dates=["minggu", "tanggal_target"])
    daily = pd.read_csv(
        src / "owid-covid-data.csv",
        usecols=[
            "iso_code",
            "date",
            "population",
            "new_cases",
            "new_deaths",
            "people_vaccinated_per_hundred",
        ],
        parse_dates=["date"],
    )
    assert not daily.duplicated(["iso_code", "date"]).any()
    world = daily[daily.iso_code == "OWID_WRL"].sort_values("date")
    world = world[world.date.dt.year >= 2021]
    world.groupby(world.date.dt.strftime("%Y-%m")).agg(
        tanggal=("date", "max"),
        kasus=("new_cases", "sum"),
        cakupan_satu_dosis=("people_vaccinated_per_hundred", "last"),
    ).to_csv(folder / "global.csv")
    daily["minggu"] = daily.date - pd.to_timedelta(daily.date.dt.weekday, unit="D")
    wk = daily.groupby(["iso_code", "minggu"]).agg(
        n=("new_cases", "count"), kasus=("new_cases", "sum"), pop=("population", "max")
    )
    wk["pjm"] = wk.kasus * 1e6 / wk["pop"]
    summary = []
    for name, x in [("awal", old), ("revisi", now)]:
        assert (x.tanggal_target - x.minggu).dt.days.eq(7).all()
        for field, col in [("minggu", "kasus_pjm"), ("tanggal_target", "target")]:
            check = wk.reindex(pd.MultiIndex.from_arrays([x.iso_code, x[field]]))
            assert np.allclose(check.pjm, x[col])
            summary.append(
                dict(
                    versi=name,
                    jenis=field,
                    baris=len(x),
                    kurang_7=int(check.n.lt(7).sum()),
                )
            )
            if name == "revisi":
                assert check.n.eq(7).all()
    pd.DataFrame(summary).to_csv(folder / "cek_target.csv", index=False)
    key = ["iso_code", "tanggal_target"]
    same = old.query("split=='uji'").merge(
        now.query("split=='uji'"), on=key, suffixes=("_awal", "_revisi"), validate="1:1"
    )
    assert np.allclose(same.target_awal, same.target_revisi)
    pd.DataFrame(
        [
            dict(versi=s, model=m, **metrics(same.target_awal, same[m + "_" + s]))
            for s in ("awal", "revisi")
            for m in MODELS
        ]
    ).to_csv(folder / "uji_setara.csv", index=False)
    print(len(same), same.tanggal_target.min(), same.tanggal_target.max())
    coverage = pd.read_csv(folder / "perbandingan.csv")
    complete = coverage.dropna(
        subset=["selisih_kasus", "kematian_who", "selisih_vaks_pp", "kematian_pjm"]
    )
    print("Kunci dan nilai lengkap", len(complete), complete.iso_code.nunique())
    print("Prediksi negatif", now.query("split=='uji'")[MODELS].lt(0).sum())
    now.groupby("split").agg(
        awal=("tanggal_target", "min"),
        akhir=("tanggal_target", "max"),
        jumlah_minggu=("tanggal_target", "nunique"),
        wilayah=("iso_code", "nunique"),
        baris=("target", "size"),
    ).to_csv(folder / "pembagian.csv")


if __name__ == "__main__":
    verify()
