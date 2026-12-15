import enum
from sqlalchemy import (
    Boolean,
    Column,
    Date,
    Enum,
    Float,
    ForeignKey,
    Integer,
    String,
    Time,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class WindDirection(enum.Enum):
    N = "N"
    NNE = "NNE"
    NE = "NE"
    ENE = "ENE"
    E = "E"
    ESE = "ESE"
    SE = "SE"
    SSE = "SSE"
    S = "S"
    SSW = "SSW"
    SW = "SW"
    WSW = "WSW"
    W = "W"
    WNW = "WNW"
    NW = "NW"
    NNW = "NNW"


class WeatherRecord(Base):
    __tablename__ = "weather_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    country = Column(String(100), nullable=False, index=True)          # текст
    location_name = Column(String(150), nullable=False)                # текст (місто)
    wind_degree = Column(Integer, nullable=False)                      # ціле число
    wind_kph = Column(Float, nullable=False)                           # дробове число
    wind_direction = Column(
        Enum(WindDirection, name="wind_direction_enum"), nullable=False
    )                                                                  # enumeration
    last_updated = Column(Date, nullable=False, index=True)            # дата
    sunrise = Column(Time, nullable=False)                             # час

    air_quality = relationship(
        "AirQuality",
        back_populates="weather",
        uselist=False,
        cascade="all, delete-orphan",
    )


class AirQuality(Base):
    __tablename__ = "air_quality"

    id = Column(Integer, primary_key=True, autoincrement=True)
    weather_id = Column(
        Integer,
        ForeignKey("weather_records.id", ondelete="CASCADE"),
        nullable=False,
        unique=True,
    )
    air_quality_carbon_monoxide = Column(Float, nullable=False)
    air_quality_ozone = Column(Float, nullable=False)
    air_quality_nitrogen_dioxide = Column(Float, nullable=False)
    air_quality_sulphur_dioxide = Column(Float, nullable=False)
    air_quality_pm2_5 = Column(Float, nullable=False)
    air_quality_pm10 = Column(Float, nullable=False)
    air_quality_us_epa_index = Column(Integer, nullable=False)
    air_quality_gb_defra_index = Column(Integer, nullable=False)
    is_good_to_go_out = Column(Boolean, nullable=False)                # булеан (Завдання 3)

    weather = relationship("WeatherRecord", back_populates="air_quality")