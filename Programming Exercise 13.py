"""Project population change for ten Florida cities from 2025 through 2045.

Population estimates are U.S. Census Bureau Vintage 2025 estimates for July 1,
2025. Future values are classroom projections generated with example rates.
"""

import sqlite3
from pathlib import Path

import matplotlib.pyplot as plt


def create_database(database_name):
    """Create the database table if it does not already exist."""
    with sqlite3.connect(database_name) as connection:
        connection.execute(
            """CREATE TABLE IF NOT EXISTS population (
                   city TEXT NOT NULL,
                   year INTEGER NOT NULL,
                   population INTEGER NOT NULL,
                   PRIMARY KEY (city, year)
               )"""
        )


def insert_2025_population(database_name):
    """Store 2025 population estimates for ten Florida cities."""
    # Source: U.S. Census Bureau, Vintage 2025 city and town estimates.
    # https://www.census.gov/data/tables/time-series/demo/popest/2020s-total-cities-and-towns.html
    city_data = [
        ("Cape Coral", 236264),
        ("Fort Lauderdale", 188677),
        ("Hialeah", 230968),
        ("Jacksonville", 1017689),
        ("Miami", 489812),
        ("Orlando", 333888),
        ("Port St. Lucie", 268062),
        ("St. Petersburg", 264033),
        ("Tallahassee", 204902),
        ("Tampa", 413554),
    ]

    with sqlite3.connect(database_name) as connection:
        connection.executemany(
            "INSERT OR IGNORE INTO population (city, year, population) "
            "VALUES (?, 2025, ?)",
            [(city, population) for city, population in city_data],
        )


def simulate_population(database_name):
    """Insert 20 years of population projections using changing rates."""
    # Negative rates model decline; positive rates model growth.
    annual_rates = [
        0.012, 0.008, -0.004, 0.015, 0.006,
        -0.002, 0.011, -0.005, 0.009, 0.013,
        0.004, -0.003, 0.014, 0.007, -0.006,
        0.010, 0.005, -0.002, 0.012, 0.008,
    ]

    with sqlite3.connect(database_name) as connection:
        cities = connection.execute(
            "SELECT city, population FROM population "
            "WHERE year = 2025 ORDER BY city"
        ).fetchall()

        for city_index, (city, starting_population) in enumerate(cities):
            current_population = starting_population

            for year_index, rate in enumerate(annual_rates, start=1):
                # A small city-specific adjustment gives each city different rates.
                city_rate = rate + (city_index % 5) * 0.001
                current_population = max(
                    1, round(current_population * (1 + city_rate))
                )
                year = 2025 + year_index
                connection.execute(
                    "INSERT OR REPLACE INTO population "
                    "(city, year, population) VALUES (?, ?, ?)",
                    (city, year, current_population),
                )


def display_city_growth(database_name):
    """Ask the user to choose a city, then display its population chart."""
    with sqlite3.connect(database_name) as connection:
        cities = [
            row[0]
            for row in connection.execute(
                "SELECT DISTINCT city FROM population ORDER BY city"
            ).fetchall()
        ]

        print("\nChoose a Florida city to view its population projection:")
        for number, city in enumerate(cities, start=1):
            print(f"{number}. {city}")

        while True:
            choice = input("\nEnter a city number (1-10): ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(cities):
                selected_city = cities[int(choice) - 1]
                break
            print(f"Please enter a number from 1 to {len(cities)}.")

        rows = connection.execute(
            "SELECT year, population FROM population "
            "WHERE city = ? ORDER BY year",
            (selected_city,),
        ).fetchall()

    years = [row[0] for row in rows]
    populations = [row[1] for row in rows]

    print(f"\nPopulation projection for {selected_city}:")
    print(f"2025: {populations[0]:,}")
    print(f"2045: {populations[-1]:,}")
    print("A chart window will open with the 20-year projection.")

    plt.figure(figsize=(10, 6))
    plt.plot(years, populations, marker="o", linewidth=2, color="royalblue")
    plt.title(f"Population Projection for {selected_city} (2025-2045)")
    plt.xlabel("Year")
    plt.ylabel("Population")
    plt.grid(True, linestyle="--", alpha=0.5)
    plt.xticks(range(2025, 2046, 2), rotation=45)
    plt.tight_layout()
    plt.show()


def main():
    """Create the database, seed it, simulate changes, and chart one city."""
    database_name = Path(__file__).resolve().with_name("population_EE.db")
    print("FLORIDA CITY POPULATION PROJECT")
    print(f"Database: {database_name.name}")

    create_database(database_name)
    insert_2025_population(database_name)
    simulate_population(database_name)
    display_city_growth(database_name)


if __name__ == "__main__":
    main()
