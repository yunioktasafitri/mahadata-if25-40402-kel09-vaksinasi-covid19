"""Jalankan dari akar repo atau salin ke sel setelah perhitungan rho di Colab."""
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def peta_korelasi(rho, dest, indikator, judul, berkas):
    """Plot enam benua dan tiga tahun dari tabel Spearman data asli."""
    area = ["Africa","Asia","Europe","North America","Oceania","South America"]
    nama = ["Afrika","Asia","Eropa","Amerika Utara","Oseania","Amerika Selatan"]
    data = rho[rho.indikator.eq(indikator)]
    def matriks(k):
        return data.pivot(index="benua",columns="tahun",values=k).loc[area,[2021,2022,2023]]
    nilai, n = matriks("rho"), matriks("n")
    assert nilai.notna().all().all() and n.notna().all().all()
    fig=plt.figure(figsize=(10,6.5),facecolor="white")
    ink="#12334a"
    fig.text(.035,.927,judul,fontsize=21,weight="bold",color=ink)
    fig.text(.036,.867,"Korelasi Spearman antarnegara atau wilayah berdasarkan rerata mingguan",fontsize=13,color="#344d60")
    ax=fig.add_axes([.212,.15,.64,.62])
    im=ax.imshow(nilai.to_numpy(),vmin=-1,vmax=1,cmap="RdBu_r",aspect="auto")
    ax.set_xticks(range(3),["2021","2022","2023 (parsial)"],fontsize=14,color=ink)
    ax.xaxis.tick_top()
    ax.set_yticks(range(6),nama,fontsize=14,color=ink)
    ax.tick_params(length=0,pad=9)
    ax.spines[:].set_visible(False)
    for y in range(6):
        for x in range(3):
            v=nilai.iloc[y,x]
            rgb=np.array(im.cmap(im.norm(v))[:3])
            luminansi=np.dot(np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4),[.2126,.7152,.0722])
            color="white" if luminansi<.179 else "black"
            ax.text(x,y-.115,f"{v:.3f}".replace(".",",").replace("-","−"),va="center",ha="center",color=color,weight="bold",fontsize=17)
            ax.text(x,y+.217,f"n = {int(n.iloc[y,x])}",va="center",ha="center",color=color,fontsize=11)
    ax.hlines([i+.5 for i in range(5)],-.5,2.5,color="white",lw=1.6)
    ax.vlines([.5,1.5],-.5,5.5,color="white",lw=1.6)
    cb=fig.colorbar(im,cax=fig.add_axes([.88,.15,.019,.62]),ticks=[-1,-.5,0,.5,1])
    cb.ax.set_yticklabels(["−1","−0,5","0","0,5","1"])
    cb.ax.set_title("ρ",fontsize=16,color=ink)
    cb.outline.set_visible(False)
    cb.ax.tick_params(labelsize=12,length=3,colors=ink)
    fig.text(.035,.075,"n = jumlah negara atau wilayah. Setiap wilayah memiliki bobot yang sama.",fontsize=12,color=ink)
    fig.text(.035,.027,"Indikator mingguan per satu juta penduduk. Data 2023 hanya mencakup Januari–Juni.",fontsize=12,color=ink)
    path=Path(dest)/berkas
    fig.savefig(path,dpi=320)
    plt.show()
    plt.close(fig)
    return path


if __name__=="__main__":
    dest=Path("results/asli")
    rho=pd.read_csv(dest/"spearman.csv")
    print(peta_korelasi(rho,dest,"kasus_pjm","Vaksinasi lengkap dan kasus baru COVID-19","Gambar_2_Spearman_Kasus.png"))
    print(peta_korelasi(rho,dest,"kematian_pjm","Vaksinasi lengkap dan kematian COVID-19","Gambar_3_Spearman_Kematian.png"))