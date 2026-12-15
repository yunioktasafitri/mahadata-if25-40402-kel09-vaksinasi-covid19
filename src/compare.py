"""Cocokkan panel OWID dengan dua sumber pembanding pada minggu yang sama."""

import sys
from pathlib import Path
import pandas as pd
import pycountry

KEY = ["iso_code", "minggu"]


def monday(d):
    """Asumsikan tanggal WHO adalah Minggu penutup pekan."""
    return d - pd.to_timedelta(d.dt.weekday, unit="D")


def compare(mode):
    """Gabungan kiri untuk audit, tanpa menambah kasus antarpenyedia."""
    root = Path("data") / mode
    dest = Path("results") / ("demo" if mode == "sample" else "asli")
    panel = pd.read_csv(dest / "mingguan.csv", parse_dates=["minggu"])
    who = pd.read_csv(
        root / "WHO-COVID-19-global-data.csv.xls",
        sep=";",
        keep_default_na=False,
        na_values=[""],
    )
    mapping = {c.alpha_2: c.alpha_3 for c in pycountry.countries}
    mapping["XK"] = "OWID_KOS"  # Penyesuaian khusus Kosovo berdasarkan nama di WHO
    if mode == "sample":
        mapping = {f"X{i}": f"X{i:02}" for i in range(8)}
    who["iso_code"] = who.Country_code.map(mapping)
    who.loc[who.iso_code.isna(), ["Country_code"]].drop_duplicates().to_csv(
        dest / "who_tanpa_iso.csv", index=False
    )
    who = who.dropna(subset=["iso_code"]).copy()
    dates = pd.to_datetime(who.Date_reported, format="%d/%m/%Y")
    if dates.isna().any() or (dates.dt.weekday != 6).any():
        raise ValueError("Periksa definisi minggu WHO sebelum mencocokkan")
    who["minggu"] = monday(dates)
    who = who.rename(columns={"New_cases": "kasus_who", "New_deaths": "kematian_who"})
    vx = pd.read_csv(root / "country_vaccinations.csv.xls", parse_dates=["date"])
    vx = vx.dropna(
        subset=["iso_code", "date", "people_fully_vaccinated_per_hundred"]
    ).copy()
    if vx.duplicated(["iso_code", "date"]).any():
        raise ValueError("Duplikat vaksinasi ISO dan tanggal")
    vx["minggu"] = monday(vx.date)
    vx = (
        vx.sort_values("date")
        .drop_duplicates(KEY, keep="last")
        .rename(
            columns={
                "people_fully_vaccinated_per_hundred": "vaks_penuh_vax",
                "date": "tanggal_vax",
            }
        )
    )
    out = panel.merge(
        who[KEY + ["kasus_who", "kematian_who"]],
        on=KEY,
        how="left",
        validate="1:1",
        indicator="status_who",
    )
    out = out.merge(
        vx[KEY + ["tanggal_vax", "vaks_penuh_vax"]],
        on=KEY,
        how="left",
        validate="1:1",
        indicator="status_vax",
    )
    out["selisih_kasus"] = out.kasus.where(out.n_kasus == 7) - out.kasus_who
    out["selisih_vaks_pp"] = out.vaks_penuh - out.vaks_penuh_vax
    out.to_csv(dest / "perbandingan.csv", index=False)
    counts = out.groupby(["status_who", "status_vax"], observed=True).size()
    counts.to_csv(dest / "cakupan.csv", header=["jumlah"])
    print(counts)


if __name__ == "__main__":
    compare(sys.argv[1])
