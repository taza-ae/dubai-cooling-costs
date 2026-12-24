"""How far is the monthly sum of the model from the same home computed hour by hour?

The model multiplies monthly statistics: it spreads the sun and the heat of people evenly over 24 hours. This script
runs the same heat balance through every hour of 2016 to 2024 with the temperature, the humidity and the sun of that
hour, for the five homes, and writes what each simplification is worth. Three ways of treating the home's mass:

    monthly   what the model does: the gains of a month spread over all its hours
    mass      the sun warms the rooms with a delay: a first-order lag of TAU hours on the solar gain
    no_mass   the sun of an hour is heat in the room in the same hour; the other extreme

Output: data/hourly_check.csv (home, method, cooling heat and its ratio to the model's own monthly sum).

Run:  python scripts/hourly_check.py --cache PATH_TO_DUBAI_CLIMATE_CACHE --power FOLDER_WITH_POWER_FILES
Needs pandas, numpy and pyarrow (requirements-build.txt). The model and its tests need none of them.
"""
import argparse
import csv
import datetime
import glob
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "..", "python"))
import degree_hours as dg                                      # noqa: E402
import solar                                                   # noqa: E402
import dubai_cooling_costs as m                                # noqa: E402

YEARS = range(2016, 2025)
TAU = 6.0                                                      # hours; a furnished flat with concrete floors
POINT = dict(dg.POINTS)["coast"]


def sun_by_hour(folder):
    """{(year, month, day, utc hour): (horizontal, mean of the four walls)} in W/m2."""
    out = {}
    for path in sorted(glob.glob(os.path.join(folder, "power_*.csv"))):
        for y, mo, dy, hr, ghi, dni, dif in solar.read(path):
            if y not in YEARS or min(ghi, dni, dif) < 0:
                continue
            alt, az = solar.sun(datetime.date(y, mo, dy).timetuple().tm_yday, hr + 0.5)
            walls = 0.0
            for face in solar.FACES.values():
                direct = dni * max(0.0, math.cos(math.radians(alt)) * math.cos(math.radians(az - face))) if alt > 0 else 0.0
                walls += (direct + 0.5 * dif + 0.5 * solar.ALBEDO * ghi) / 4.0
            out[(y, mo, dy, hr)] = (ghi, walls)
    return out


def heat(home, temp, w_out, roof_sun, wall_sun, thermostat=24.0, scenario="central"):
    """Mean yearly heat (kWh) removed when every hour is computed on its own; model.estimate()'s formulas."""
    h, e, s, c = m.A["homes"][home], m.A["envelopes"]["current_rules"], m.A["scenarios"][scenario], m.A["constants"]
    r = m.estimate(home=home, thermostat_c=thermostat, scenario=scenario)
    loss, wall = r["heat_loss_w_per_k"], h["outside_wall_m2"] * (1 - h["window_share"])
    glass, volume = h["outside_wall_m2"] * h["window_share"], h["floor_area_m2"] * h["ceiling_height_m"]
    gain = (glass * e["window_g"] * s["window_shading"] * wall_sun
            + c["wall_solar_absorptance"] * c["outside_surface_resistance_m2k_w"]
            * (e["wall_u"] * wall * wall_sun + e["roof_u"] * h["roof_m2"] * roof_sun))
    gain = gain + r["inside_gain_w"]
    on = temp > np.maximum(thermostat - s["open_window_margin_c"], thermostat - gain / loss)
    sensible = np.where(on, np.maximum(0.0, loss * (temp - thermostat) + gain), 0.0)
    w_in = m.humidity_ratio_g_per_kg(thermostat, c["indoor_relative_humidity"])
    latent = np.where(on, c["latent_kwh_per_m3_gkg"] * 1000 * s["air_changes_per_hour"] * volume
                      * np.maximum(0.0, w_out - w_in) + r["people_moisture_w"], 0.0)
    return float((sensible + latent).sum()) / 1000.0 / len(YEARS)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", required=True)
    ap.add_argument("--power", required=True)
    a = ap.parse_args()
    t, d, local = dg.load(a.cache)
    sun = sun_by_hour(a.power)
    idx = t.index
    first = int(idx.searchsorted(idx[-1].replace(year=YEARS[0], month=1, day=1, hour=0)))
    sel = np.array([i for i in range(first, len(idx)) if (idx[i].year, idx[i].month, idx[i].day, idx[i].hour) in sun])
    offset = m.A["points"]["coast"]["station_offset_c"]
    temp = t[POINT].to_numpy(dtype="float64")[sel] + offset
    w_out = dg.humidity_ratio_g_per_kg(d[POINT].to_numpy(dtype="float64")[sel])
    pairs = np.array([sun[(x.year, x.month, x.day, x.hour)] for x in idx[sel]])
    month = np.array([x.month for x in local[sel]])
    even = np.empty_like(pairs)
    for k in range(1, 13):
        even[month == k] = pairs[month == k].mean(axis=0)
    lag = np.empty_like(pairs)
    state, step = pairs[:24].mean(axis=0), 1 - math.exp(-1 / TAU)
    for i, p in enumerate(pairs):
        state = state + step * (p - state)
        lag[i] = state
    rows = []
    for home in m.A["homes"]:
        base = heat(home, temp, w_out, even[:, 0], even[:, 1])
        for name, g in (("monthly", even), ("mass", lag), ("no_mass", pairs)):
            v = heat(home, temp, w_out, g[:, 0], g[:, 1])
            rows.append([home, name, round(v), round(v / base, 4)])
    with open(os.path.join(HERE, "..", "data", "hourly_check.csv"), "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["home", "method", "cooling_heat_kwh_year", "ratio_to_monthly"])
        w.writerows(rows)
    for r in rows:
        print(*r)
    for home in m.A["homes"]:
        print(home, round(m.estimate(home=home)["year"]["cooling_heat_kwh"]))


if __name__ == "__main__":
    main()
