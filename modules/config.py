"""Konstanta terpusat untuk path, pemetaan kategori, binning, dan palet warna."""

from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parents[1]
DATA_DIR: Path = PROJECT_ROOT / "data"
DAY_DATA_PATH: Path = DATA_DIR / "day.csv"
HOUR_DATA_PATH: Path = DATA_DIR / "hour.csv"
DASHBOARD_DATA_PATH: Path = PROJECT_ROOT / "dashboard" / "main_data.csv"

TEMP_MAX_C: float = 41.0
ATEMP_MAX_C: float = 50.0
HUM_MAX_PCT: float = 100.0
WINDSPEED_MAX_KMH: float = 67.0
ATEMP_DIFF_THRESHOLD: float = 0.35

SEASON_MAP: dict[int, str] = {
    1: "Winter",
    2: "Spring",
    3: "Summer",
    4: "Fall",
}
SEASON_ORDER: list[str] = ["Winter", "Spring", "Summer", "Fall"]

YEAR_MAP: dict[int, int] = {0: 2011, 1: 2012}

WEEKDAY_MAP: dict[int, str] = {
    0: "Sunday",
    1: "Monday",
    2: "Tuesday",
    3: "Wednesday",
    4: "Thursday",
    5: "Friday",
    6: "Saturday",
}

DAY_TYPE_MAP: dict[int, str] = {
    0: "Akhir Pekan/Libur",
    1: "Hari Kerja",
}
DAY_TYPE_ORDER: list[str] = ["Hari Kerja", "Akhir Pekan/Libur"]
WORKDAY_LABEL: str = DAY_TYPE_MAP[1]

WEATHER_MAP: dict[int, str] = {
    1: "Cerah",
    2: "Berkabut/Berawan",
    3: "Hujan/Salju Ringan",
    4: "Cuaca Ekstrem",
}
WEATHER_ORDER: list[str] = [
    "Cerah",
    "Berkabut/Berawan",
    "Hujan/Salju Ringan",
    "Cuaca Ekstrem",
]
MAIN_WEATHER_ORDER: list[str] = [
    "Cerah",
    "Berkabut/Berawan",
    "Hujan/Salju Ringan",
]
BASELINE_WEATHER: str = "Cerah"
EXTREME_WEATHER_LABEL: str = WEATHER_MAP[4]

TIME_SLOT_BINS: list[int] = [-1, 5, 9, 15, 19, 23]
TIME_SLOT_LABELS: list[str] = [
    "Dini Hari (00-05)",
    "Puncak Pagi (06-09)",
    "Siang (10-15)",
    "Puncak Sore (16-19)",
    "Malam (20-23)",
]

TEMP_ZONE_BINS: list[float] = [float("-inf"), 10.0, 20.0, 30.0, float("inf")]
TEMP_ZONE_LABELS: list[str] = [
    "Dingin (<10°C)",
    "Sejuk (10-20°C)",
    "Hangat (20-30°C)",
    "Panas (>=30°C)",
]

DEMAND_TIER_BINS: list[float] = [-1.0, 50.0, 250.0, float("inf")]
DEMAND_TIER_LABELS: list[str] = [
    "Rendah (<=50)",
    "Sedang (51-250)",
    "Tinggi (>250)",
]

DASHBOARD_COLUMNS: list[str] = [
    "dteday",
    "year",
    "mnth",
    "hr",
    "season_label",
    "weekday_name",
    "workingday",
    "day_type",
    "holiday",
    "weathersit",
    "weather_label",
    "temp_c",
    "atemp_c",
    "hum_pct",
    "windspeed_kmh",
    "casual",
    "registered",
    "cnt",
    "time_slot",
    "temp_zone",
    "demand_tier",
]

WORKDAY_MORNING_SPAN: tuple[int, int] = (6, 9)
WORKDAY_EVENING_SPAN: tuple[int, int] = (16, 19)
WEEKEND_PEAK_SPAN: tuple[int, int] = (11, 16)
MORNING_PEAK_WINDOW: tuple[int, int] = (6, 10)

COLOR_REGISTERED: str = "#1F4E79"
COLOR_CASUAL: str = "#D95F02"
COLOR_HIGHLIGHT_BG: str = "#E8F1F8"
COLOR_TEXT_MUTED: str = "#4A5568"
COLOR_GRID_LINE: str = "#FFFFFF"
HEATMAP_CMAP: str = "YlGnBu"
