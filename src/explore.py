"""Pemeriksaan hubungan pada subset ekspor, tanpa menganggap nol vaksinasi sebagai data pasti."""

import pandas as pd


def run():
    """Bandingkan dua aturan kepekaan dan simpan jumlah wilayah."""
    df = pd.read_csv("data/raw/dashboard_data.csv", parse_dates=["minggu"])
    df["tahun"] = df.minggu.dt.year
    rows = []
    for rule, x in [("semua", df), ("vaks_positif", df[df.vaks_penuh > 0])]:
        for (yr, area), g in x.groupby(["tahun", "continent"]):
            a = g.groupby("iso_code")[["vaks_penuh", "kasus_pjm"]].mean()
            r = a.rank()
            rows.append(
                dict(
                    aturan=rule,
                    tahun=yr,
                    benua=area,
                    n=len(a),
                    minggu_min=g.groupby("iso_code").size().min(),
                    minggu_max=g.groupby("iso_code").size().max(),
                    rho=r.vaks_penuh.corr(r.kasus_pjm),
                )
            )
    pd.DataFrame(rows).to_csv("results/historis/spearman_kasus.csv", index=False)


if __name__ == "__main__":
    run()
