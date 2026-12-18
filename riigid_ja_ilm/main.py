import os
import requests
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Uurida, kas suurema rahvastikutihedusega riikide pealinnades
# on kõrgem hetketemperatuur.

BASE_DIR = Path(__file__).resolve().parent
COUNTRIES_URL = "https://api.restcountries.com/countries/v5"
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

# Valimisse kuuluvad eri piirkondade riigid.
# Riikide nimed ja näitajad saadakse REST Countries API-st,
# mitte ei sisestata käsitsi.
SELECTED_CODES = {
    "EST", "FIN", "SWE", "NOR", "ISL",
    "DEU", "FRA", "ESP", "ITA", "POL",
    "JPN", "CAN", "AUS", "BRA", "EGY"
}


def get_json(url, params=None, headers=None):
    """Teeb API-päringu ja kontrollib, kas see õnnestus."""
    response = requests.get(url, params=params, headers=headers, timeout=20)
    response.raise_for_status()
    return response.json()


def get_country_data():
    """Loeb riikide andmed REST Countries API-st."""
    api_key = os.environ.get("REST_COUNTRIES_API_KEY")
    if not api_key:
        raise RuntimeError(
            "REST Countries API v5 kasutamiseks määra keskkonnamuutuja "
            "REST_COUNTRIES_API_KEY."
        )

    headers = {"Authorization": f"Bearer {api_key}"}
    countries = []
    offset = 0

    while True:
        payload = get_json(
            COUNTRIES_URL,
            params={
                "limit": 100,
                "offset": offset,
                "response_fields": (
                    "names.common,capitals,codes.alpha_3,population,area.kilometers"
                )
            },
            headers=headers
        )
        data = payload.get("data", {})
        page = data.get("objects")
        if not isinstance(page, list):
            raise RuntimeError(
                f"REST Countries API tagastas ootamatu vastuse: {payload!r}"
            )

        countries.extend(page)
        if not data.get("meta", {}).get("more"):
            break
        offset += len(page)

    result = []

    for country in countries:
        if not isinstance(country, dict):
            continue

        code = country.get("codes", {}).get("alpha_3")
        capital_list = [
            capital.get("name")
            for capital in country.get("capitals", [])
            if isinstance(capital, dict) and capital.get("name")
        ]
        population = country.get("population")
        area = country.get("area", {}).get("kilometers")

        if code not in SELECTED_CODES or not capital_list:
            continue
        if not population or not area or area <= 0:
            continue

        result.append({
            "country": country.get("names", {}).get("common", "Tundmatu"),
            "capital": capital_list[0],
            "population": population,
            "area_km2": area,
            "population_density": population / area
        })

    return result


def get_capital_coordinates(city):
    """Lei​​ab pealinna koordinaadid Open-Meteo geokodeerimise API abil."""
    data = get_json(
        GEOCODING_URL,
        params={"name": city, "count": 1, "language": "en", "format": "json"}
    )
    results = data.get("results", [])
    if not results:
        return None
    return results[0]["latitude"], results[0]["longitude"]


def get_temperature(latitude, longitude):
    """Pärib Open-Meteo API-st pealinna hetketemperatuuri."""
    data = get_json(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": "temperature_2m",
            "timezone": "auto"
        }
    )
    current = data.get("current", {})
    return current.get("temperature_2m"), current.get("time")


def collect_data():
    """Kogub mõlema API andmed ja ühendab need riigi/pealinna järgi."""
    countries = get_country_data()
    combined = []

    for country in countries:
        try:
            coordinates = get_capital_coordinates(country["capital"])
            if coordinates is None:
                print(f"Pealinna ei leitud: {country['capital']}")
                continue

            latitude, longitude = coordinates
            temperature, measured_at = get_temperature(latitude, longitude)

            if temperature is None:
                print(f"Temperatuur puudub: {country['capital']}")
                continue

            row = country.copy()
            row["latitude"] = latitude
            row["longitude"] = longitude
            row["temperature_c"] = temperature
            row["weather_time"] = measured_at
            combined.append(row)

            print(f"Lisatud: {country['country']} ({temperature} °C)")

        except requests.RequestException as error:
            print(f"API-päring ebaõnnestus ({country['country']}): {error}")
        except (KeyError, TypeError, ValueError) as error:
            print(f"Andmete töötlemise viga ({country['country']}): {error}")

    if len(combined) < 3:
        raise RuntimeError(
            "Andmeid saadi liiga vähe. Kontrolli internetiühendust ja proovi uuesti."
        )

    return pd.DataFrame(combined)


