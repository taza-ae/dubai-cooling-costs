"""Mean solar irradiance on a roof and on walls facing north, east, south and west in Dubai, by month.

Input: hourly files from NASA POWER (CERES SYN1deg), one per year, as returned by

    https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=ALLSKY_SFC_SW_DWN,ALLSKY_SFC_SW_DNI,
    ALLSKY_SFC_SW_DIFF&community=RE&longitude=55.25&latitude=25.25&start=YYYY0101&end=YYYY1231&format=CSV
    &time-standard=UTC

Each row is one hour (UTC): global horizontal, direct normal and diffuse horizontal irradiation in Wh/m2.

Output: data/solar_by_month.csv, the 24-hour mean irradiance in W/m2 of each calendar month, averaged over the
years read, on a horizontal surface and on four vertical surfaces.

Method: for each hour the sun's position at mid-hour is computed (Spencer 1971 declination and equation of time);
a vertical surface receives  direct normal x cos(angle of incidence)  +  half of the diffuse  +  half of the
ground-reflected light (ground reflectance 0.2). The diffuse sky is treated as uniform (isotropic).

Run:  python scripts/solar.py --fetch FOLDER      download the yearly files into FOLDER, then build
      python scripts/solar.py --files FOLDER      build from files already there
Only the Python standard library is needed.
"""
import argparse
import csv
import glob
import math
import os
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "solar_by_month.csv")
LAT, LON = 25.25, 55.25
YEARS = range(2015, 2025)
ALBEDO = 0.2
FACES = {"north": 0.0, "east": 90.0, "south": 180.0, "west": 270.0}     # azimuth, degrees clockwise from north
URL = ("https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=ALLSKY_SFC_SW_DWN,ALLSKY_SFC_SW_DNI,"
       "ALLSKY_SFC_SW_DIFF&community=RE&longitude=%s&latitude=%s&start=%d0101&end=%d1231&format=CSV"
       "&time-standard=UTC")


def sun(day_of_year, utc_hour):
    """Altitude and azimuth (degrees, azimuth clockwise from north) at LAT, LON."""
    g = 2 * math.pi * (day_of_year - 1) / 365.0
    decl = (0.006918 - 0.399912 * math.cos(g) + 0.070257 * math.sin(g) - 0.006758 * math.cos(2 * g)
            + 0.000907 * math.sin(2 * g) - 0.002697 * math.cos(3 * g) + 0.00148 * math.sin(3 * g))
    eot = 229.18 * (0.000075 + 0.001868 * math.cos(g) - 0.032077 * math.sin(g) - 0.014615 * math.cos(2 * g)
                    - 0.040849 * math.sin(2 * g))                       # minutes
    solar_time = utc_hour + LON / 15.0 + eot / 60.0
    h = math.radians(15.0 * (solar_time - 12.0))
    lat = math.radians(LAT)
    sin_alt = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(h)
    alt = math.asin(max(-1.0, min(1.0, sin_alt)))
    az = math.atan2(-math.sin(h) * math.cos(decl),
                    math.cos(lat) * math.sin(decl) - math.sin(lat) * math.cos(decl) * math.cos(h))
    return math.degrees(alt), math.degrees(az) % 360.0


def read(path):
    with open(path) as f:
        lines = f.read().splitlines()
    start = lines.index("-END HEADER-") + 1
    for row in csv.DictReader(lines[start:]):
        yield (int(row["YEAR"]), int(row["MO"]), int(row["DY"]), int(row["HR"]),
               float(row["ALLSKY_SFC_SW_DWN"]), float(row["ALLSKY_SFC_SW_DNI"]), float(row["ALLSKY_SFC_SW_DIFF"]))


def build(folder):
    import datetime
    total = {m: {k: 0.0 for k in ["horizontal"] + list(FACES)} for m in range(1, 13)}
    hours = {m: 0 for m in range(1, 13)}
    missing = 0
    years = set()
    for path in sorted(glob.glob(os.path.join(folder, "power_*.csv"))):
        for y, mo, dy, hr, ghi, dni, dif in read(path):
            years.add(y)
            if ghi < 0 or dni < 0 or dif < 0:
                missing += 1
                continue
            doy = datetime.date(y, mo, dy).timetuple().tm_yday
            alt, az = sun(doy, hr + 0.5)
            hours[mo] += 1
            total[mo]["horizontal"] += ghi
            for face, face_az in FACES.items():
                direct = 0.0
                if alt > 0:
                    cos_inc = math.cos(math.radians(alt)) * math.cos(math.radians(az - face_az))
                    direct = dni * max(0.0, cos_inc)
                total[mo][face] += direct + 0.5 * dif + 0.5 * ALBEDO * ghi
    with open(OUT, "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["month", "horizontal_w_m2", "north_w_m2", "east_w_m2", "south_w_m2", "west_w_m2"])
        for m in range(1, 13):
            w.writerow([m] + [round(total[m][k] / hours[m], 1) for k in ["horizontal"] + list(FACES)])
    print("years", min(years), "to", max(years), "; hours without a value:", missing)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fetch")
    ap.add_argument("--files")
    a = ap.parse_args()
    folder = a.fetch or a.files
    if a.fetch:
        os.makedirs(folder, exist_ok=True)
        for y in YEARS:
            urllib.request.urlretrieve(URL % (LON, LAT, y, y), os.path.join(folder, "power_%d.csv" % y))
    build(folder)


if __name__ == "__main__":
    main()
