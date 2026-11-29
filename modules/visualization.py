"""Fungsi visualisasi data berprinsip desain bersih dan mengembalikan Figure."""

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
import pandas as pd
import seaborn as sns

from modules.config import (
    BASELINE_WEATHER,
    COLOR_CASUAL,
    COLOR_GRID_LINE,
    COLOR_HIGHLIGHT_BG,
    COLOR_REGISTERED,
    COLOR_TEXT_MUTED,
    DAY_TYPE_ORDER,
    EXTREME_WEATHER_LABEL,
    HEATMAP_CMAP,
    MAIN_WEATHER_ORDER,
    MORNING_PEAK_WINDOW,
    TIME_SLOT_LABELS,
    WEEKEND_PEAK_SPAN,
    WORKDAY_EVENING_SPAN,
    WORKDAY_LABEL,
    WORKDAY_MORNING_SPAN,
)


def _style_axis(ax: Axes, grid_axis: str = "y") -> None:
    """Menerapkan styling minimalis pada sumbu: hapus spine atas/kanan dan tambah grid tipis."""
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(False)
    ax.grid(axis=grid_axis, linestyle="--", alpha=0.25)
    ax.set_axisbelow(True)


def _annotate_hour_point(
    ax: Axes,
    row: pd.Series,
    value_col: str,
    color: str,
) -> None:
    """Menambahkan penanda titik dan anotasi teks langsung pada jam tertentu."""
    hr_val = int(row["hr"])
    val = float(row[value_col])
    casual_pct = float(row["casual_share_pct"])
    label_prefix = "Pagi" if hr_val < 12 else "Puncak"
    offset_x = -2.2 if hr_val >= 18 else 0.65
    ha_align = "right" if hr_val >= 18 else "left"
    ax.scatter([hr_val], [val], color=color, s=45, zorder=5)
    text = f"{label_prefix} {hr_val:02d}:00\n{val:.0f} ({casual_pct:.0f}% casual)"
    ax.annotate(
        text,
        xy=(hr_val, val),
        xytext=(hr_val + offset_x, val * 1.04),
        fontsize=8.5,
        color=color,
        fontweight="bold",
        ha=ha_align,
        va="bottom",
    )


def _annotate_peak_point(
    ax: Axes,
    subset: pd.DataFrame,
    value_col: str,
    color: str,
) -> None:
    """Menambahkan penanda dan teks langsung pada titik jam puncak suatu seri."""
    if subset.empty:
        return
    peak = subset.loc[subset[value_col].idxmax()]
    _annotate_hour_point(ax, peak, value_col, color)