def analyze_data(df):
    """Teeb vähemalt kolm sisulist analüüsioperatsiooni."""
    print("\n========== ANALÜÜSI TULEMUSED ==========")
    print(f"Andmestikus on {len(df)} riiki.")
    print(f"Pealinnade keskmine temperatuur: {df['temperature_c'].mean():.1f} °C")

    warmest = df.loc[df["temperature_c"].idxmax()]
    coldest = df.loc[df["temperature_c"].idxmin()]
    print(
        f"Kõige soojem pealinn: {warmest['capital']} "
        f"({warmest['temperature_c']:.1f} °C)"
    )
    print(
        f"Kõige külmem pealinn: {coldest['capital']} "
        f"({coldest['temperature_c']:.1f} °C)"
    )

    print("\nSuurima rahvastikutihedusega riigid:")
    print(
        df.nlargest(5, "population_density")[
            ["country", "population_density", "temperature_c"]
        ].to_string(index=False)
    )

    # See analüüs kasutab korraga mõlema API andmeid.
    correlation = df["population_density"].corr(df["temperature_c"])
    print(
        "\nRahvastikutiheduse ja temperatuuri korrelatsioonikordaja: "
        f"{correlation:.3f}"
    )

    if correlation > 0.3:
        print("Valimis esineb positiivne seos: tiheduse kasvades kipub temperatuur tõusma.")
    elif correlation < -0.3:
        print("Valimis esineb negatiivne seos: tiheduse kasvades kipub temperatuur langema.")
    else:
        print("Valimis on rahvastikutiheduse ja temperatuuri seos nõrk või puudub.")

    print(
        "\nNB! Korrelatsioon ei tõesta põhjuslikku seost. "
        "Temperatuuri mõjutavad näiteks laiuskraad, aastaaeg ja kohalik kliima."
    )


def create_charts(df):
    """Salvestab kaks diagrammi PNG-failidena."""
    # Diagramm 1: temperatuur pealinnade kaupa.
    sorted_df = df.sort_values("temperature_c")
    plt.figure(figsize=(11, 6))
    plt.bar(sorted_df["capital"], sorted_df["temperature_c"])
    plt.title("Pealinnade hetketemperatuur")
    plt.xlabel("Pealinn")
    plt.ylabel("Temperatuur (°C)")
    plt.xticks(rotation=45, ha="right")
    plt.tight_layout()
    plt.savefig(BASE_DIR / "diagram1.png", dpi=150)
    plt.close()

    # Diagramm 2: kahe API andmete vaheline seos.
    plt.figure(figsize=(8, 6))
    plt.scatter(df["population_density"], df["temperature_c"])
    plt.title("Rahvastikutihedus ja pealinna temperatuur")
    plt.xlabel("Rahvastikutihedus (inimest/km²)")
    plt.ylabel("Temperatuur (°C)")
    plt.tight_layout()
    plt.savefig(BASE_DIR / "diagram2.png", dpi=150)
    plt.close()


def main():
    print("Andmete kogumine avalikest API-dest...")
    try:
        df = collect_data()
        df = df.sort_values("country")
        df.to_csv(BASE_DIR / "data.csv", index=False, encoding="utf-8-sig")
        print("\nKombineeritud andmed salvestati faili data.csv.")

        analyze_data(df)
        create_charts(df)
        print("\nValmis! Loodi data.csv, diagram1.png ja diagram2.png.")
    except requests.RequestException as error:
        print(f"Võrgu või API viga: {error}")
    except (RuntimeError, ValueError) as error:
        print(f"Programmi töö katkestati: {error}")


if __name__ == "__main__":
    main()
