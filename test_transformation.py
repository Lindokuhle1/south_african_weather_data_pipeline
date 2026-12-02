
from src.extraction.cities import CITIES
from src.extraction.weather_client import fetch_weather
from src.transformation.transform import transform_weather


def main():

    city = CITIES[0]

    raw_data = fetch_weather(city)

    df = transform_weather(raw_data, city)

    print("\nTransformation successful!")

    print("\nDataFrame:")
    print(df.head())

    print("\nData types:")
    print(df.dtypes)

    print("\nDataset information:")
    print(df.info())

    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nTotal records:", len(df))


if __name__ == "__main__":
    main()
