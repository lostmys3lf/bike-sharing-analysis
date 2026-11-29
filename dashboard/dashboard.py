"""Dashboard interaktif Streamlit untuk analisis operasional Bike Sharing (2011-2012)."""

from datetime import date
from pathlib import Path
import sys

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from modules.analysis import (  # pylint: disable=wrong-import-position
    build_cluster_heatmap_table,
    compute_kpi_summary,
    get_peak_hours_summary,
    summarize_hourly_by_day_type,
    summarize_time_slot_by_day_type,
    summarize_weather_impact,
)
from modules.config import (  # pylint: disable=wrong-import-position
    EXTREME_WEATHER_LABEL,
    SEASON_ORDER,
    WEATHER_ORDER,
)
from modules.data_loader import load_dashboard_data  # pylint: disable=wrong-import-position
from modules.visualization import (  # pylint: disable=wrong-import-position
    plot_hourly_usage_by_day_type,
    plot_operational_cluster_heatmap,
    plot_time_slot_profile,
    plot_weather_sensitivity,
)

DATA_PATH = Path(__file__).resolve().parent / "main_data.csv"


@st.cache_data
def get_bike_data() -> pd.DataFrame:
    """Memuat data bersih dashboard dengan caching agar interaksi filter tetap cepat."""
    return load_dashboard_data(DATA_PATH)


def apply_sidebar_filters(df: pd.DataFrame) -> tuple[pd.DataFrame, date, date]:
    """Merender filter sidebar dan mengembalikan DataFrame terfilter beserta rentang tanggal."""
    st.sidebar.header("Filter Data")
    min_date = df["dteday"].min().date()
    max_date = df["dteday"].max().date()

    date_input = st.sidebar.date_input(
        "Rentang Tanggal",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )
    if not isinstance(date_input, tuple) or len(date_input) != 2:
        st.warning("Silakan pilih tanggal mulai dan tanggal akhir pada filter sidebar.")
        st.stop()

    start_date, end_date = date_input
    if start_date > end_date:
        st.warning("Tanggal mulai tidak boleh melebihi tanggal selesai.")
        st.stop()

    selected_seasons = st.sidebar.multiselect(
        "Musim",
        options=SEASON_ORDER,
        default=SEASON_ORDER,
    )
    selected_weathers = st.sidebar.multiselect(
        "Kondisi Cuaca",
        options=WEATHER_ORDER,
        default=WEATHER_ORDER,
    )

    mask = (
        (df["dteday"].dt.date >= start_date)
        & (df["dteday"].dt.date <= end_date)
        & (df["season_label"].isin(selected_seasons))
        & (df["weather_label"].isin(selected_weathers))
    )
    filtered_df = df[mask].copy()
    if filtered_df.empty:
        st.warning(
            "Kombinasi filter saat ini menghasilkan 0 baris data. "
            "Silakan perluas rentang tanggal, musim, atau kondisi cuaca."
        )
        st.stop()

    return filtered_df, start_date, end_date


def render_kpi_metrics(filtered_df: pd.DataFrame) -> None:
    """Menampilkan 4 metrik ringkas utama pada bagian atas dashboard."""
    kpi = compute_kpi_summary(filtered_df)
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Penyewaan", f"{kpi['total_rentals']:,.0f}")
    col2.metric("Rata-rata Harian", f"{kpi['avg_daily_rentals']:,.2f} sepeda/hari")
    col3.metric(
        "Pengguna Registered",
        f"{kpi['total_registered']:,.0f}",
        delta=f"{kpi['registered_share_pct']:.2f}% dari total",
        delta_color="off",
    )
    col4.metric(
        "Pengguna Casual",
        f"{kpi['total_casual']:,.0f}",
        delta=f"{kpi['casual_share_pct']:.2f}% dari total",
        delta_color="off",
    )


