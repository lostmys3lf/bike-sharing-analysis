"""Fungsi agregasi EDA, metrik pertanyaan bisnis, dan analisis lanjutan."""

import pandas as pd

from modules.config import (
    BASELINE_WEATHER,
    DAY_TYPE_ORDER,
    DEMAND_TIER_BINS,
    DEMAND_TIER_LABELS,
    MAIN_WEATHER_ORDER,
    TEMP_ZONE_BINS,
    TEMP_ZONE_LABELS,
    TIME_SLOT_BINS,
    TIME_SLOT_LABELS,
    WEATHER_ORDER,
    YEAR_MAP,
)


def compute_kpi_summary(hour_df: pd.DataFrame) -> dict[str, float]:
    """Menghitung ringkasan KPI utama dari dataset per jam."""
    total_rentals = float(hour_df["cnt"].sum())
    total_registered = float(hour_df["registered"].sum())
    total_casual = float(hour_df["casual"].sum())
    n_days = int(hour_df["dteday"].nunique())
    reg_share = (total_registered / total_rentals * 100.0) if total_rentals > 0 else 0.0
    cas_share = (total_casual / total_rentals * 100.0) if total_rentals > 0 else 0.0
    avg_daily = (total_rentals / n_days) if n_days > 0 else 0.0
    avg_hourly = float(hour_df["cnt"].mean()) if len(hour_df) > 0 else 0.0
    return {
        "total_rentals": total_rentals,
        "total_registered": total_registered,
        "total_casual": total_casual,
        "registered_share_pct": reg_share,
        "casual_share_pct": cas_share,
        "n_days": float(n_days),
        "avg_daily_rentals": avg_daily,
        "avg_hourly_rentals": avg_hourly,
    }


