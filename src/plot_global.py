"""Visualisasi seri global OWID, tanpa penjumlahan ganda wilayah."""

import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path


def plot():
    """Gambarkan kasus bulanan dan cakupan pada tanggal penutup."""
    path = Path("results/asli")
    df = pd.read_csv(path / "global.csv")
    fig, axes = plt.subplots(2, 1, figsize=(10, 5.8), sharex=True)
    fig.subplots_adjust(left=0.1, right=0.97, bottom=0.16, top=0.82, hspace=0.43)
    fig.text(
        0.10,
        0.92,
        "Kasus dan cakupan vaksinasi dunia",
        fontsize=19,
        weight="bold",
        color="#12334a",
    )
    axes[0].bar(df.index, df.kasus / 1e6, color="#166b85")
    axes[1].plot(df.index, df.cakupan_satu_dosis, color="#087958", lw=2.5)
    for ax, title in zip(
        axes,
        [
            "Kasus baru per bulan (juta)",
            "Penduduk dengan sedikitnya satu dosis pada akhir periode (%)",
        ],
    ):
        ax.set_title(title, loc="left", fontsize=11)
        ax.spines[:].set_visible(False)
        ax.yaxis.grid(alpha=0.22)
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6)
        ax.set_xlim(-0.6, len(df) - 0.4)
        ax.set_ylim(bottom=0)
    axes[1].set_ylim(0, 80)
    axes[1].set_xticks(
        [0, 6, 12, 18, 24, 29],
        ["Jan 2021", "Jul 2021", "Jan 2022", "Jul 2022", "Jan 2023", "Jun 2023"],
    )
    fig.text(
        0.1,
        0.035,
        "Sumber: OWID, seri World (OWID_WRL). Juni 2023 hanya mencakup tanggal 1–25.",
        fontsize=10,
        color="#445c6e",
    )
    fig.savefig(path / "global.png", dpi=170)
    plt.close(fig)


if __name__ == "__main__":
    plot()
