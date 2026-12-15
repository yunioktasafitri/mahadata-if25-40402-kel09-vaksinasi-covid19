"""Buat data rekaan deterministik untuk uji fungsi, tanpa catatan individu."""

import csv
import math
from datetime import date, timedelta
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "data/sample/owid-covid-data.csv"
with path.open("w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        "iso_code continent location date new_cases new_deaths population people_vaccinated_per_hundred people_fully_vaccinated_per_hundred stringency_index median_age aged_65_older gdp_per_capita population_density".split()
    )
    for i in range(8):
        for d in range(7 * 26):
            t = date(2021, 1, 4) + timedelta(days=d)
            cases = round(60 + 30 * math.sin(d / 12 + i) + i * 3)
            v = round(d * (0.3 + i / 40), 2)
            w.writerow(
                [
                    f"X{i:02}",
                    "Demo" + str(i // 4),
                    f"Contoh {i+1}",
                    t,
                    cases,
                    (cases + i) % 5,
                    500000 + 130000 * i,
                    v if d % 5 == 0 else "",
                    max(0, v - 10) if d % 5 == 0 else "",
                    70 - d // 5,
                    25 + i,
                    5 + i,
                    4000 + i * 500,
                    120 + i,
                ]
            )

with (path.parent / "WHO-COVID-19-global-data.csv.xls").open("w", newline="") as h, (
    path.parent / "country_vaccinations.csv.xls"
).open("w", newline="") as v:
    who = csv.writer(h, delimiter=";", lineterminator="\n")
    vx = csv.writer(v, lineterminator="\n")
    who.writerow(["Country_code", "Date_reported", "New_cases", "New_deaths"])
    vx.writerow(["iso_code", "date", "people_fully_vaccinated_per_hundred"])
    for i in range(8):
        for week in range(12):
            sunday = date(2021, 1, 10) + timedelta(weeks=week)
            who.writerow([f"X{i}", sunday.strftime("%d/%m/%Y"), 410 + week + i, 10 + i])
            vx.writerow([f"X{i:02}", sunday, week * 3 + i])
