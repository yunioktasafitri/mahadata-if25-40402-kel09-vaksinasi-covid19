"""Buat dasbor mandiri dari prediksi uji."""

from pathlib import Path


def render(folder, test, winner, models, mode):
    """Simpan data agregat dalam HTML lokal tanpa layanan eksternal."""
    data = (
        test[["location", "tanggal_target", "target", *models]]
        .to_json(orient="records")
        .replace("<", "\\u003c")
    )
    label = "SIMULASI · DATA SINTETIS" if mode == "sample" else "OWID · DATA UJI"
    html = (
        Path("src/template.html")
        .read_text()
        .replace("@LABEL@", label)
        .replace("@WIN@", winner)
        .replace("@DATA@", data)
    )
    if mode == "historis":
        html = html.replace(
            "Model pilihan berdasarkan RMSE validasi seluruh wilayah adalah",
            "RMSE uji terendah pada eksperimen awal tanpa validasi terpisah dicapai oleh",
        ).replace("OWID · DATA UJI", "OWID · EKSPOR HISTORIS 2023")
    (folder / "dasbor.html").write_text(html)