def render_hourly_tab(filtered_df: pd.DataFrame) -> None:
    """Merender visualisasi dan ringkasan dinamik untuk Pertanyaan 1."""
    hourly_df = summarize_hourly_by_day_type(filtered_df)
    fig = plot_hourly_usage_by_day_type(hourly_df)
    st.pyplot(fig)
    plt.close(fig)

    peak_df = get_peak_hours_summary(hourly_df)
    cnt_peaks = peak_df[peak_df["segment"] == "cnt"]
    lines: list[str] = []
    for _, row in cnt_peaks.iterrows():
        lines.append(
            f"**{row['day_type']}**: Puncak total pukul **{int(row['peak_hr']):02d}:00** "
            f"({row['peak_mean']:.2f} sepeda/jam, pangsa casual "
            f"{row['casual_share_at_peak_pct']:.2f}%), titik tersepi pukul "
            f"**{int(row['low_hr']):02d}:00** ({row['low_mean']:.2f} sepeda/jam)."
        )
    if lines:
        st.info(" | ".join(lines))


def render_weather_tab(filtered_df: pd.DataFrame) -> None:
    """Merender visualisasi dan tabel metrik sensitivitas cuaca untuk Pertanyaan 2."""
    weather_df = summarize_weather_impact(filtered_df)
    fig = plot_weather_sensitivity(weather_df)
    st.pyplot(fig)
    plt.close(fig)

    st.subheader("Ringkasan Metrik per Kondisi Cuaca")
    st.dataframe(weather_df, width="stretch", hide_index=True)

    extreme = weather_df[weather_df["weather_label"] == EXTREME_WEATHER_LABEL]
    extreme_n = int(extreme.iloc[0]["n_hours"]) if not extreme.empty else 0
    st.caption(
        f"Catatan ukuran sampel: Kategori {EXTREME_WEATHER_LABEL} hanya memiliki "
        f"n={extreme_n} jam pada rentang terfilter sehingga dipisahkan dari "
        "kesimpulan perbandingan utama."
    )


def render_cluster_tab(filtered_df: pd.DataFrame) -> None:
    """Merender heatmap klaster operasional dan profil slot waktu (Analisis Lanjutan)."""
    heatmap_df = build_cluster_heatmap_table(filtered_df)
    slot_df = summarize_time_slot_by_day_type(filtered_df)

    fig_hm = plot_operational_cluster_heatmap(heatmap_df)
    st.pyplot(fig_hm)
    plt.close(fig_hm)

    fig_slot = plot_time_slot_profile(slot_df)
    st.pyplot(fig_slot)
    plt.close(fig_slot)

    stacked = heatmap_df.stack()
    if not stacked.empty:
        max_idx = stacked.idxmax()
        min_idx = stacked.idxmin()
        st.success(
            f"Beban tertinggi pada filter aktif terjadi di klaster **{max_idx[0]} x "
            f"{max_idx[1]}** ({stacked.loc[max_idx]:.2f} sepeda/jam). "
            f"Jendela beban terendah berada di **{min_idx[0]} x {min_idx[1]}** "
            f"({stacked.loc[min_idx]:.2f} sepeda/jam), ideal untuk perawatan armada."
        )


def main() -> None:
    """Titik masuk utama aplikasi dashboard Streamlit."""
    st.set_page_config(
        page_title="Bike Sharing Operational Analytics",
        layout="wide",
    )
    bike_df = get_bike_data()
    filtered_df, start_date, end_date = apply_sidebar_filters(bike_df)

    st.title("Bike Sharing Operational Analytics Dashboard (2011-2012)")
    st.caption(
        f"Periode aktif: {start_date} hingga {end_date} | "
        f"Total observasi terfilter: {len(filtered_df):,} jam"
    )
    render_kpi_metrics(filtered_df)

    tab1, tab2, tab3 = st.tabs(
        [
            "Pola Jam Puncak (Q1)",
            "Sensitivitas Cuaca (Q2)",
            "Klaster Operasional (Analisis Lanjutan)",
        ]
    )
    with tab1:
        render_hourly_tab(filtered_df)
    with tab2:
        render_weather_tab(filtered_df)
    with tab3:
        render_cluster_tab(filtered_df)


if __name__ == "__main__":
    main()
