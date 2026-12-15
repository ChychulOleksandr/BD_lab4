# main.py
from config import SessionLocal
from presentation.cli import WeatherCLI
from repositories.weather_repository import WeatherRepository
from services.weather_service import WeatherService


def main():
    session = SessionLocal()
    try:
        repo = WeatherRepository(session)
        service = WeatherService(repo)
        cli = WeatherCLI(service)
        cli.run()
    finally:
        session.close()


if __name__ == "__main__":
    main()