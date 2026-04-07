import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import seaborn as sns
import streamlit as st

# ─────────────────────────────────────────
# KONFIGURASI HALAMAN
# ─────────────────────────────────────────
st.set_page_config(
    page_title="Bike Sharing Dashboard",
    page_icon="🚲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─────────────────────────────────────────
# LOAD & PERSIAPAN DATA
# ─────────────────────────────────────────
@st.cache_data
def load_data():
    df_day  = pd.read_csv("dashboard/main_data.csv")
    df_hour = pd.read_csv("data/hour.csv")

    # Konversi datetime
    df_day["dteday"]  = pd.to_datetime(df_day["dteday"])
    df_hour["dteday"] = pd.to_datetime(df_hour["dteday"])

    # Mapping label
    season_map  = {1: "Semi", 2: "Panas", 3: "Gugur", 4: "Dingin"}
    weather_map = {1: "Cerah", 2: "Berkabut", 3: "Hujan Ringan", 4: "Hujan Lebat"}
    weekday_map = {0: "Minggu", 1: "Senin", 2: "Selasa", 3: "Rabu",
                   4: "Kamis", 5: "Jumat", 6: "Sabtu"}
    yr_map      = {0: "2011", 1: "2012"}

    for df in [df_day, df_hour]:
        df["season_label"]  = df["season"].map(season_map)
        df["weather_label"] = df["weathersit"].map(weather_map)
        df["weekday_label"] = df["weekday"].map(weekday_map)
        df["year_label"]    = df["yr"].map(yr_map)

    # Clustering/Binning
    df_day["demand_cluster"] = pd.qcut(
        df_day["cnt"], q=3, labels=["Rendah", "Sedang", "Tinggi"]
    )

    return df_day, df_hour

df_day, df_hour = load_data()

# ─────────────────────────────────────────
# SIDEBAR — FILTER
# ─────────────────────────────────────────
with st.sidebar:
    st.image("https://cdn-icons-png.flaticon.com/512/2972/2972185.png", width=80)
    st.title("🚲 Bike Sharing")
    st.markdown("**Dashboard Analisis Data**")
    st.markdown("---")

    st.subheader("🔍 Filter Data")

    # Filter Tahun
    tahun_options = ["Semua"] + sorted(df_day["year_label"].unique().tolist())
    tahun_pilihan = st.selectbox("Pilih Tahun", tahun_options)

    # Filter Musim
    musim_options = ["Semua"] + ["Semi", "Panas", "Gugur", "Dingin"]
    musim_pilihan = st.multiselect(
        "Pilih Musim",
        options=["Semi", "Panas", "Gugur", "Dingin"],
        default=["Semi", "Panas", "Gugur", "Dingin"]
    )

    # Filter Rentang Tanggal
    min_date = df_day["dteday"].min().date()
    max_date = df_day["dteday"].max().date()
    date_range = st.date_input(
        "Rentang Tanggal",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date
    )

    st.markdown("---")
    st.caption("📊 Proyek Analisis Data\nBike Sharing Dataset (2011–2012)")

# ─────────────────────────────────────────
# FILTER DATA SESUAI PILIHAN
# ─────────────────────────────────────────
df_filtered = df_day.copy()
df_hour_filtered = df_hour.copy()

if tahun_pilihan != "Semua":
    df_filtered = df_filtered[df_filtered["year_label"] == tahun_pilihan]
    df_hour_filtered = df_hour_filtered[df_hour_filtered["year_label"] == tahun_pilihan]

if musim_pilihan:
    df_filtered = df_filtered[df_filtered["season_label"].isin(musim_pilihan)]
    df_hour_filtered = df_hour_filtered[df_hour_filtered["season_label"].isin(musim_pilihan)]

if len(date_range) == 2:
    start_date, end_date = date_range
    df_filtered = df_filtered[
        (df_filtered["dteday"].dt.date >= start_date) &
        (df_filtered["dteday"].dt.date <= end_date)
    ]
    df_hour_filtered = df_hour_filtered[
        (df_hour_filtered["dteday"].dt.date >= start_date) &
        (df_hour_filtered["dteday"].dt.date <= end_date)
    ]

# ─────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────
st.title("🚲 Bike Sharing — Dashboard Analisis Data")
st.markdown("Analisis pola peminjaman sepeda berdasarkan musim, jam, cuaca, dan tipe hari | **2011–2012**")
st.markdown("---")

# ─────────────────────────────────────────
# METRIK UTAMA
# ─────────────────────────────────────────
col1, col2, col3, col4 = st.columns(4)

with col1:
    total = df_filtered["cnt"].sum()
    st.metric("🚲 Total Peminjaman", f"{total:,.0f}")

with col2:
    rata = df_filtered["cnt"].mean()
    st.metric("📊 Rata-rata Harian", f"{rata:,.0f}")

with col3:
    total_casual = df_filtered["casual"].sum()
    st.metric("👤 Total Casual", f"{total_casual:,.0f}")

with col4:
    total_registered = df_filtered["registered"].sum()
    st.metric("🪪 Total Registered", f"{total_registered:,.0f}")

st.markdown("---")

# ─────────────────────────────────────────
# TREN PEMINJAMAN HARIAN
# ─────────────────────────────────────────
st.subheader("📈 Tren Peminjaman Harian")

fig, ax = plt.subplots(figsize=(14, 4))
ax.plot(df_filtered["dteday"], df_filtered["cnt"],
        color="#2196F3", linewidth=1.2, alpha=0.8)
ax.fill_between(df_filtered["dteday"], df_filtered["cnt"], alpha=0.15, color="#2196F3")
ax.set_xlabel("Tanggal", fontsize=10)
ax.set_ylabel("Jumlah Peminjaman", fontsize=10)
ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
ax.spines[["top", "right"]].set_visible(False)
ax.grid(alpha=0.3)
plt.tight_layout()
st.pyplot(fig)
plt.close()

st.markdown("---")

# ─────────────────────────────────────────
# PERTANYAAN 1 — PENGARUH MUSIM
# ─────────────────────────────────────────
st.subheader("🌤️ Pertanyaan 1: Bagaimana Pengaruh Musim terhadap Peminjaman Sepeda?")

season_order  = ["Semi", "Panas", "Gugur", "Dingin"]
season_colors = ["#74c69d", "#f4a261", "#e76f51", "#457b9d"]

season_agg = (
    df_filtered.groupby("season_label")["cnt"]
    .agg(["mean", "sum"])
    .reindex([s for s in season_order if s in df_filtered["season_label"].unique()])
    .reset_index()
)

col_s1, col_s2 = st.columns(2)

with col_s1:
    fig, ax = plt.subplots(figsize=(6, 4))
    colors_used = [season_colors[season_order.index(s)] for s in season_agg["season_label"]]
    bars = ax.bar(season_agg["season_label"], season_agg["mean"],
                  color=colors_used, edgecolor="white", linewidth=1.5, width=0.6)

    for bar in bars:
        h = bar.get_height()
        ax.text(bar.get_x() + bar.get_width() / 2, h + 50,
                f"{h:,.0f}", ha="center", va="bottom", fontsize=10, fontweight="bold")

    # Highlight tertinggi
    if len(season_agg) > 0:
        max_idx = season_agg["mean"].idxmax()
        bars[max_idx].set_edgecolor("#d62728")
        bars[max_idx].set_linewidth(3)

    ax.set_title("Rata-rata Peminjaman Harian per Musim", fontsize=11, fontweight="bold")
    ax.set_xlabel("Musim"); ax.set_ylabel("Rata-rata Peminjaman")
    ax.set_ylim(0, season_agg["mean"].max() * 1.25 if len(season_agg) > 0 else 1)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col_s2:
    fig, ax = plt.subplots(figsize=(6, 4))
    season_data  = [
        df_filtered[df_filtered["season_label"] == s]["cnt"].values
        for s in season_order if s in df_filtered["season_label"].unique()
    ]
    season_labels = [s for s in season_order if s in df_filtered["season_label"].unique()]
    colors_used   = [season_colors[season_order.index(s)] for s in season_labels]

    bp = ax.boxplot(season_data, labels=season_labels, patch_artist=True,
                    medianprops=dict(color="black", linewidth=2),
                    whiskerprops=dict(linewidth=1.5),
                    capprops=dict(linewidth=1.5),
                    flierprops=dict(marker="o", markersize=4, alpha=0.4))

    for patch, color in zip(bp["boxes"], colors_used):
        patch.set_facecolor(color)
        patch.set_alpha(0.8)

    ax.set_title("Distribusi Peminjaman per Musim", fontsize=11, fontweight="bold")
    ax.set_xlabel("Musim"); ax.set_ylabel("Jumlah Peminjaman")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", alpha=0.3)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

# Insight P1
with st.expander("💡 Lihat Insight Pertanyaan 1"):
    if len(season_agg) > 0:
        best_season  = season_agg.loc[season_agg["mean"].idxmax(), "season_label"]
        worst_season = season_agg.loc[season_agg["mean"].idxmin(), "season_label"]
        best_val     = season_agg["mean"].max()
        worst_val    = season_agg["mean"].min()
        st.info(
            f"🏆 **Musim {best_season}** memiliki rata-rata peminjaman tertinggi "
            f"(**{best_val:,.0f}** peminjaman/hari), sedangkan **Musim {worst_season}** "
            f"terendah (**{worst_val:,.0f}** peminjaman/hari). "
            f"Perbedaannya mencapai **{best_val/worst_val:.1f}x lipat**."
        )

st.markdown("---")

# ─────────────────────────────────────────
# PERTANYAAN 2 — POLA JAM & TIPE HARI
# ─────────────────────────────────────────
st.subheader("🕐 Pertanyaan 2: Pola Peminjaman per Jam — Hari Kerja vs Hari Libur")

hourly_workday = (
    df_hour_filtered.groupby(["hr", "workingday"])["cnt"]
    .mean().reset_index()
)
hourly_workday["Tipe Hari"] = hourly_workday["workingday"].map(
    {0: "Libur / Akhir Pekan", 1: "Hari Kerja"}
)

color_map = {"Hari Kerja": "#2196F3", "Libur / Akhir Pekan": "#FF7043"}

col_h1, col_h2 = st.columns([3, 2])

with col_h1:
    fig, ax = plt.subplots(figsize=(9, 4))

    for tipe, group in hourly_workday.groupby("Tipe Hari"):
        ax.plot(group["hr"], group["cnt"], label=tipe,
                color=color_map[tipe], linewidth=2.5, marker="o", markersize=4)
        ax.fill_between(group["hr"], group["cnt"], alpha=0.1, color=color_map[tipe])

    ax.set_title("Rata-rata Peminjaman per Jam", fontsize=11, fontweight="bold")
    ax.set_xlabel("Jam dalam Sehari"); ax.set_ylabel("Rata-rata Peminjaman")
    ax.set_xticks(range(0, 24))
    ax.set_xticklabels([f"{h:02d}:00" for h in range(24)], rotation=45, ha="right", fontsize=7)
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.legend(fontsize=9)
    ax.grid(alpha=0.3)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col_h2:
    fig, ax = plt.subplots(figsize=(5, 4))
    weekday_order = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
    heatmap_data = (
        df_hour_filtered.groupby(["weekday_label", "hr"])["cnt"]
        .mean().unstack(level="hr")
        .reindex([w for w in weekday_order if w in df_hour_filtered["weekday_label"].unique()])
    )

    sns.heatmap(heatmap_data, ax=ax, cmap="YlOrRd",
                linewidths=0.2, linecolor="white",
                cbar_kws={"label": "Rata-rata", "shrink": 0.8})

    ax.set_title("Heatmap Jam × Hari", fontsize=11, fontweight="bold")
    ax.set_xlabel("Jam"); ax.set_ylabel("")
    ax.set_xticks(range(24))
    ax.set_xticklabels([f"{h:02d}" for h in range(24)], rotation=90, fontsize=7)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

# Insight P2
with st.expander("💡 Lihat Insight Pertanyaan 2"):
    wk = hourly_workday[hourly_workday["workingday"] == 1]
    if len(wk) > 0:
        peak_pagi = wk.loc[wk["cnt"].idxmax(), "hr"]
        peak_sore = wk[wk["hr"] >= 12].loc[wk[wk["hr"] >= 12]["cnt"].idxmax(), "hr"]
        st.info(
            f"🔵 **Hari Kerja**: Puncak peminjaman terjadi pukul **{peak_pagi:02d}:00** "
            f"(berangkat kerja) dan **{peak_sore:02d}:00** (pulang kerja) — pola komuter.\n\n"
            f"🟠 **Hari Libur/Akhir Pekan**: Peminjaman merata di siang hari (10:00–15:00) "
            f"— pola rekreasi."
        )

st.markdown("---")

# ─────────────────────────────────────────
# ANALISIS LANJUTAN — CLUSTERING
# ─────────────────────────────────────────
st.subheader("🔬 Analisis Lanjutan: Clustering Tingkat Permintaan (Binning)")
st.markdown(
    "Data peminjaman harian dikelompokkan menjadi 3 cluster berdasarkan intensitas "
    "menggunakan teknik **Quantile Binning**: **Rendah**, **Sedang**, dan **Tinggi**."
)

cluster_colors = {"Rendah": "#ef476f", "Sedang": "#ffd166", "Tinggi": "#06d6a0"}

# Tabel ringkasan cluster
if "demand_cluster" in df_filtered.columns:
    cluster_stats = (
        df_filtered.groupby("demand_cluster")["cnt"]
        .agg(["min", "max", "mean", "count"])
        .round(1)
    )
    cluster_stats.columns = ["Min", "Max", "Rata-rata", "Jumlah Hari"]
    st.dataframe(cluster_stats, use_container_width=True)

col_c1, col_c2, col_c3 = st.columns(3)

with col_c1:
    fig, ax = plt.subplots(figsize=(5, 4))
    season_cluster = (
        df_filtered.groupby(["season_label", "demand_cluster"])
        .size().unstack(fill_value=0)
        .reindex([s for s in season_order if s in df_filtered["season_label"].unique()])
    )
    colors_cl = [cluster_colors[c] for c in season_cluster.columns if c in cluster_colors]
    season_cluster.plot(kind="bar", ax=ax, stacked=True,
                        color=colors_cl, edgecolor="white", linewidth=0.8)
    ax.set_title("Cluster per Musim", fontsize=11, fontweight="bold")
    ax.set_xlabel("Musim"); ax.set_ylabel("Jumlah Hari")
    ax.legend(title="Cluster", fontsize=8)
    ax.tick_params(axis="x", rotation=0)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col_c2:
    fig, ax = plt.subplots(figsize=(5, 4))
    weather_avail = [w for w in ["Cerah", "Berkabut", "Hujan Ringan"]
                     if w in df_filtered["weather_label"].unique()]
    weather_cluster = (
        df_filtered.groupby(["weather_label", "demand_cluster"])
        .size().unstack(fill_value=0)
        .reindex(weather_avail)
    )
    colors_cl = [cluster_colors[c] for c in weather_cluster.columns if c in cluster_colors]
    weather_cluster.plot(kind="bar", ax=ax, stacked=True,
                         color=colors_cl, edgecolor="white", linewidth=0.8)
    ax.set_title("Cluster per Cuaca", fontsize=11, fontweight="bold")
    ax.set_xlabel("Kondisi Cuaca"); ax.set_ylabel("Jumlah Hari")
    ax.legend(title="Cluster", fontsize=8)
    ax.tick_params(axis="x", rotation=0)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

with col_c3:
    fig, ax = plt.subplots(figsize=(5, 4))
    for cluster, group in df_filtered.groupby("demand_cluster"):
        ax.scatter(group["temp"], group["cnt"],
                   label=str(cluster),
                   color=cluster_colors.get(str(cluster), "gray"),
                   alpha=0.6, s=25, edgecolors="white", linewidth=0.3)
    ax.set_title("Suhu vs Peminjaman", fontsize=11, fontweight="bold")
    ax.set_xlabel("Suhu (normalisasi)"); ax.set_ylabel("Total Peminjaman")
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    ax.legend(title="Cluster", fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

st.markdown("---")

# ─────────────────────────────────────────
# STATISTIK TAMBAHAN
# ─────────────────────────────────────────
st.subheader("📋 Statistik Tambahan")

col_t1, col_t2 = st.columns(2)

with col_t1:
    st.markdown("**Peminjaman per Kondisi Cuaca**")
    weather_agg = (
        df_filtered.groupby("weather_label")["cnt"]
        .agg(["mean", "sum", "count"])
        .round(1)
    )
    weather_agg.columns = ["Rata-rata", "Total", "Jumlah Hari"]
    st.dataframe(weather_agg, use_container_width=True)

with col_t2:
    st.markdown("**Perbandingan Casual vs Registered**")
    fig, ax = plt.subplots(figsize=(5, 3))
    tipe_labels = ["Casual", "Registered"]
    tipe_values = [df_filtered["casual"].sum(), df_filtered["registered"].sum()]
    tipe_colors = ["#f4a261", "#457b9d"]
    wedges, texts, autotexts = ax.pie(
        tipe_values, labels=tipe_labels, colors=tipe_colors,
        autopct="%1.1f%%", startangle=90,
        wedgeprops=dict(edgecolor="white", linewidth=2)
    )
    for at in autotexts:
        at.set_fontsize(10)
        at.set_fontweight("bold")
    ax.set_title("Proporsi Tipe Pengguna", fontsize=10, fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig)
    plt.close()

st.markdown("---")
st.caption("🚲 Bike Sharing Dashboard | Data: UCI Machine Learning Repository (2011–2012)")
