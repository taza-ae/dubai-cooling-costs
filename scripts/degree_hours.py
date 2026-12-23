"""Cooling degree hours and moisture hours for Dubai, by month, from hourly ERA5.

Input: the hourly cache written by `scripts/fetch.py` of https://github.com/taza-ae/dubai-climate
(two Parquet files, hours in UTC, one column per ERA5 grid point):

    copernicus_era5__temperature_2m.parquet    air temperature at 2 m, deg C
    copernicus_era5__dew_point_2m.parquet      dew point at 2 m, deg C

Output, in data/:

    degree_hours.csv            point, period, month, base_c -> mean cooling degree hours of that month and the
                                mean number of its hours warmer than the base
    moisture_hours.csv          point, period, month, indoor_g_per_kg -> mean moisture hours of that month
    degree_hours_by_year.csv    point, year, base_c -> cooling degree hours of the whole year
    climate_months.csv          point, period, month -> hours, mean temperature, mean dew point, 99.6th percentile

Definitions (all hours are Dubai local time, UTC+4, no daylight saving):

    cooling degree hours at base B  = sum over the hours of the month of max(0, T_outdoor - B)        [K h]
    moisture hours at indoor level W = sum over the hours of the month of max(0, w_outdoor - W)        [(g/kg) h]

where w is the humidity ratio in grams of water per kilogram of dry air, from the dew point by the Magnus formula
(Alduchov and Eskridge 1996 coefficients, as in dubai-climate) at 1013.25 hPa.

Run:  python scripts/degree_hours.py --cache PATH_TO_CACHE
Needs pandas, numpy and pyarrow (see requirements-build.txt). The model and its tests need none of them.
"""
import argparse
import csv
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")

POINTS = [  # same four points as dubai-climate
    ("coast", "25.25N_55.25E"),
    ("coast_west", "25.00N_55.00E"),
    ("suburbs", "25.00N_55.25E"),
    ("inland", "25.00N_55.50E"),
]
PERIODS = [(1980, 1989), (1990, 1999), (2000, 2009), (2010, 2019), (2016, 2025)]
BASES = list(range(8, 35))                    # deg C
INDOOR_W = [x / 2 for x in range(12, 31)]     # 6.0 to 15.0 g/kg
YEAR_BASES = [18, 21, 24, 27]
PRESSURE_HPA = 1013.25


def humidity_ratio_g_per_kg(dew_point_c):
    """Grams of water vapour per kilogram of dry air at sea-level pressure."""
    e = 6.1094 * np.exp(17.625 * dew_point_c / (243.04 + dew_point_c))      # hPa
    return 621.945 * e / (PRESSURE_HPA - e)


def load(cache):
    t = pd.read_parquet(os.path.join(cache, "copernicus_era5__temperature_2m.parquet"))
    d = pd.read_parquet(os.path.join(cache, "copernicus_era5__dew_point_2m.parquet"))
    local = t.index + pd.Timedelta(hours=4)
    return t, d, local


def write(name, header, rows):
    path = os.path.join(DATA, name)
    with open(path, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True, help="folder with the two hourly Parquet files")
    a = ap.parse_args()
    t, d, local = load(a.cache)
    year = np.asarray(local.year)
    month = np.asarray(local.month)

    dh, mh, cm, by = [], [], [], []
    for point, cell in POINTS:
        temp = t[cell].to_numpy(dtype="float64")
        w = humidity_ratio_g_per_kg(d[cell].to_numpy(dtype="float64"))
        for first, last in PERIODS:
            n_years = last - first + 1
            in_period = (year >= first) & (year <= last)
            for m in range(1, 13):
                sel = in_period & (month == m)
                tm, wm = temp[sel], w[sel]
                hours = tm.size / n_years
                period = f"{first}-{last}"
                for b in BASES:
                    dh.append([point, period, m, b, round(float(np.clip(tm - b, 0, None).sum()) / n_years, 1),
                               round(float((tm > b).sum()) / n_years, 1)])
                for wi in INDOOR_W:
                    mh.append([point, period, m, wi, round(float(np.clip(wm - wi, 0, None).sum()) / n_years, 1)])
                cm.append([point, period, m, round(hours, 1), round(float(tm.mean()), 2),
                           round(float(d[cell].to_numpy(dtype="float64")[sel].mean()), 2),
                           round(float(wm.mean()), 2), round(float(np.percentile(tm, 99.6)), 1)])
        full_years = [y for y in range(1950, int(year.max()) + 1) if (year == y).sum() >= 8760]
        for y in full_years:
            ty = temp[year == y]
            for b in YEAR_BASES:
                by.append([point, y, b, round(float(np.clip(ty - b, 0, None).sum()), 0)])

    write("degree_hours.csv", ["point", "period", "month", "base_c", "degree_hours", "hours_above"], dh)
    write("moisture_hours.csv", ["point", "period", "month", "indoor_g_per_kg", "moisture_hours"], mh)
    write("climate_months.csv", ["point", "period", "month", "hours", "temp_mean_c", "dew_point_mean_c",
                                 "humidity_ratio_mean_g_per_kg", "temp_p996_c"], cm)
    write("degree_hours_by_year.csv", ["point", "year", "base_c", "degree_hours"], by)
    last_hour = str(local.max())
    with open(os.path.join(DATA, "climate_meta.txt"), "w") as f:
        f.write("ERA5 hourly data read through the dubai-climate cache; last local hour in the cache: %s\n" % last_hour)


if __name__ == "__main__":
    main()
