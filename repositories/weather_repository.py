from datetime import date
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from models.weather import AirQuality, WeatherRecord


class WeatherRepository:
    def __init__(self, session: Session):
        self.session = session

    def find_weather(
        self,
        country: str,
        target_date: Optional[date] = None,
        location_name: Optional[str] = None,
        only_safe_to_go_out: bool = False,
    ) -> List[WeatherRecord]:
        query = (
            self.session.query(WeatherRecord)
            .options(joinedload(WeatherRecord.air_quality))
            .join(WeatherRecord.air_quality)
            .filter(WeatherRecord.country.ilike(f"%{country.strip()}%"))
        )

        if target_date is not None:
            query = query.filter(WeatherRecord.last_updated == target_date)

        if location_name:
            query = query.filter(
                WeatherRecord.location_name.ilike(f"%{location_name.strip()}%")
            )

        if only_safe_to_go_out:
            query = query.filter(AirQuality.is_good_to_go_out.is_(True))

        return query.limit(50).all()

    def add_record(self, record: WeatherRecord) -> WeatherRecord:
        self.session.add(record)
        self.session.commit()
        self.session.refresh(record)
        return record