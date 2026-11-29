"""Fungsi murni pembersihan data, pemetaan kategori, dan denormalisasi cuaca."""

import pandas as pd

from modules.config import (
    ATEMP_DIFF_THRESHOLD,
    ATEMP_MAX_C,
    DAY_TYPE_MAP,
    HUM_MAX_PCT,
    SEASON_MAP,
    TEMP_MAX_C,
    WEATHER_MAP,
    WEEKDAY_MAP,
    WINDSPEED_MAX_KMH,
    YEAR_MAP,
)


def convert_date_column(df: pd.DataFrame) -> pd.DataFrame:
    """Mengembalikan salinan DataFrame dengan kolom dteday bertipe datetime64."""
    cleaned_df = df.copy()
    cleaned_df["dteday"] = pd.to_datetime(cleaned_df["dteday"])
    return cleaned_df


def impute_zero_humidity(df: pd.DataFrame) -> pd.DataFrame:
    """Mengisi hum == 0 memakai median hum valid pada kombinasi season dan weathersit."""
    cleaned_df = df.copy()
    valid_hum = cleaned_df["hum"].where(cleaned_df["hum"] > 0.0)
    group_median = valid_hum.groupby(
        [cleaned_df["season"], cleaned_df["weathersit"]]
    ).transform("median")
    cleaned_df["hum"] = valid_hum.fillna(group_median).fillna(valid_hum.median())
    return cleaned_df


def fix_anomalous_atemp(df: pd.DataFrame) -> pd.DataFrame:
    """Memperbaiki atemp anomali saat selisih dengan temp melewati ambang batas."""
    cleaned_df = df.copy()
    diff = (cleaned_df["temp"] - cleaned_df["atemp"]).abs()
    valid_mask = (diff <= ATEMP_DIFF_THRESHOLD) & (cleaned_df["temp"] > 0.0)
    median_ratio = (
        cleaned_df.loc[valid_mask, "atemp"] / cleaned_df.loc[valid_mask, "temp"]
    ).median()
    anomaly_mask = diff > ATEMP_DIFF_THRESHOLD
    cleaned_df.loc[anomaly_mask, "atemp"] = (
        cleaned_df.loc[anomaly_mask, "temp"] * median_ratio
    ).clip(0.0, 1.0)
    return cleaned_df


def map_categorical_labels(df: pd.DataFrame) -> pd.DataFrame:
    """Menambahkan kolom label kategorikal yang akurat secara domain bisnis."""
    cleaned_df = df.copy()
    cleaned_df["season_label"] = cleaned_df["season"].map(SEASON_MAP)
    cleaned_df["year"] = cleaned_df["yr"].map(YEAR_MAP)
    cleaned_df["weekday_name"] = cleaned_df["weekday"].map(WEEKDAY_MAP)
    cleaned_df["day_type"] = cleaned_df["workingday"].map(DAY_TYPE_MAP)
    cleaned_df["weather_label"] = cleaned_df["weathersit"].map(WEATHER_MAP)
    return cleaned_df


def add_denormalized_weather(df: pd.DataFrame) -> pd.DataFrame:
    """Menambahkan fitur meteorologi dalam satuan fisik nyata."""
    cleaned_df = df.copy()
    cleaned_df["temp_c"] = (cleaned_df["temp"] * TEMP_MAX_C).round(2)
    cleaned_df["atemp_c"] = (cleaned_df["atemp"] * ATEMP_MAX_C).round(2)
    cleaned_df["hum_pct"] = (cleaned_df["hum"] * HUM_MAX_PCT).round(2)
    cleaned_df["windspeed_kmh"] = (cleaned_df["windspeed"] * WINDSPEED_MAX_KMH).round(2)
    return cleaned_df


def clean_bike_data(df: pd.DataFrame) -> pd.DataFrame:
    """Menjalankan seluruh tahapan pembersihan data secara berurutan."""
    cleaned_df = convert_date_column(df)
    cleaned_df = impute_zero_humidity(cleaned_df)
    cleaned_df = fix_anomalous_atemp(cleaned_df)
    cleaned_df = map_categorical_labels(cleaned_df)
    cleaned_df = add_denormalized_weather(cleaned_df)
    return cleaned_df
