"""Fungsi pemuatan dataset CSV untuk analisis notebook dan dashboard."""

from pathlib import Path
import pandas as pd

from modules.config import DASHBOARD_DATA_PATH, DAY_DATA_PATH, HOUR_DATA_PATH


def load_csv_data(
    file_path: Path,
    parse_dates: list[str] | None = None,
) -> pd.DataFrame:
    """Memuat berkas CSV menjadi DataFrame baru dengan opsi parsing tanggal."""
    return pd.read_csv(file_path, parse_dates=parse_dates)


def load_day_data(file_path: Path = DAY_DATA_PATH) -> pd.DataFrame:
    """Memuat dataset harian day.csv."""
    return load_csv_data(file_path)


def load_hour_data(file_path: Path = HOUR_DATA_PATH) -> pd.DataFrame:
    """Memuat dataset per jam hour.csv."""
    return load_csv_data(file_path)


def load_dashboard_data(file_path: Path = DASHBOARD_DATA_PATH) -> pd.DataFrame:
    """Memuat main_data.csv untuk dashboard dengan kolom dteday bertipe datetime."""
    return load_csv_data(file_path, parse_dates=["dteday"])