def summarize_yoy_by_day_type(day_df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung rata-rata harian dan pertumbuhan tahunan (2011 ke 2012) per tipe hari."""
    grouped = (
        day_df.groupby(["day_type", "year"], as_index=False)[["casual", "registered", "cnt"]]
        .mean()
        .round(2)
    )
    pivoted = grouped.pivot(index="day_type", columns="year")
    base_year = YEAR_MAP[0]
    curr_year = YEAR_MAP[1]
    rows: list[dict[str, object]] = []
    for day_type in DAY_TYPE_ORDER:
        if day_type not in pivoted.index:
            continue
        row: dict[str, object] = {"day_type": day_type}
        for col in ["casual", "registered", "cnt"]:
            val_base = float(pivoted.loc[day_type, (col, base_year)])
            val_curr = float(pivoted.loc[day_type, (col, curr_year)])
            growth = ((val_curr - val_base) / val_base * 100.0) if val_base > 0 else 0.0
            row[f"{col}_{base_year}"] = round(val_base, 2)
            row[f"{col}_{curr_year}"] = round(val_curr, 2)
            row[f"{col}_yoy_pct"] = round(growth, 2)
        rows.append(row)
    return pd.DataFrame(rows)


def summarize_hourly_by_day_type(hour_df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung rata-rata, median, dan pangsa pengguna per jam untuk setiap tipe hari."""
    summary = (
        hour_df.groupby(["day_type", "hr"], as_index=False)
        .agg(
            casual_mean=("casual", "mean"),
            casual_median=("casual", "median"),
            registered_mean=("registered", "mean"),
            registered_median=("registered", "median"),
            cnt_mean=("cnt", "mean"),
            cnt_median=("cnt", "median"),
            casual_sum=("casual", "sum"),
            registered_sum=("registered", "sum"),
            cnt_sum=("cnt", "sum"),
        )
    )
    summary["casual_share_pct"] = (
        summary["casual_sum"] / summary["cnt_sum"].where(summary["cnt_sum"] > 0) * 100.0
    ).fillna(0.0)
    summary["registered_share_pct"] = (
        summary["registered_sum"] / summary["cnt_sum"].where(summary["cnt_sum"] > 0) * 100.0
    ).fillna(0.0)
    order_map = {label: idx for idx, label in enumerate(DAY_TYPE_ORDER)}
    summary["_sort_order"] = summary["day_type"].map(order_map).fillna(99)
    summary = summary.sort_values(["_sort_order", "hr"]).drop(columns=["_sort_order"])
    return summary.reset_index(drop=True)


def get_peak_hours_summary(hourly_summary_df: pd.DataFrame) -> pd.DataFrame:
    """Mengambil jam puncak, jam terendah, dan rasio puncak per segmen dan tipe hari."""
    rows: list[dict[str, object]] = []
    for day_type in DAY_TYPE_ORDER:
        subset = hourly_summary_df[hourly_summary_df["day_type"] == day_type]
        if subset.empty:
            continue
        for seg in ["casual", "registered", "cnt"]:
            mean_col = f"{seg}_mean"
            peak_row = subset.loc[subset[mean_col].idxmax()]
            low_row = subset.loc[subset[mean_col].idxmin()]
            daily_mean = float(subset[mean_col].mean())
            peak_val = float(peak_row[mean_col])
            ratio = (peak_val / daily_mean) if daily_mean > 0 else 0.0
            rows.append(
                {
                    "day_type": day_type,
                    "segment": seg,
                    "peak_hr": int(peak_row["hr"]),
                    "peak_mean": round(peak_val, 2),
                    "daily_hourly_mean": round(daily_mean, 2),
                    "peak_to_avg_ratio": round(ratio, 2),
                    "low_hr": int(low_row["hr"]),
                    "low_mean": round(float(low_row[mean_col]), 2),
                    "casual_share_at_peak_pct": round(
                        float(peak_row["casual_share_pct"]), 2
                    ),
                }
            )
    return pd.DataFrame(rows)


def _compute_drop_against_baseline(
    summary_df: pd.DataFrame,
    baseline_label: str,
) -> pd.DataFrame:
    """Menambahkan kolom persentase penurunan relatif terhadap kategori cuaca baseline."""
    result = summary_df.copy()
    base_rows = result[result["weather_label"] == baseline_label]
    for seg in ["casual", "registered", "cnt"]:
        col_mean = f"{seg}_mean"
        col_drop = f"{seg}_drop_pct"
        if base_rows.empty:
            result[col_drop] = float("nan")
            continue
        base_val = float(base_rows.iloc[0][col_mean])
        if base_val > 0:
            result[col_drop] = ((base_val - result[col_mean]) / base_val * 100.0).round(2)
        else:
            result[col_drop] = float("nan")
    return result


def summarize_weather_impact(hour_df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung dampak kondisi cuaca terhadap rata-rata dan penurunan penyewaan."""
    summary = (
        hour_df.groupby("weather_label", as_index=False)
        .agg(
            n_hours=("cnt", "count"),
            casual_mean=("casual", "mean"),
            registered_mean=("registered", "mean"),
            cnt_mean=("cnt", "mean"),
            casual_sum=("casual", "sum"),
            cnt_sum=("cnt", "sum"),
        )
    )
    summary["casual_share_pct"] = (
        summary["casual_sum"] / summary["cnt_sum"].where(summary["cnt_sum"] > 0) * 100.0
    ).fillna(0.0).round(2)
    summary = summary.drop(columns=["casual_sum", "cnt_sum"])
    summary = _compute_drop_against_baseline(summary, BASELINE_WEATHER)
    for col in ["casual_mean", "registered_mean", "cnt_mean"]:
        summary[col] = summary[col].round(2)
    order_map = {label: idx for idx, label in enumerate(WEATHER_ORDER)}
    summary["_sort_order"] = summary["weather_label"].map(order_map).fillna(99)
    summary = summary.sort_values("_sort_order").drop(columns=["_sort_order"])
    return summary.reset_index(drop=True)


def summarize_weather_by_day_type(hour_df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung dampak cuaca utama yang dipecah menurut tipe hari."""
    filtered = hour_df[hour_df["weather_label"].isin(MAIN_WEATHER_ORDER)]
    summary = (
        filtered.groupby(["day_type", "weather_label"], as_index=False)
        .agg(
            n_hours=("cnt", "count"),
            casual_mean=("casual", "mean"),
            registered_mean=("registered", "mean"),
            cnt_mean=("cnt", "mean"),
        )
    )
    parts: list[pd.DataFrame] = []
    for day_type in DAY_TYPE_ORDER:
        sub = summary[summary["day_type"] == day_type].copy()
        if sub.empty:
            continue
        sub = _compute_drop_against_baseline(sub, BASELINE_WEATHER)
        parts.append(sub)
    if not parts:
        return summary
    combined = pd.concat(parts, ignore_index=True)
    for col in ["casual_mean", "registered_mean", "cnt_mean"]:
        combined[col] = combined[col].round(2)
    day_order = {label: idx for idx, label in enumerate(DAY_TYPE_ORDER)}
    wx_order = {label: idx for idx, label in enumerate(MAIN_WEATHER_ORDER)}
    combined["_d_ord"] = combined["day_type"].map(day_order).fillna(99)
    combined["_w_ord"] = combined["weather_label"].map(wx_order).fillna(99)
    combined = combined.sort_values(["_d_ord", "_w_ord"]).drop(columns=["_d_ord", "_w_ord"])
    return combined.reset_index(drop=True)


def add_operational_clusters(hour_df: pd.DataFrame) -> pd.DataFrame:
    """Menambahkan klaster manual time_slot, temp_zone, dan demand_tier dengan pd.cut."""
    clustered = hour_df.copy()
    clustered["time_slot"] = pd.cut(
        clustered["hr"],
        bins=TIME_SLOT_BINS,
        labels=TIME_SLOT_LABELS,
    )
    clustered["temp_zone"] = pd.cut(
        clustered["temp_c"],
        bins=TEMP_ZONE_BINS,
        labels=TEMP_ZONE_LABELS,
    )
    clustered["demand_tier"] = pd.cut(
        clustered["cnt"],
        bins=DEMAND_TIER_BINS,
        labels=DEMAND_TIER_LABELS,
    )
    return clustered


def build_cluster_heatmap_table(clustered_df: pd.DataFrame) -> pd.DataFrame:
    """Membentuk matriks pivot rata-rata cnt untuk kombinasi time_slot dan temp_zone."""
    pivot = clustered_df.pivot_table(
        index="time_slot",
        columns="temp_zone",
        values="cnt",
        aggfunc="mean",
        observed=False,
    )
    pivot = pivot.reindex(index=TIME_SLOT_LABELS, columns=TEMP_ZONE_LABELS)
    return pivot.round(2)


def summarize_time_slot_by_day_type(clustered_df: pd.DataFrame) -> pd.DataFrame:
    """Menghitung profil beban per slot waktu dan tipe hari beserta porsi beban tinggi."""
    work_df = clustered_df.copy()
    high_label = DEMAND_TIER_LABELS[-1]
    work_df["is_high_demand"] = (work_df["demand_tier"] == high_label).astype(float) * 100.0
    summary = (
        work_df.groupby(["day_type", "time_slot"], observed=False, as_index=False)
        .agg(
            n_hours=("cnt", "count"),
            casual_mean=("casual", "mean"),
            registered_mean=("registered", "mean"),
            cnt_mean=("cnt", "mean"),
            casual_sum=("casual", "sum"),
            cnt_sum=("cnt", "sum"),
            high_demand_pct=("is_high_demand", "mean"),
        )
    )
    summary["casual_share_pct"] = (
        summary["casual_sum"] / summary["cnt_sum"].where(summary["cnt_sum"] > 0) * 100.0
    ).fillna(0.0).round(2)
    summary = summary.drop(columns=["casual_sum", "cnt_sum"])
    for col in ["casual_mean", "registered_mean", "cnt_mean", "high_demand_pct"]:
        summary[col] = summary[col].round(2)
    day_order = {label: idx for idx, label in enumerate(DAY_TYPE_ORDER)}
    slot_order = {label: idx for idx, label in enumerate(TIME_SLOT_LABELS)}
    summary["_d_ord"] = summary["day_type"].map(day_order).fillna(99)
    summary["_s_ord"] = summary["time_slot"].map(slot_order).fillna(99)
    summary = summary.sort_values(["_d_ord", "_s_ord"]).drop(columns=["_d_ord", "_s_ord"])
    return summary.reset_index(drop=True)
