from datetime import date, time
from typing import List, Optional
from models.weather import AirQuality, WeatherRecord, WindDirection
from repositories.weather_repository import WeatherRepository


class WeatherService:
    def __init__(self, repository: WeatherRepository):
        self.repository = repository

    @staticmethod
    def evaluate_good_to_go_out(
        us_epa_index: int,
        pm2_5: float,
        pm10: float,
        carbon_monoxide: float,
    ) -> bool:
        """
        Формула оцінки стану повітря («Чи варто виходити на вулицю»):
        - Індекс якості повітря США (US EPA) <= 2 (Good або Moderate)
        - Дрібнодисперсний пил PM2.5 <= 35.0 мкг/м³
        - Пил PM10 <= 50.0 мкг/м³
        - Чадний газ (CO) <= 4000.0 мкг/м³
        """
        return (
            us_epa_index <= 2
            and pm2_5 <= 35.0
            and pm10 <= 50.0
            and carbon_monoxide <= 4000.0
        )

    def search_weather(
        self,
        country: str,
        target_date: Optional[date] = None,
        location_name: Optional[str] = None,
        only_safe_to_go_out: bool = False,
    ) -> List[WeatherRecord]:
        return self.repository.find_weather(
            country=country,
            target_date=target_date,
            location_name=location_name,
            only_safe_to_go_out=only_safe_to_go_out,
        )

    def create_weather_observation(
        self,
        country: str,
        location_name: str,
        wind_degree: int,
        wind_kph: float,
        wind_direction: WindDirection,
        last_updated: date,
        sunrise: time,
        co: float,
        ozone: float,
        no2: float,
        so2: float,
        pm2_5: float,
        pm10: float,
        us_epa_index: int,
        gb_defra_index: int,
    ) -> WeatherRecord:
        is_safe = self.evaluate_good_to_go_out(us_epa_index, pm2_5, pm10, co)
        record = WeatherRecord(
            country=country,
            location_name=location_name,
            wind_degree=wind_degree,
            wind_kph=wind_kph,
            wind_direction=wind_direction,
            last_updated=last_updated,
            sunrise=sunrise,
            air_quality=AirQuality(
                air_quality_carbon_monoxide=co,
                air_quality_ozone=ozone,
                air_quality_nitrogen_dioxide=no2,
                air_quality_sulphur_dioxide=so2,
                air_quality_pm2_5=pm2_5,
                air_quality_pm10=pm10,
                air_quality_us_epa_index=us_epa_index,
                air_quality_gb_defra_index=gb_defra_index,
                is_good_to_go_out=is_safe,
            ),
        )
        return self.repository.add_record(record)