"""Official statistics the model is compared with, tidied from Dubai's open data portal (https://data.dubai).

Input folder (--raw): the CSV files of four open datasets, as downloaded from the portal (.csv or .csv.gz):

    annual_statistics*                    DEWA, "Annual Statistics for the Power and Water Sectors"
    total_energy*type_of_consumption*     Dubai Data and Statistics Establishment, "Total Energy Required and
                                          Consumed by Type of Consumption"
    gross_power_generation_mwh*           DEWA, "Gross Power Generation in Megawatt-Hours" (by station and month)
    chiller_plant_optimization*           Dubai Airport Freezone, "Chiller Plant Optimization" (one plant, by month)

and (--climate) data/monthly.csv of https://github.com/taza-ae/dubai-climate for the cooling degree days of each
month (the file is downloaded if the path is not given).

Output, in data/official/:

    residential_electricity_by_year.csv   customers, GWh and kWh per customer, residential, by year
    power_generation_by_month.csv         MWh generated in Dubai by month, with cooling degree days of the month
    chiller_plant_by_month.csv            cooling delivered and electricity used by the plant, by month
    summary.json                          the fits and figures quoted in README.md

Only the Python standard library is needed.
"""
import argparse
import csv
import glob
import gzip
import io
import json
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "official")
CLIMATE_URL = "https://raw.githubusercontent.com/taza-ae/dubai-climate/main/data/monthly.csv"
MONTHS = {"jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "oct": 10,
          "nov": 11, "dec": 12}
DAYS = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def read(folder, pattern):
    paths = sorted(glob.glob(os.path.join(folder, pattern)))
    if not paths:
        raise SystemExit("missing input: " + pattern)
    path = paths[-1]
    raw = gzip.open(path, "rb").read() if path.endswith(".gz") else open(path, "rb").read()
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8-sig"))))


def num(text):
    return float(str(text).replace(",", "").strip())


