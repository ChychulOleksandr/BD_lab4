from datetime import datetime
import pandas as pd
from sqlalchemy import text
from config import engine

VALID_DIRS = {
    "N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
    "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW",
}


def load_csv_to_v1(csv_path="GlobalWeatherRepository.csv", max_rows=None):
    df = pd.read_csv(csv_path)
    if max_rows:
        df = df.head(max_rows)

    required_cols = [
        "country", "location_name", "wind_degree", "wind_kph",
        "wind_direction", "last_updated", "sunrise",
        "air_quality_Carbon_Monoxide", "air_quality_Ozone",
        "air_quality_Nitrogen_dioxide", "air_quality_Sulphur_dioxide",
        "air_quality_PM2.5", "air_quality_PM10",
        "air_quality_us-epa-index", "air_quality_gb-defra-index",
    ]
    df = df.dropna(subset=required_cols)

    records = []
    for _, row in df.iterrows():
        w_dir = str(row["wind_direction"]).strip().upper()
        if w_dir not in VALID_DIRS:
            continue
        records.append({
            "country": str(row["country"]).strip(),
            "location_name": str(row["location_name"]).strip(),
            "wind_degree": int(row["wind_degree"]),
            "wind_kph": float(row["wind_kph"]),
            "wind_direction": w_dir,
            "last_updated": pd.to_datetime(row["last_updated"]).date(),
            "sunrise": datetime.strptime(str(row["sunrise"]).strip(), "%I:%M %p").time(),
            "co": float(row["air_quality_Carbon_Monoxide"]),
            "ozone": float(row["air_quality_Ozone"]),
            "no2": float(row["air_quality_Nitrogen_dioxide"]),
            "so2": float(row["air_quality_Sulphur_dioxide"]),
            "pm2_5": float(row["air_quality_PM2.5"]),
            "pm10": float(row["air_quality_PM10"]),
            "epa": int(row["air_quality_us-epa-index"]),
            "defra": int(row["air_quality_gb-defra-index"]),
        })

    insert_sql = text("""
        INSERT INTO weather_records (
            country, location_name, wind_degree, wind_kph, wind_direction,
            last_updated, sunrise, air_quality_carbon_monoxide, air_quality_ozone,
            air_quality_nitrogen_dioxide, air_quality_sulphur_dioxide,
            air_quality_pm2_5, air_quality_pm10,
            air_quality_us_epa_index, air_quality_gb_defra_index
        ) VALUES (
            :country, :location_name, :wind_degree, :wind_kph, :wind_direction,
            :last_updated, :sunrise, :co, :ozone, :no2, :so2,
            :pm2_5, :pm10, :epa, :defra
        )
    """)

    with engine.begin() as conn:
        for i in range(0, len(records), 5000):
            conn.execute(insert_sql, records[i : i + 5000])

    print(f"Успішно завантажено {len(records)} записів у початкову таблицю weather_records.")


if __name__ == "__main__":
    load_csv_to_v1()