def _plot_day_type_panel(
    ax: Axes,
    subset: pd.DataFrame,
    day_type: str,
    y_max: float,
) -> None:
    """Menggambar satu panel pola penyewaan 24 jam untuk satu tipe hari."""
    _style_axis(ax, grid_axis="y")
    ax.set_title(day_type, fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlabel("Jam Operasional (0-23)", fontsize=10)
    ax.set_xticks(range(0, 24, 2))
    ax.set_xlim(-0.5, 23.5)
    ax.set_ylim(0, y_max)

    if subset.empty:
        ax.text(0.5, 0.5, "Tidak ada data", ha="center", va="center", transform=ax.transAxes)
        return

    if day_type == WORKDAY_LABEL:
        ax.axvspan(*WORKDAY_MORNING_SPAN, color=COLOR_HIGHLIGHT_BG, alpha=0.85, zorder=0)
        ax.axvspan(*WORKDAY_EVENING_SPAN, color=COLOR_HIGHLIGHT_BG, alpha=0.85, zorder=0)
    else:
        ax.axvspan(*WEEKEND_PEAK_SPAN, color=COLOR_HIGHLIGHT_BG, alpha=0.85, zorder=0)

    ax.plot(
        subset["hr"],
        subset["registered_mean"],
        color=COLOR_REGISTERED,
        linewidth=2.3,
        marker="o",
        markersize=4,
        label="Registered",
    )
    ax.plot(
        subset["hr"],
        subset["casual_mean"],
        color=COLOR_CASUAL,
        linewidth=2.3,
        marker="s",
        markersize=4,
        label="Casual",
    )
    if day_type == WORKDAY_LABEL:
        morning = subset[
            (subset["hr"] >= MORNING_PEAK_WINDOW[0])
            & (subset["hr"] <= MORNING_PEAK_WINDOW[1])
        ]
        if not morning.empty:
            morning_peak = morning.loc[morning["registered_mean"].idxmax()]
            _annotate_hour_point(ax, morning_peak, "registered_mean", COLOR_REGISTERED)
    _annotate_peak_point(ax, subset, "registered_mean", COLOR_REGISTERED)
    _annotate_peak_point(ax, subset, "casual_mean", COLOR_CASUAL)


def plot_hourly_usage_by_day_type(hourly_summary_df: pd.DataFrame) -> Figure:
    """Membuat line chart 2-panel berskala Y sama untuk pola jam Registered vs Casual."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), sharey=True)
    max_val = max(
        float(hourly_summary_df["registered_mean"].max()),
        float(hourly_summary_df["casual_mean"].max()),
        10.0,
    )
    y_max = max_val * 1.22

    for idx, day_type in enumerate(DAY_TYPE_ORDER):
        subset = hourly_summary_df[hourly_summary_df["day_type"] == day_type]
        _plot_day_type_panel(axes[idx], subset, day_type, y_max)

    axes[0].set_ylabel("Rata-rata Penyewaan (sepeda/jam)", fontsize=10)
    axes[0].legend(loc="upper left", frameon=False)
    fig.suptitle(
        "Pola Jam Puncak Komuter Hari Kerja vs Rekreasi Akhir Pekan/Libur",
        fontsize=13.5,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.92,
        "Rata-rata penyewaan per jam (sepeda/jam) berdasarkan segmen pengguna (2011-2012)",
        ha="center",
        fontsize=10,
        color=COLOR_TEXT_MUTED,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return fig


def _plot_weather_levels(ax: Axes, main_df: pd.DataFrame) -> None:
    """Menggambar grouped bar chart rata-rata penyewaan per kategori cuaca utama."""
    _style_axis(ax, grid_axis="y")
    ax.set_title("Rata-rata Penyewaan per Kondisi Cuaca", fontsize=11, fontweight="bold")
    ax.set_xlabel("Kondisi Cuaca", fontsize=10)
    ax.set_ylabel("Rata-rata Penyewaan (sepeda/jam)", fontsize=10)

    if main_df.empty:
        ax.text(
            0.5,
            0.5,
            "Tidak ada data cuaca utama",
            ha="center",
            va="center",
            transform=ax.transAxes,
        )
        return

    positions = list(range(len(main_df)))
    width = 0.36
    bars_reg = ax.bar(
        [p - width / 2 for p in positions],
        main_df["registered_mean"],
        width=width,
        color=COLOR_REGISTERED,
        label="Registered",
    )
    bars_cas = ax.bar(
        [p + width / 2 for p in positions],
        main_df["casual_mean"],
        width=width,
        color=COLOR_CASUAL,
        label="Casual",
    )
    ax.bar_label(bars_reg, fmt="%.1f", padding=3, fontsize=8.5)
    ax.bar_label(bars_cas, fmt="%.1f", padding=3, fontsize=8.5)
    labels = [
        f"{row['weather_label']}\n(n={int(row['n_hours']):,})"
        for _, row in main_df.iterrows()
    ]
    ax.set_xticks(positions)
    ax.set_xticklabels(labels, fontsize=9)
    max_y = max(float(main_df["registered_mean"].max()), float(main_df["casual_mean"].max()), 10.0)
    ax.set_ylim(0, max_y * 1.18)
    ax.legend(loc="upper right", frameon=False)


def _plot_weather_drops(ax: Axes, main_df: pd.DataFrame) -> None:
    """Menggambar horizontal bar chart persentase penurunan relatif terhadap cuaca Cerah."""
    _style_axis(ax, grid_axis="x")
    ax.set_title("Penurunan Relatif terhadap Cuaca Cerah", fontsize=11, fontweight="bold")
    ax.set_xlabel("Penurunan terhadap Cuaca Cerah (%)", fontsize=10)

    drop_df = main_df[main_df["weather_label"] != BASELINE_WEATHER].dropna(
        subset=["casual_drop_pct", "registered_drop_pct"]
    )
    if drop_df.empty:
        ax.text(
            0.5,
            0.5,
            "Baseline Cerah atau cuaca pembanding tidak tersedia",
            ha="center",
            va="center",
            transform=ax.transAxes,
        )
        return

    positions = list(range(len(drop_df)))
    height = 0.35
    bars_cas = ax.barh(
        [p - height / 2 for p in positions],
        drop_df["casual_drop_pct"],
        height=height,
        color=COLOR_CASUAL,
        label="Casual",
    )
    bars_reg = ax.barh(
        [p + height / 2 for p in positions],
        drop_df["registered_drop_pct"],
        height=height,
        color=COLOR_REGISTERED,
        label="Registered",
    )
    ax.bar_label(bars_cas, fmt="%.1f%%", padding=4, fontsize=8.5)
    ax.bar_label(bars_reg, fmt="%.1f%%", padding=4, fontsize=8.5)
    ax.set_yticks(positions)
    ax.set_yticklabels(drop_df["weather_label"], fontsize=9.5)
    ax.invert_yaxis()
    max_x = max(
        float(drop_df["casual_drop_pct"].max()),
        float(drop_df["registered_drop_pct"].max()),
        10.0,
    )
    ax.set_xlim(0, max_x * 1.24)
    ax.legend(loc="lower right", frameon=False)


def plot_weather_sensitivity(weather_summary_df: pd.DataFrame) -> Figure:
    """Membuat chart 2-panel untuk tingkat penyewaan dan persentase penurunan akibat cuaca."""
    main_df = weather_summary_df[
        weather_summary_df["weather_label"].isin(MAIN_WEATHER_ORDER)
    ].copy()
    extreme_rows = weather_summary_df[
        weather_summary_df["weather_label"] == EXTREME_WEATHER_LABEL
    ]
    extreme_n = int(extreme_rows.iloc[0]["n_hours"]) if not extreme_rows.empty else 0

    fig, axes = plt.subplots(
        1,
        2,
        figsize=(14, 5.5),
        gridspec_kw={"width_ratios": [1.15, 1.0]},
    )
    _plot_weather_levels(axes[0], main_df)
    _plot_weather_drops(axes[1], main_df)

    fig.suptitle(
        "Pengguna Casual Turun Jauh Lebih Tajam saat Cuaca Memburuk",
        fontsize=13.5,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.92,
        "Perbandingan rata-rata per jam (sepeda/jam) dan persentase penurunan dari baseline Cerah",
        ha="center",
        fontsize=10,
        color=COLOR_TEXT_MUTED,
    )
    fig.text(
        0.01,
        0.01,
        f"Catatan: {EXTREME_WEATHER_LABEL} (n={extreme_n} jam pada data terfilter) "
        "dipisahkan dari perbandingan utama karena ukuran sampel sangat kecil.",
        fontsize=8.5,
        color=COLOR_TEXT_MUTED,
    )
    fig.tight_layout(rect=[0, 0.04, 1, 0.90])
    return fig


def plot_operational_cluster_heatmap(heatmap_df: pd.DataFrame) -> Figure:
    """Membuat heatmap 2D rata-rata penyewaan pada klaster Slot Waktu dan Zona Suhu."""
    fig, ax = plt.subplots(figsize=(9.5, 5.5))
    sns.heatmap(
        heatmap_df,
        annot=True,
        fmt=".1f",
        cmap=HEATMAP_CMAP,
        linewidths=0.6,
        linecolor=COLOR_GRID_LINE,
        cbar_kws={"label": "Rata-rata Penyewaan (sepeda/jam)"},
        ax=ax,
    )
    ax.set_title(
        "Peta Panas Beban Armada: Slot Waktu vs Zona Suhu",
        fontsize=13,
        fontweight="bold",
        pad=22,
    )
    ax.text(
        0.5,
        1.02,
        "Rata-rata total penyewaan (sepeda/jam) pada 20 klaster operasional (2011-2012)",
        ha="center",
        va="bottom",
        transform=ax.transAxes,
        fontsize=9.5,
        color=COLOR_TEXT_MUTED,
    )
    ax.set_xlabel("Zona Kenyamanan Suhu", fontsize=10)
    ax.set_ylabel("Slot Waktu Operasional", fontsize=10)
    ax.tick_params(axis="x", rotation=0)
    ax.tick_params(axis="y", rotation=0)
    fig.tight_layout()
    return fig


def _plot_slot_panel(
    ax: Axes,
    subset: pd.DataFrame,
    day_type: str,
    x_max: float,
) -> None:
    """Menggambar satu panel profil slot waktu horizontal grouped bar chart."""
    _style_axis(ax, grid_axis="x")
    ax.set_title(day_type, fontsize=11.5, fontweight="bold", pad=10)
    ax.set_xlabel("Rata-rata Penyewaan (sepeda/jam)", fontsize=10)
    ax.set_xlim(0, x_max)

    if subset.empty:
        ax.text(0.5, 0.5, "Tidak ada data", ha="center", va="center", transform=ax.transAxes)
        return

    positions = list(range(len(subset)))
    height = 0.36
    bars_reg = ax.barh(
        [p - height / 2 for p in positions],
        subset["registered_mean"],
        height=height,
        color=COLOR_REGISTERED,
        label="Registered",
    )
    bars_cas = ax.barh(
        [p + height / 2 for p in positions],
        subset["casual_mean"],
        height=height,
        color=COLOR_CASUAL,
        label="Casual",
    )
    ax.bar_label(bars_reg, fmt="%.1f", padding=3, fontsize=8.5)
    ax.bar_label(bars_cas, fmt="%.1f", padding=3, fontsize=8.5)
    ax.set_yticks(positions)
    ax.set_yticklabels(subset["time_slot"], fontsize=9.5)


def plot_time_slot_profile(slot_summary_df: pd.DataFrame) -> Figure:
    """Membuat horizontal bar chart 2-panel profil beban tiap slot waktu lintas tipe hari."""
    fig, axes = plt.subplots(1, 2, figsize=(14, 5.5), sharex=True, sharey=True)
    max_x = max(
        float(slot_summary_df["registered_mean"].max()),
        float(slot_summary_df["casual_mean"].max()),
        10.0,
    )
    x_max = max_x * 1.22

    for idx, day_type in enumerate(DAY_TYPE_ORDER):
        sub = slot_summary_df[slot_summary_df["day_type"] == day_type].copy()
        if not sub.empty:
            sub = sub.set_index("time_slot").reindex(TIME_SLOT_LABELS).reset_index()
        _plot_slot_panel(axes[idx], sub, day_type, x_max)

    axes[0].invert_yaxis()
    for ax in reversed(axes):
        handles, _ = ax.get_legend_handles_labels()
        if handles:
            ax.legend(loc="lower right", frameon=False)
            break
    fig.suptitle(
        "Profil Beban Operasional per Slot Waktu: Jam Puncak vs Jendela Perawatan",
        fontsize=13.5,
        fontweight="bold",
        y=0.98,
    )
    fig.text(
        0.5,
        0.92,
        "Rata-rata penyewaan (sepeda/jam) menurut segmen pengguna dan tipe hari",
        ha="center",
        fontsize=10,
        color=COLOR_TEXT_MUTED,
    )
    fig.tight_layout(rect=[0, 0, 1, 0.90])
    return fig