def write(name, header, rows):
    with open(os.path.join(OUT, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)
    print(name, len(rows), "rows")


def days_in(year, month):
    return 29 if month == 2 and year % 4 == 0 else DAYS[month - 1]


def fit_line(xs, ys):
    """Least squares y = a + b x; returns a, b, r squared."""
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxx = sum((x - mx) ** 2 for x in xs)
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    b = sxy / sxx
    a = my - b * mx
    ss_res = sum((y - a - b * x) ** 2 for x, y in zip(xs, ys))
    ss_tot = sum((y - my) ** 2 for y in ys)
    return a, b, 1 - ss_res / ss_tot


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw", required=True)
    ap.add_argument("--climate")
    a = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    summary = {}

    # 1. residential customers and consumption by year
    by_year = {}
    for r in read(a.raw, "total_energy*type_of_consumption*"):
        title = " ".join(r["Title"].split())
        if title == "Residential - Number of Customer":
            by_year.setdefault(int(r["Year"]), {})["customers"] = int(num(r["Value"]))
        elif title == "Residential - Energy Consumed Units":
            by_year.setdefault(int(r["Year"]), {})["gwh"] = num(r["Value"])
        elif title == "Total Energy Requirement - G.w.h":
            by_year.setdefault(int(r["Year"]), {})["requirement_gwh"] = num(r["Value"])
    booklet = {}
    for r in read(a.raw, "annual_statistics*"):
        if r["item_name"].strip() == "Electricity Consumption" and r["type"].strip() == "Residential":
            booklet[int(r["year"])] = num(r["value"])
    rows = []
    for y in sorted(by_year):
        v = by_year[y]
        if "customers" in v and "gwh" in v:
            same = "" if y not in booklet else ("yes" if abs(booklet[y] - v["gwh"]) < 0.5 else "no")
            rows.append([y, v["customers"], int(v["gwh"]), round(v["gwh"] * 1e6 / v["customers"]), same])
    write("residential_electricity_by_year.csv",
          ["year", "residential_customers", "residential_gwh", "kwh_per_customer", "same_gwh_in_dewa_booklet"], rows)
    last = rows[-1]
    summary["residential"] = {"year": last[0], "customers": last[1], "gwh": last[2], "kwh_per_customer": last[3],
                              "kwh_per_customer_per_month": round(last[3] / 12),
                              "first_year": rows[0][0], "first_year_kwh_per_customer": rows[0][3],
                              "lowest": min((r[3], r[0]) for r in rows)}

    # 2. generation by month, with degree days
    if a.climate:
        climate_rows = list(csv.DictReader(open(a.climate, encoding="utf-8")))
    else:
        with urllib.request.urlopen(CLIMATE_URL, timeout=60) as f:
            climate_rows = list(csv.DictReader(io.StringIO(f.read().decode("utf-8"))))
    cdd = {(int(r["year"]), int(r["month"])): (float(r["cdd18"]), float(r["cdd24"]), float(r["tmean_c"]))
           for r in climate_rows if r["point"] == "coast"}
    gen = {}
    for r in read(a.raw, "gross_power_generation_mwh*"):
        stations = [k for k in r if k not in ("month", "total", "year", "load_timestamp")]
        gen[(int(r["year"]), MONTHS[r["month"].strip().lower()[:3]])] = sum(num(r[k] or 0) for k in stations)
    years = sorted({y for y, _ in gen})
    complete = {}
    for y in years:
        total = sum(gen.get((y, m), 0) for m in range(1, 13)) / 1000.0
        req = by_year.get(y, {}).get("requirement_gwh")
        complete[y] = bool(req) and all((y, m) in gen for m in range(1, 13)) and abs(total / req - 1) < 0.005
    rows = []
    for (y, m) in sorted(gen):
        rows.append([y, m, round(gen[(y, m)]), round(gen[(y, m)] / days_in(y, m) / 1000.0, 2),
                     cdd[(y, m)][0], cdd[(y, m)][1], cdd[(y, m)][2], 1 if complete[y] else 0])
    write("power_generation_by_month.csv",
          ["year", "month", "generation_mwh", "gwh_per_day", "cdd18", "cdd24", "temp_mean_c",
           "year_matches_published_total"], rows)
    good = [r for r in rows if r[7] == 1]
    fits = {}
    for label, col in (("cdd18", 4), ("cdd24", 5)):
        # one slope for all years, one level per year (the city grows): centre each year
        xs, ys = [], []
        for y in sorted({r[0] for r in good}):
            yr = [r for r in good if r[0] == y]
            x = [r[col] / days_in(r[0], r[1]) for r in yr]
            g = [r[3] for r in yr]
            mx, mg = sum(x) / 12, sum(g) / 12
            xs += [v - mx for v in x]
            ys += [v - mg for v in g]
        _, slope, r2 = fit_line(xs, ys)
        weather = sum(slope * r[col] for r in good)                       # GWh that follow the degree days
        total = sum(r[2] for r in good) / 1000.0
        fits[label] = {"gwh_per_day_per_degree_day": round(slope, 3), "r_squared": round(r2, 3),
                       "share_of_generation_following_temperature": round(weather / total, 3)}
    aug = sum(r[3] for r in good if r[1] == 8) / len({r[0] for r in good})
    jan = sum(r[3] for r in good if r[1] == 1) / len({r[0] for r in good})
    summary["generation"] = {"years_used": sorted({r[0] for r in good}),
                             "years_left_out": sorted({r[0] for r in rows} - {r[0] for r in good}),
                             "august_gwh_per_day": round(aug, 1), "january_gwh_per_day": round(jan, 1),
                             "august_to_january": round(aug / jan, 2), "fits": fits}

    # 3. the chiller plant
    rows = []
    for r in read(a.raw, "chiller_plant_optimization*"):
        trh, kwh = num(r["plant_trh"]), num(r["total_plant_kwh"])
        if trh < 100000 or kwh < 100000:     # one month of the source (November 2023) holds a thousandth of a normal month
            continue
        y, m = int(r["year"]), int(r["month"])
        c = cdd.get((y, m))
        rows.append([y, m, round(trh), round(kwh), round(kwh / trh, 3), c[0] if c else "", c[1] if c else ""])
    rows.sort()
    write("chiller_plant_by_month.csv", ["year", "month", "cooling_ton_hours", "plant_kwh", "kwh_per_ton_hour",
                                         "cdd18", "cdd24"], rows)
    full = [r for r in rows if r[5] != ""]
    _, _, r2 = fit_line([r[5] for r in full], [r[2] for r in full])
    ratios = sorted(r[4] for r in rows)
    summary["chiller_plant"] = {
        "months": len(rows), "first": "%d-%02d" % (rows[0][0], rows[0][1]), "last": "%d-%02d" % (rows[-1][0], rows[-1][1]),
        "kwh_per_ton_hour_mean": round(sum(r[3] for r in rows) / sum(r[2] for r in rows), 3),
        "kwh_per_ton_hour_lowest_month": ratios[0], "kwh_per_ton_hour_highest_month": ratios[-1],
        "cop_mean": round(3.517 / (sum(r[3] for r in rows) / sum(r[2] for r in rows)), 2),
        "r_squared_cooling_against_cdd18": round(r2, 3),
        "august_to_january_cooling": round(
            sum(r[2] for r in rows if r[1] == 8) / len([r for r in rows if r[1] == 8])
            / (sum(r[2] for r in rows if r[1] == 1) / len([r for r in rows if r[1] == 1])), 2)}

    with open(os.path.join(OUT, "summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=1)
        f.write("\n")
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
