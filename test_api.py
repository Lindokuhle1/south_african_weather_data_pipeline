
from src.extraction.cities import CITIES
from src.extraction.weather_client import fetch_weather


def main():
    city = CITIES[0]

    print(f"Extracting weather for {city['name']}...")

    data = fetch_weather(city)

    print("\nAPI extraction successful!")

    print("City:", city["name"])
    print("Latitude:", data["latitude"])
    print("Longitude:", data["longitude"])

    print("\nAvailable hourly fields:")

    for field in data["hourly"]:
        print(field)

    print("\nFirst five temperature values:")

    print(data["hourly"]["temperature_2m"][:5])


if __name__ == "__main__":
    main()
