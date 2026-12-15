# presentation/cli.py
from datetime import datetime
from models.weather import WindDirection
from services.weather_service import WeatherService


class WeatherCLI:
    def __init__(self, service: WeatherService):
        self.service = service

    def run(self):
        while True:
            print("\n=== ПОГОДНИЙ ДОВІДНИК (ВАРІАНТ 2: СТАН ПОВІТРЯ) ===")
            print("1. Пошук погоди за країною, датою та додатковими параметрами")
            print("2. Додати новий запис спостереження (перевірка формули у сервісі)")
            print("0. Вихід")
            choice = input("Оберіть дію: ").strip()

            if choice == "1":
                self._handle_search()
            elif choice == "2":
                self._handle_create()
            elif choice == "0":
                break
            else:
                print("Невідома команда.")

    def _handle_search(self):
        country = input("Введіть країну (наприклад, Ukraine): ").strip()
        date_str = input("Введіть дату (РРРР-ММ-ДД або Enter для всіх дат): ").strip()
        city = input("Місто (необов'язково, Enter щоб пропустити): ").strip()
        only_safe = input("Показувати лише дні, коли варто виходити? (y/n): ").strip().lower() == "y"

        target_date = None
        if date_str:
            try:
                target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                print("Неправильний формат дати. Використовуйте РРРР-ММ-ДД.")
                return

        records = self.service.search_weather(
            country=country,
            target_date=target_date,
            location_name=city or None,
            only_safe_to_go_out=only_safe,
        )

        if not records:
            print("Записів за вказаними критеріями не знайдено.")
            return

        print(f"\nЗнайдено записів: {len(records)}")
        for r in records:
            aq = r.air_quality
            walk_text = "ТАК (повітря безпечне)" if aq.is_good_to_go_out else "НІ (підвищене забруднення)"
            print("-" * 70)
            print(f"Країна: {r.country} | Місто: {r.location_name} | Дата: {r.last_updated} | Схід сонця: {r.sunrise}")
            print(f"Вітер: {r.wind_kph} км/год, напрямок: {r.wind_direction.value} ({r.wind_degree}°)")
            print(
                f"Стан повітря -> CO: {aq.air_quality_carbon_monoxide}, O3: {aq.air_quality_ozone}, "
                f"NO2: {aq.air_quality_nitrogen_dioxide}, SO2: {aq.air_quality_sulphur_dioxide}, "
                f"PM2.5: {aq.air_quality_pm2_5}, PM10: {aq.air_quality_pm10}, "
                f"US-EPA: {aq.air_quality_us_epa_index}, GB-DEFRA: {aq.air_quality_gb_defra_index}"
            )
            print(f"Чи варто виходити на вулицю: {walk_text}")

    def _handle_create(self):
        country = input("Країна: ").strip()
        city = input("Місто: ").strip()
        pm2_5 = float(input("PM2.5 (наприклад, 12.5 або 65.0): "))
        pm10 = float(input("PM10 (наприклад, 20.0): "))
        co = float(input("CO (наприклад, 350.0): "))
        epa = int(input("US EPA Index (1..6): "))

        created = self.service.create_weather_observation(
            country=country,
            location_name=city,
            wind_degree=180,
            wind_kph=14.5,
            wind_direction=WindDirection.S,
            last_updated=datetime.today().date(),
            sunrise=datetime.strptime("06:15", "%H:%M").time(),
            co=co,
            ozone=45.0,
            no2=12.0,
            so2=5.0,
            pm2_5=pm2_5,
            pm10=pm10,
            us_epa_index=epa,
            gb_defra_index=2,
        )
        print(f"Запис збережено (ID={created.id}). Чи варто виходити: {created.air_quality.is_good_to_go_out}")