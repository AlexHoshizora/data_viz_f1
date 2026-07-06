"""Chargement et nettoyage des données F1 (Ergast dataset, 1950-2024)."""

from pathlib import Path
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"

NA_VALUES = ["\\N"]


def _read(name, **kwargs):
    return pd.read_csv(DATA_DIR / f"{name}.csv", na_values=NA_VALUES, **kwargs)


def load_all():
    """Charge tous les CSV et renvoie un dict de DataFrames nettoyés."""
    circuits = _read("circuits")
    constructors = _read("constructors")
    drivers = _read("drivers")
    races = _read("races", parse_dates=["date"])
    results = _read("results")
    status = _read("status")
    driver_standings = _read("driver_standings")
    constructor_standings = _read("constructor_standings")
    constructor_results = _read("constructor_results")
    qualifying = _read("qualifying")
    pit_stops = _read("pit_stops")
    lap_times = _read("lap_times")
    seasons = _read("seasons")
    sprint_results = _read("sprint_results")

    drivers["full_name"] = drivers["forename"] + " " + drivers["surname"]

    for col in ["position", "grid", "points", "laps", "milliseconds", "rank"]:
        if col in results.columns:
            results[col] = pd.to_numeric(results[col], errors="coerce")

    return {
        "circuits": circuits,
        "constructors": constructors,
        "drivers": drivers,
        "races": races,
        "results": results,
        "status": status,
        "driver_standings": driver_standings,
        "constructor_standings": constructor_standings,
        "constructor_results": constructor_results,
        "qualifying": qualifying,
        "pit_stops": pit_stops,
        "lap_times": lap_times,
        "seasons": seasons,
        "sprint_results": sprint_results,
    }


def results_full(data):
    """Table results enrichie avec pilotes / constructeurs / courses / circuits / statut."""
    r = data["results"].merge(data["races"][["raceId", "year", "round", "name", "date", "circuitId"]],
                               on="raceId", how="left", suffixes=("", "_race"))
    r = r.merge(data["drivers"][["driverId", "full_name", "code", "nationality"]],
                on="driverId", how="left", suffixes=("", "_driver"))
    r = r.merge(data["constructors"][["constructorId", "name"]].rename(columns={"name": "constructor_name"}),
                on="constructorId", how="left")
    r = r.merge(data["circuits"][["circuitId", "name", "country", "location", "lat", "lng"]]
                .rename(columns={"name": "circuit_name"}), on="circuitId", how="left")
    r = r.merge(data["status"], on="statusId", how="left")
    return r


if __name__ == "__main__":
    d = load_all()
    for k, v in d.items():
        print(f"{k}: {v.shape}")
